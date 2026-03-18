import os

from cobas.routing import add_stderr_logger
from cobas.routing.context.model_data import ModelData
from cobas.routing.factory.data_factory import DataFactory

TEST_DATA_PATH = os.path.join(os.path.dirname(__file__), 'data')

REPORTS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'reports')

FIGURES_PATH = os.path.join(REPORTS_PATH, 'figures')

# Adding logger only to test executions because there must not be any handler on a library.
add_stderr_logger()


def get_test_path(filename: str) -> str:
    return os.path.join(TEST_DATA_PATH, filename)


def get_test_path_response(filename: str) -> str:
    return os.path.join(REPORTS_PATH, filename)


def create_data_from_excel_file(filename_data: str) -> ModelData:
    return DataFactory.create_from_excel_file(get_test_path(filename_data))


def create_data_from_json_file(filename_data: str) -> ModelData:
    return DataFactory.create_from_json_file(get_test_path(filename_data))


def get_figures_path(filename: str) -> str:
    return os.path.join(FIGURES_PATH, filename)
