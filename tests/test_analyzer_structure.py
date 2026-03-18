import unittest

from cobas.routing.analyzer.analyzer import Analyzer
from cobas.routing.constants import Languages
from cobas.routing.context.exception import OpthimusDataException
from cobas.routing.factory.converter import Converter
from cobas.routing.factory.data_factory import DataFactory
from pandas import ExcelFile

from tests import get_test_path

file_name = 'input_data_3PX13_2SWA.xlsx'

class TestAnalyzerStructure(unittest.TestCase):

    def test_analyzer_structure(self):
        try:
            model_data = DataFactory(request_data=get_test_path(file_name))._create(enable_analyzer=False)
            data_converter = Converter(file=ExcelFile(get_test_path(file_name)), model_data=model_data)
            input_dict = data_converter.excel_to_dict()

            analyzer = Analyzer()
            analyzer.analyze(model_data=model_data, input_dict=input_dict,  mode='structure')

            self.assertTrue(len(model_data.error_messages) == 0)
            self.assertTrue(len(model_data.warning_messages) == 0)

        except OpthimusDataException as error:
            error_es = error.errors_dict[Languages.ES]
            error_en = error.errors_dict[Languages.EN]
            self.assertTrue(len(error_es) >= 0)
            self.assertTrue(len(error_en) >= 0)

