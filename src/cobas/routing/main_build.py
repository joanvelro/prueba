from cobas.routing.factory.data_factory import DataFactory
from cobas.routing.factory.response_factory import ResponseFactory
from cobas.routing.model.engines.heuristic_algorithm import HeuristicSimulator
from cobas.routing import get_test_path
import argparse
import logging

logger = logging.getLogger("Cobas Routing")
logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Cobas Routing Algorithm Initialization...")
    parser.add_argument(
        "--input",
        type=str,
        #nargs="+",
        required=True,
        help="Excel file with input data for routing",
    )
    args = parser.parse_args()

    logger.info(f"Executing routing for file: {args.input}")

    model_data = DataFactory.create_from_excel_file(request_data_path=get_test_path(args.input))
    sim = HeuristicSimulator(data=model_data, debug=False)
    sim.run()
    sim.build_solution()
    response = ResponseFactory.create(model_data)
    RESPONSE_FILE = get_test_path(f"response_algorithm_{args.input}")
    response.export_to_excel(output_file=RESPONSE_FILE)