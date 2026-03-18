import logging
import time
from logging import Logger

import pandas as pd
from openpyxl import load_workbook

from cobas.routing.constants import ResponseExcelSheets, ResponseCols
from cobas.routing.context.exception import OpthimusException
from cobas.routing.context.model_data import ModelData
from cobas.routing.context.response import Response

logger = logging.getLogger(__name__)


class ResponseFactory(Response):
    """ResponseFactory class

    Processes the raw solution data and creates the Response object (engine response.)

    Attributes:
        data (ModelData): Instance of ModelData with results.
    """

    def __init__(self, data: ModelData) -> None:
        Response.__init__(self)
        self.data: ModelData = data
        self.logger = logger

    @staticmethod
    def return_logger() -> Logger:
        return logger

    @classmethod
    def create(cls, data: ModelData) -> 'ResponseFactory':
        """
        This method execute the private methods that build and instance of Response with the solution of the
        scheduling engine.

        Args:
            data (ModelData): Object that contains both the model input and output data.
        """
        return cls(data).__create()

    # def to_json(self) -> str:
    #     """Return all dataframes as a JSON string."""
    #     logger.info("Converting response to JSON string...")
    #
    #     # Convert time objects to strings
    #     df_routes = self.df_routes.copy()
    #     arrival_str = ResponseCols.ARRIVAL_TIME
    #     if ResponseCols.ARRIVAL_TIME in df_routes.columns:
    #         df_routes[arrival_str] = df_routes[arrival_str].apply(lambda x: x.strftime('%H:%M:%S'))
    #
    #     data = {
    #         ResponseExcelSheets.ROUTES: df_routes.to_dict(orient='records'),
    #         ResponseExcelSheets.CENTERS: self.df_centers.to_dict(orient='records')        }
    #
    #     json_str = json.dumps(data, indent=4)
    #
    #     return json_str

    # def export_to_json_file(self, output_file: str) -> None:
    #     """Export all dataframes to a JSON file.
    #
    #     Args:
    #         output_file (str): Path to the output JSON file.
    #     """
    #     logger.info("Exporting response to a JSON file...")
    #
    #     json_str = self.to_json()
    #
    #     with open(output_file, 'w') as f:
    #         f.write(json_str)

    # @classmethod
    # def create_from_json(cls, json_str: str) -> 'ResponseFactory':
    #     """Create response from a JSON string.
    #
    #     Args:
    #         json_str (str): JSON string containing the response data.
    #     """
    #     logger.info("Creating response from JSON string...")
    #
    #     data = json.loads(json_str)
    #
    #     instance = cls.__new__(cls)
    #     instance.df_routes = pd.DataFrame(data[ResponseExcelSheets.ROUTES])
    #     instance.df_centers = pd.DataFrame(data[ResponseExcelSheets.CENTERS])
    #
    #     return instance

    # def export_raw_solution(self, output_file: str):
    #
    #     # Create an Excel workbook
    #     wb = Workbook()
    #     wb.save(output_file)  # Save the initial empty file

    def export_to_excel(self, output_file: str) -> None:
        """Export response to Excel file.

        Each dataframe is exported to a different sheet.

        Args:
            output_file (str): Path to the output file.
        """
        logger.info("Exporting response to an excel file...")

        try:
            with pd.ExcelWriter(output_file) as writer:
                self.df_solution_racks.to_excel(writer,
                                                sheet_name=ResponseExcelSheets.SOLUTION_RACKS,
                                                index=False)

                self.df_solution_routes.to_excel(writer,
                                                 sheet_name=ResponseExcelSheets.SOLUTION_ROUTES,
                                                 index=False)
        except Exception as e:
            logger.warning(f"Failed to export response to an excel file.{e}")

        self.__post_process_excel_file(output_file)
        logger.info("done!")

    @staticmethod
    def __post_process_excel_file(output_file: str) -> None:
        """
        Applies some processing on the exported Excel file for convenience.

        Args:
            output_file (str): Path to the exported Excel file.
        """
        wb = load_workbook(output_file)

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            # Auto-fit column widths based on cell content
            for column_cells in ws.columns:
                max_length = 0
                column = column_cells[0].column_letter  # Get the column letter (e.g., 'A', 'B', 'C')

                for cell in column_cells:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))

                # Adjust column width (add a small buffer for better display)
                adjusted_width = (max_length + 5)
                ws.column_dimensions[column].width = adjusted_width
            # Apply auto filter to all columns
            ws.auto_filter.ref = ws.dimensions
        # Save the modified Excel file
        wb.save(output_file)

    def __create(self) -> "ResponseFactory":
        try:
            logger.info("Building response...")
            start = time.time()

            self.__build_solution_routes()
            self.__build_solution_racks()

            end = time.time()
            logger.info(f"done! It took {round(end - start, 3)} seconds\n")
        except OpthimusException:
            raise
        except Exception as err:
            raise OpthimusException("(!) Unexpected error building response") from err

        return self

    def __build_solution_routes(self) -> None:
        """Build routes itinerary."""
        logger.info("\tBuilding routes information...")

        results = []
        rack_dict = {r.rack_name: r for r in self.data.racks}

        for rack in self.data.sol_rack_route_selected:
            checkpoints = rack_dict.get(rack['rack_name']).rack_checkpoints.split(',')
            for i in range(len(checkpoints) - 1):
                start = rack.get("path").index(checkpoints[i])
                end = rack.get("path").index(checkpoints[i + 1])
                workflow = rack.get("path")[start:end + 1]
                wf = ';'.join(workflow)
                results.append({
                    ResponseCols.RACK_NAME_SOL: rack.get("rack_name"),
                    ResponseCols.WORKFLOW_START: rack.get("path")[start],
                    ResponseCols.WORKFLOW_END: rack.get("path")[end],
                    ResponseCols.RACK_ROUTE_SOL: wf,
                    ResponseCols.ROUTE_COST_SOL: rack.get("route_cost")
                })
        routes = pd.DataFrame(results)
        self.df_solution_routes = routes

    def __build_solution_racks(self) -> None:
        """Build solution inventory."""
        logger.info("\tBuilding racks timeline...")

        results = []
        for timeline in self.data.sol_rack_timeline:
            results.append({
                ResponseCols.RACK_NAME_SOL: timeline.get("rack_name"),
                ResponseCols.RACK_NODE_SOL: timeline.get("node"),
                ResponseCols.NODE_START_TIME_SOL: timeline.get("start"),
                ResponseCols.NODE_END_TIME_SOL: timeline.get("end"),
                ResponseCols.NODE_DURATION_SOL: timeline.get("duration")
            })
        racks = pd.DataFrame(results)
        self.df_solution_racks = racks
