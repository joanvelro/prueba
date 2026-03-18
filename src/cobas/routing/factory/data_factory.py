import json
import logging
import time
from typing import Union, Any, Dict
from pandas import ExcelFile, DataFrame
import pandas as pd

from cobas.routing.analyzer.analyzer import Analyzer
from cobas.routing.constants import RequestExcelSheets, RequestNodesCols, RequestRacksCols
from cobas.routing.context.domain.objects.nodes import Node
from cobas.routing.context.domain.objects.racks import Rack
from cobas.routing.context.model_data import ModelData
from cobas.routing.context.exception import OpthimusException
from cobas.routing.factory.converter import Converter
from cobas.routing.utils import read_input_request

logger = logging.getLogger(__name__)


class DataFactory(object):
    """
    This class processes the input raw data and creates a ModelData which provides access to all the available data.
    Attributes:
        data (ModelData): A ModelData instance.
        request_data (dict or ExcelFile): Input raw request data - json or ExcelFile format.
    """

    def __init__(self, request_data: Union[str, ExcelFile, dict[str, Any]]) -> None:
        self.request_data = request_data
        self.data = ModelData()
        self.__analyzer = Analyzer()

    @staticmethod
    def create_from_json_file(request_data_path: str) -> ModelData:
        """
        Build the planning data model from a planning request in json format.
        Also, add the planning solution to the planning data model if the request_sol_path param is provided
        (see [input format](../documentation/functional/data.md)).
        Args:
            request_data_path (str): Path to the file that contains the planning request data in json format.
        Returns:
            ModelData: A ModelData class instance which provides access to all the planning data model.

        """

        return DataFactory(request_data_path)._create()

    @staticmethod
    def create_from_excel_file(request_data_path: str) -> ModelData:
        """
        Build the planning data model from a planning request in ExcelFile format.
        Also, add the planning solution to the planning data model if the request_sol_path param is provided
        (see [input format](/documentation/functional/data)).

        Args:
            request_data_path (str): Path to the file that contains the planning request data in ExcelFile format.
        Returns:
            ModelData: A ModelData class instance which provides access to all the planning data model.
        Raises:
            OpthimusException: Runtime exception.
        """
        return DataFactory(ExcelFile(request_data_path))._create()

    def _create(self, enable_analyzer: bool = True) -> ModelData:
        try:
            logger.info('Building data model...')
            start = time.time()

            # Convert input data to dictionary (if the input data is an Excel file)
            if not isinstance(self.request_data, dict):
                self.data.input_dict = Converter.to_dict(
                    file=self.request_data, model_data=self.data
                )

            if enable_analyzer:
                logger.info("Analyzing input data...")
                self.__analyzer.analyze(
                    model_data=self.data, input_dict=self.data.input_dict
                )

            self.build_input_dataframes(self.data.input_dict)
            self._nodes()
            self._racks()
            self._layout()

            end = time.time()
            logger.info(f'done! It took {round(end - start, 3)} seconds\n')

        except OpthimusException:
            raise

        except Exception as err:
            raise OpthimusException('Unexpected error building data model') from err

        return self.data

    def build_input_dataframes(self, input_dict) -> None:
        """

        """

        input_dataframes = {
            RequestExcelSheets.LAYOUT: pd.DataFrame(input_dict[RequestExcelSheets.LAYOUT]),
            RequestExcelSheets.NODES: pd.DataFrame(input_dict[RequestExcelSheets.NODES]),
            RequestExcelSheets.RACKS: pd.DataFrame(input_dict[RequestExcelSheets.RACKS])
        }

        self.data.input_dataframes = input_dataframes

    def _layout(self) -> None:

        logger.info("Building Layout graph...")
        df = self.data.input_dataframes[RequestExcelSheets.LAYOUT]

        if df is None or df.empty:
            logger.warning('\t(!) Missing Layout Information')
            return

        # Clean strings
        df[RequestNodesCols.NODE_NAME] = df[RequestNodesCols.NODE_NAME].astype(str).str.strip()
        df[RequestNodesCols.NODE_NAME_CONNECTION] = df[RequestNodesCols.NODE_NAME_CONNECTION].astype(str).str.strip()

        # Convert TimeBetweenNodes to numeric (blancos → 0)
        df[RequestNodesCols.TIME_BETWEEN_NODES] = pd.to_numeric(
            df[RequestNodesCols.TIME_BETWEEN_NODES], errors="coerce"
        ).fillna(0)

        # Build graph and edge time as dictionary of dictionaries
        graph = {}
        edge_time = {}

        # Check that all nodes exist in Nodes sheet
        valid_nodes = [node.node_name for node in self.data.nodes]

        for _, row in df.iterrows():
            origin = row[RequestNodesCols.NODE_NAME]
            destination = row[RequestNodesCols.NODE_NAME_CONNECTION]
            value = float(row[RequestNodesCols.TIME_BETWEEN_NODES])

            if origin not in valid_nodes:
                raise ValueError(f"Origin node '{origin}' not found in Nodes sheet")

            if destination not in valid_nodes:
                raise ValueError(f"Destination node '{destination}' not found in Nodes sheet")

            # Solo añadir si el valor es distinto de 0
            if value != 0:
                if origin not in graph:
                    graph[origin] = {}
                graph[origin][destination] = value
                edge_time[(origin, destination)] = int(value)

                # Si el grafo es no dirigido
                # if destination not in graph:
                #     graph[destination] = {}
                # graph[destination][origin] = value

        self.data.layout = graph
        self.data.edge_times = edge_time

        logger.info(f"\tGraph built with {len(graph)} nodes and {len(edge_time)} edges")

    def _nodes(self) -> None:
        """
        Read the sheet containing the nodes data
        """
        logger.info("Building Nodes objets...")
        df = self.data.input_dataframes[RequestExcelSheets.NODES]

        if df is None or df.empty:
            logger.warning('\t(!) Missing Nodes Information')
            return

        nodes = []
        nodes_origin = []
        nodes_turntable = []
        nodes_analyzer = []
        nodes_buffer = []
        nodes_fridge = []
        for _, row in df.iterrows():
            node_name = row[RequestNodesCols.NODE_NAME]
            node_type = row[RequestNodesCols.NODE_TYPE]
            node_processing_time = row[RequestNodesCols.NODE_PROCESSING_TIME]
            node_capacity = row[RequestNodesCols.NODE_CAPACITY]

            node = Node(node_name=node_name,
                        node_type=node_type,
                        node_processing_time=node_processing_time,
                        node_capacity=node_capacity
                        )
            nodes.append(node)

            if node_type == "PX13":
                nodes_origin.append(node_name)
            elif node_type == "BTT":
                nodes_turntable.append(node_name)
            elif node_type == "Analyzer":
                nodes_analyzer.append(node_name)
            elif node_type == "Buffer":
                nodes_buffer.append(node_name)
            elif node_type == "Fridge":
                nodes_fridge.append(node_name)

        logger.info(f"\tNodes built with {len(nodes)} nodes: "
                    f"{len(nodes_origin)} origins, "
                    f"{len(nodes_turntable)} turntables, "
                    f"{len(nodes_analyzer)} analyzers, "
                    f"{len(nodes_buffer)} buffers")

        self.data.nodes = nodes
        self.data.nodes_origin = nodes_origin
        self.data.nodes_turntable = nodes_turntable
        self.data.nodes_analyzer = nodes_analyzer
        self.data.nodes_buffer = nodes_buffer

    def _racks(self) -> None:
        """
        Read the sheet containing the racks data
        """
        logger.info("Building Racks objects...")
        df = self.data.input_dataframes[RequestExcelSheets.RACKS]

        if not df.empty and df is not None:
            racks = []
            for _, row in df.iterrows():
                rack_name = row[RequestRacksCols.RACK_NAME]
                rack_checkpoints = row[RequestRacksCols.RACK_CHECKPOINTS]

                rack = Rack(rack_name=rack_name,
                            rack_checkpoints=rack_checkpoints
                            )
                racks.append(rack)

            self.data.racks = racks
            logger.info(f"\tRacks built with {len(racks)} racks")
        else:
            logger.warning('\t(!) Missing Racks Information')

    def _read_request_data(self, sheet_name: str) -> DataFrame:
        """
        Auxiliary function
        """
        return read_input_request(self.request_data, sheet_name)

    def _read_request_data_json(self, key: str) -> Dict[str, Any]:
        """
        Auxiliary function
        """
        with open(self.request_data, "r", encoding="utf-8") as f:
            data = json.load(f)

        return data[key]
