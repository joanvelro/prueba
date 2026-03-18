import unittest
from collections import defaultdict

from cobas.routing.factory.data_factory import DataFactory
from cobas.routing.factory.response_factory import ResponseFactory
from cobas.routing.model.engines.heuristic_algorithm import HeuristicSimulator
from cobas.routing.plotting.visualize import Visualize

from tests import get_test_path, get_test_path_response


class TestData(unittest.TestCase):
    """
    Test to check the engine
    """

    def testData_heuristic(self) -> None:
        """
        Test to check the engine
        """
        # input_data_2PX13_5SWA_1BUFFER.xlsx
        # input_data_3PX13_2SWA.xlsx
        # outputFile.xlsx
        CASE = 'outputFile_example1.xlsx'
        model_data = DataFactory.create_from_excel_file(request_data_path=get_test_path(CASE))
        sim = HeuristicSimulator(data=model_data, debug=False)
        sim.run()
        sim.build_solution()

        visualize = Visualize(model_data)
        # visualize.plot_routes_by_rack_interactive()
        # visualize.plot_gantt_by_node()
        visualize.plot_node_heatmap(show=True, mode="racks_hour")

        response = ResponseFactory.create(model_data)
        RESPONSE_FILE = get_test_path_response(f"response_algorithm_{CASE}")
        response.export_to_excel(output_file=RESPONSE_FILE)
