import traceback
import re
import logging
import numpy as np
from numpy.typing import NDArray
from typing import Any

from pandas import read_excel, ExcelFile, DataFrame
from string import Template

from cobas.routing.constants import Languages, MessageSection

logger = logging.getLogger(__name__)


def find_duplicate(x: Any) -> list[Any]:
    result = {}
    for char in set(x):
        result[char] = x.count(char)
    duplicates = []
    for worker, freq in result.items():
        if freq > 1:
            duplicates.append(worker)
    return duplicates


def generate_exception_response(message: str) -> Any:
    return {
        MessageSection.EXCEPTION: [
            {language: message for language in Languages.list()}
        ]
    }


def get_params_from_locale_message(locale_message: str) -> Any:
    return list(set(re.findall(r"\$\{(.*?)\}", locale_message)))


def replace_params_from_locale_message(param_dict: dict[Any, Any], locale_message: str) -> Any:
    template = Template(locale_message)
    return template.substitute(param_dict)


def filter_unnamed_columns(df: DataFrame) -> DataFrame:
    return df.loc[:, ~df.columns.astype(str).str.contains('^Unnamed')]


def filter_nan_values(df: DataFrame) -> DataFrame:
    return df.dropna()


def filter_skip_rows_and_remove_skip_column(df: DataFrame) -> DataFrame:
    return df.loc[df['Skipped'].isin([False, None, np.nan]), df.columns != 'Skipped'] \
        if 'Skipped' in df.columns else df


def read_input_request(request: Any, sheet_name: str) -> DataFrame:
    try:
        data = read_excel(io=request, sheet_name=sheet_name, engine='openpyxl') \
            if isinstance(request, ExcelFile) else DataFrame.from_dict(request[sheet_name])

        # Filter rows marked as skip
        data = filter_unnamed_columns(data) if 'Skipped' not in data.columns else data
        data = filter_skip_rows_and_remove_skip_column(data)

    except (ValueError, KeyError):
        data = None

    except TypeError as err:
        logger.info(f'Unexpected input data format: {err}\n{traceback.format_exc()}')
        raise

    return data


def to_dict(df: DataFrame, index: Any = None) -> Any:
    """
    Convert to dictionary
    """
    df = df.set_index(index) if index is not None else df
    return df.T.apply(tuple).to_dict()


def CalculateMaxNumRoutes(Vehicles: list[str],
                          DemandMatrix: NDArray[np.float64],
                          Weight: list[float],
                          Volume: list[float],
                          CapWeight: list[float],
                          CapVolume: list[float]) -> int:
    """Calculates a maximum for the r index (number of routes/trips of a vehicle)

    Args:
        Vehicles (list[str]): List with vehicle names
        DemandMatrix (NDArray[np.float64]): List with demand of each product (columns) by each store (rows)
        Weight (list[float]): List with the mass of each product
        Volume (list[float]): List with the volume of each product
        CapWeight (list[float]): List with the capacity in mass of each vehicle
        CapVolume (list[float]): List with the capacity in volume of each vehicle

    Returns:
        int: Maximum number of r that assures that all demand can be satisfied
    """
    ListBoundRoutes: list[int] = [0]*len(Vehicles)
    for v in range(len(Vehicles)):
        # WEIGHT
        # units each store demands // units vehicle can carry:
        Q_w = DemandMatrix @ np.array(Weight, ndmin=2).T // CapWeight[v]
        # units each store demands % units vehicle can carry:
        R_w = DemandMatrix @ np.array(Weight, ndmin=2).T % CapWeight[v]
        # Trips/routes necessary to satisfy demand for individual stores (according to weight):
        Q_w[R_w > 0] = Q_w[R_w > 0] + 1

        # VOLUME
        Q_v = DemandMatrix @ np.array(Volume, ndmin=2).T // CapVolume[v]
        R_v = DemandMatrix @ np.array(Volume, ndmin=2).T % CapVolume[v]
        Q_v[R_v > 0] = Q_v[R_v > 0] + 1

        # Trips to satisfy demand for individual stores (based on weight and volume):
        MinRoutesPerStore = np.maximum(Q_w, Q_v)
        # Total trips/routes needed to satisfy individual store demand
        MinRoutes = MinRoutesPerStore.sum()

        ListBoundRoutes[v] = MinRoutes
    MaxNumRoutes = max(ListBoundRoutes)

    return MaxNumRoutes
