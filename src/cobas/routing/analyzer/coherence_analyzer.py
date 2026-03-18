import logging

from typing import Optional, Any

from cobas.routing.context.model_data import ModelData
from cobas.routing.constants import RequestExcelSheets, RequestNodesCols, RequestRacksCols


logger = logging.getLogger(__name__)


class CoherenceAnalyzer:
    """
    Class for coherence analysis.
    """

    def __init__(self) -> None:
        self.input_data: dict[str, Any] = dict()
        self.model_data: ModelData = ModelData()

    def analyze_coherence_of_data(self, model_data: ModelData,
                                  input_dict: Optional[dict]):
        """
        Main method to analyze coherence of input data.
        Args:
            model_data: ModelData instance.
        """

        self.model_data = model_data
        self.input_data = input_dict

        if self.input_data is not None:
            self.__analyze_coherence_racks_checkpoints()
            self.__analyze_coherence_layout()

    def __analyze_coherence_racks_checkpoints(self) -> None:
        racks = self.input_data[RequestExcelSheets.RACKS]
        nodes = self.input_data[RequestExcelSheets.NODES]
        valid_nodes = []
        for row in nodes:
            node_name = row[RequestNodesCols.NODE_NAME]
            valid_nodes.append(node_name)

        for row in racks:
            checkpoints = row[RequestRacksCols.RACK_CHECKPOINTS].split(",")
            for checkpoint in checkpoints:
                if checkpoint not in valid_nodes:
                    logger.warning(
                        f"\tRack {row[RequestRacksCols.RACK_NAME]} has a checkpoint {checkpoint} that "
                        f"is not in the list of checkpoints.")
        logger.info(f"\tCoherence analysis of racks and checkpoints completed.")

    def __analyze_coherence_layout(self) -> None:
        layout = self.input_data[RequestExcelSheets.LAYOUT]
        layout_nodes = []
        for row in layout:
            node_name = row[RequestNodesCols.NODE_NAME]
            layout_nodes.append(node_name)
        layout_nodes = list(set(layout_nodes))

        nodes = self.input_data[RequestExcelSheets.NODES]
        valid_nodes = []
        for row in nodes:
            node_name = row[RequestNodesCols.NODE_NAME]
            valid_nodes.append(node_name)

        for node in layout_nodes:
            if node not in valid_nodes:
                logger.warning(
                    f"\tLayout has a node {node} that is not in the list of checkpoints.")
        logger.info(f"\tCoherence analysis of layout and checkpoints completed.")


