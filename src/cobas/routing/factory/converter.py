import datetime
import json
import os
import logging
import unidecode

from typing import Any, Union

import numpy as np
import pandas as pd
from pandas import DataFrame

from cobas.routing.constants import RequestExcelSheets, RequestNodesCols, Config, RequestRacksCols
from cobas.routing.context.model_data import ModelData

logger = logging.getLogger(__name__)


class Converter:
    def __init__(self, file: str, model_data: ModelData) -> None:
        self.__file = file
        self.__model_data = model_data

    @staticmethod
    def to_dict(file: str, model_data: ModelData) -> dict:
        """Converts a file (JSON) to a python dictionary with the proper
        format for this package.
        Arguments:
            file: Path to the desired file.
            model_data: ModelData object.
        Returns:
            Dictionary with the data in the specified file.
        """
        converter = Converter(file, model_data)
        convert_functions = {
            ".json": converter.json_to_dict,
            ".xlsx": converter.excel_to_dict,
        }
        _, extension = os.path.splitext(file)
        convert_function = convert_functions.get(extension, None)
        if convert_function is not None:
            return convert_function()
        else:
            raise NotImplementedError("Input file format not supported.")

    @staticmethod
    def dict_to_file(file: str, dictionary: dict, model_data: ModelData):
        """Exports a file to the desired format (included in the file path).
        Arguments:
            file: Path to the desired output file, will be created if missing.
            dictionary: Dictionary with the desired data to be exported.
            model_data: ModelData object.
        Raises:
            NotImplementedError: If export file format not supported.
        """
        converter = Converter(file, model_data)
        convert_functions = {
            ".json": converter.dict_to_json,
        }
        _, extension = os.path.splitext(file)
        convert_function = convert_functions.get(extension, None)
        if convert_function is not None:
            convert_function(dictionary)
        else:
            raise NotImplementedError("Export file format not supported.")

    @staticmethod
    def sol_file_to_dict(file: str, model_data: ModelData) -> dict[str, Any]:
        """Converts a solution file to a properly formatted dictionary.
        Arguments:
            file: Path to the input file.
            model_data: ModelData object.
        Returns:
            Dictionary with the information in the input file.
        Raises:
            NotImplementedError: If input file format not supported.
        """
        converter = Converter(file, model_data)
        convert_functions = {
            ".json": converter.json_to_dict,
        }
        _, extension = os.path.splitext(file)
        convert_function = convert_functions.get(extension, None)
        if convert_function is not None:
            return convert_function()
        else:
            raise NotImplementedError("Input file format not supported.")

    @staticmethod
    def dict_to_sol_file(file: str, dictionary: dict, model_data: ModelData):
        """Exports a file to the desired format (included in the file path).
        Arguments:
            file: Path to the desired output file, will be created if missing.
            dictionary: Dictionary with the desired data to be exported.
            model_data: ModelData object.
        Raises:
            NotImplementedError: If export file format not supported.
        """
        converter = Converter(file, model_data)
        convert_functions = {
            ".json": converter.dict_to_json,
        }
        _, extension = os.path.splitext(file)
        convert_function = convert_functions.get(extension, None)
        if convert_function is not None:
            convert_function(dictionary)
        else:
            raise NotImplementedError("Export file format not supported.")

    def json_to_dict(self) -> dict:
        """Reads a JSON file in the specified file and returns
        a Python dictionary with its contents.
        Returns:
            Dictionary properly formatted with the JSON contents.
        """
        with open(self.__file, encoding="utf-8") as json_file:
            return json.load(json_file)

    def dict_to_json(self, dictionary: dict, json_path: str) -> None:
        """Exports the passed dictionary, to the path specified in the creation
        of the class instance, in JSON format.
        Arguments:
            dictionary: Properly formatted dictionary obtained
            from the solution contained in a ModelData instance.
        """
        with open(json_path, "w", encoding="utf-8") as outfile:
            json.dump(dictionary, outfile, indent=2)

    def excel_to_dict(self) -> dict[str, Any]:
        """Reads a XLSX file in the specified file and
        returns a Python dictionary with its contents.
        Returns:
            Dictionary properly formatted with the XSLX contents.
        """
        excel_file = pd.ExcelFile(self.__file)

        df_nodes = excel_file.parse(RequestExcelSheets.NODES, dtype=str)
        df_racks = excel_file.parse(RequestExcelSheets.RACKS, dtype=str)
        df_layout = excel_file.parse(RequestExcelSheets.LAYOUT, dtype=str)

        nodes = self._convert_nodes(df_nodes)
        racks = self._convert_racks(df_racks)
        layout = self._convert_layout(df_layout)

        # Input dictionary construction
        input_dict = {
            RequestExcelSheets.NODES: nodes,
            RequestExcelSheets.RACKS: racks,
            RequestExcelSheets.LAYOUT: layout
        }

        return input_dict

    def _convert_nodes(self, df: DataFrame) -> list[dict[str, Any]]:

        df.replace({np.nan: None}, inplace=True)
        nodes = []

        for idx, columns in df.iterrows():
            nodes.append(
                {
                    RequestNodesCols.NODE_NAME: columns[RequestNodesCols.NODE_NAME].strip(),
                    RequestNodesCols.NODE_TYPE: columns[RequestNodesCols.NODE_TYPE].strip(),
                    RequestNodesCols.NODE_PROCESSING_TIME:
                        self.__str_to_int(columns[RequestNodesCols.NODE_PROCESSING_TIME]),
                    RequestNodesCols.NODE_CAPACITY: self.__str_to_int(columns[RequestNodesCols.NODE_CAPACITY])
                }
            )
        return nodes

    def _convert_racks(self, df: DataFrame) -> list[dict[str, Any]]:

        df.replace({np.nan: None}, inplace=True)
        racks = []

        for idx, columns in df.iterrows():
            racks.append(
                {
                    RequestRacksCols.RACK_NAME: columns[RequestRacksCols.RACK_NAME].strip(),
                    RequestRacksCols.RACK_CHECKPOINTS: columns[RequestRacksCols.RACK_CHECKPOINTS].strip()
                }
            )
        return racks

    def _convert_layout(self, df: DataFrame) -> list[dict[str, Any]]:

        df.replace({np.nan: None}, inplace=True)
        layout = []

        for idx, columns in df.iterrows():
            layout.append(
                {
                    RequestNodesCols.NODE_NAME: columns[RequestNodesCols.NODE_NAME].strip(),
                    RequestNodesCols.NODE_NAME_CONNECTION: columns[RequestNodesCols.NODE_NAME_CONNECTION].strip(),
                    RequestNodesCols.TIME_BETWEEN_NODES: self.__str_to_int(
                        columns[RequestNodesCols.TIME_BETWEEN_NODES]),
                    RequestNodesCols.CONVEYOR_NAME: columns[RequestNodesCols.CONVEYOR_NAME].strip()
                    if columns[RequestNodesCols.CONVEYOR_NAME] is not None else None
                }
            )
        return layout

    @staticmethod
    def __str_to_float(value: str) -> float:
        return float(pd.to_numeric(value, errors="coerce"))

    @staticmethod
    def __str_to_int(value: str) -> int:
        return int(pd.to_numeric(value, errors="coerce"))

    @staticmethod
    def __str_datetime_to_str_date(value: str) -> str:
        return datetime.datetime.strftime(
            datetime.datetime.strptime(value, Config.DATE_FORMAT_HOUR),
            Config.DATE_FORMAT,
        )

    @staticmethod
    def __str_to_bool(value: str) -> bool:
        return bool(int(pd.to_numeric(value, errors="coerce")))

    @staticmethod
    def __format_string(string: str) -> str:
        return unidecode.unidecode(string.strip().upper())

    def __build_solution_dataframe(self) -> DataFrame:

        return DataFrame()
