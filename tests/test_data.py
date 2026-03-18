import unittest

from cobas.routing.factory.data_factory import DataFactory
from cobas.routing.model.engines.ortools_engine import EngineORTools

from tests import get_test_path, get_test_path_response


CASE = "layout_test.xlsx"
RESPONSE_FILE = get_test_path_response(f"response_{CASE}")


class TestData(unittest.TestCase):
    """
    Test to check the engine
    """

    def testData_json(self) -> None:
        """
        Test to check the engine
        """

        model_data = DataFactory.create_from_excel_file(request_data_path=get_test_path('input_data.xlsx'))
        self.assertTrue(len(model_data.nodes_origin) == 2)

        engine = EngineORTools(data=model_data)
        engine.execute()

        response = engine.get_response()
        response.export_to_excel(output_file=RESPONSE_FILE)
