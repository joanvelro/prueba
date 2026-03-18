import logging

from typing import Optional, Any, Union

from cobas.routing.constants import RequestExcelSheets, Codes, MessageSection
from cobas.routing.context.model_data import ModelData

logger = logging.getLogger(__name__)


class StructureAnalyzer:
    """
    Class for Structure analysis.
    """

    def __init__(self) -> None:
        self.input_data: dict[str, Any] = dict()
        self.model_data: ModelData = ModelData()

    def analyze_structure_of_data(self,
                                  model_data: ModelData,
                                  input_dict: Optional[dict[str, Any]] = None) -> None:

        self.model_data = model_data
        self.input_data = input_dict

        if self.input_data is not None:
            self.__analyze_input_data()

    def __analyze_input_data(self) -> None:

        # If no errors are reported (general structure is ok), then check the inner structure
        main_keys = [key.value for key in RequestExcelSheets]
        keys_with_list = [RequestExcelSheets.LAYOUT, RequestExcelSheets.NODES, RequestExcelSheets.RACKS]

        for main_key in main_keys:
            self.__analyze_structure_of_input_data_input_keys(main_keys, keys_with_list)
            self.__analyze_structure_of_input_data_main_keys(main_keys, keys_with_list)
        logger.info(f"\tStructre analysis of input data completed.")

        if len(self.model_data.error_messages) != 0:
            logger.error('Errors detected in analyzer structure')

    def __analyze_structure_of_input_data_input_keys(self, main_keys: list[str], keys_with_list: list[str]):
        # Check that the input data (dict) contains all the expected keys
        for key in self.input_data:
            if key not in main_keys:
                self.model_data.build_error_message(
                    model_data=self.model_data,
                    section=MessageSection.DATA_STRUCTURE,
                    code=Codes.INVALID_KEY,
                    key=key,
                )
            else:
                if key in keys_with_list:
                    if not isinstance(self.input_data[key], list):
                        self.model_data.build_error_message(
                            model_data=self.model_data,
                            section=MessageSection.DATA_STRUCTURE,
                            code=Codes.INVALID_FORMAT,
                            key=key,
                            format=list
                        )
                else:
                    if not isinstance(self.input_data[key], dict):
                        self.model_data.build_error_message(
                            model_data=self.model_data,
                            section=MessageSection.DATA_STRUCTURE,
                            code=Codes.INVALID_FORMAT,
                            key=key,
                            format=dict
                        )

    def __analyze_structure_of_input_data_main_keys(self, main_keys: list[str], keys_with_list: list[str]):
        # Check if exist unexpected keys in the input data (dict)
        for key in main_keys:
            if key not in self.input_data:
                self.model_data.build_error_message(
                    model_data=self.model_data,
                    section=MessageSection.DATA_STRUCTURE,
                    code=Codes.UNDEFINED_KEY,
                    key=key,
                )
                # If the key is expected, then check that is associated to a dict
            else:
                if key in keys_with_list:
                    if not isinstance(self.input_data[key], list):
                        self.model_data.build_error_message(
                            model_data=self.model_data,
                            section=MessageSection.DATA_STRUCTURE,
                            code=Codes.INVALID_FORMAT,
                            key=key,
                            format=list,
                        )
                else:
                    if not isinstance(self.input_data[key], dict):
                        self.model_data.build_error_message(
                            model_data=self.model_data,
                            section=MessageSection.DATA_STRUCTURE,
                            code=Codes.INVALID_FORMAT,
                            key=key,
                            format=dict
                        )

    def __generate_structure_error(self, code, key):
        """
        """
        self.model_data.build_error_message(
            model_data=self.model_data,
            section=MessageSection.DATA_STRUCTURE,
            code=code,
            key=key
        )
