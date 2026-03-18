from enum import Enum, unique
from typing import Any


class StringEnum(str, Enum):
    """This class is the base string enumerate."""

    def __str__(self) -> Any:
        return self.value

    @classmethod
    def list(cls) -> list[Any]:
        return list(map(lambda c: c.value, cls))  # type: ignore


@unique
class RequestExcelSheets(StringEnum):
    """This enumerates contains all the sheet names (request keys)."""
    LAYOUT = 'Layout'
    NODES = 'Nodes'
    RACKS = 'Racks'


@unique
class RequestNodesCols(StringEnum):
    """Contains all column definitions of the nodes sheet."""

    NODE_NAME = "NodeName"
    NODE_TYPE = "NodeType"
    NODE_PROCESSING_TIME = "NodeProcessingTime"
    NODE_CAPACITY = "NodeCapacity"
    NODE_NAME_CONNECTION = "NodeNameConnection"
    TIME_BETWEEN_NODES = "TimeBetweenNodes"
    CONVEYOR_NAME = "ConveyorName"


@unique
class RequestRacksCols(StringEnum):
    """Contains all column definitions of the racks sheet."""

    RACK_NAME = "RackName"
    RACK_CHECKPOINTS = "RackCheckpoints"


@unique
class ResponseExcelSheets(StringEnum):
    """This enumerates contains all the column names (request and response) and temporal column names of DataFrames."""
    SOLUTION_ROUTES = 'SolutionRoutes'
    SOLUTION_RACKS = 'SolutionRacks'


@unique
class ResponseCols(StringEnum):
    """Contains all column definitions of the nodes sheet."""

    RACK_NAME_SOL = "Rack"
    RACK_ROUTE_SOL = "Route"
    ROUTE_COST_SOL = "RouteCost"
    RACK_NODE_SOL = "Node"
    NODE_START_TIME_SOL = "NodeStartTime"
    NODE_END_TIME_SOL = "NodeEndTime"
    NODE_DURATION_SOL = "NodeDuration"
    WORKFLOW_START = "Start"
    WORKFLOW_END = "End"


@unique
class Config(StringEnum):
    """This enumerates contains all the configuration parameters of the project."""
    ENCODING = 'utf-8'
    DATE_FORMAT = 'iso'
    ENGINE = 'openpyxl'


@unique
class MessagesType(StringEnum):
    """This enumerate contains all the type of message types"""
    ERRORS = 'errors'
    WARNINGS = 'warnings'


@unique
class Languages(StringEnum):
    """This enumerate contains all the planning languages names for
    the messages."""
    EN = "en"
    ES = "es"


@unique
class ExceptionCodes(StringEnum):
    SOLVER_NOT_SUPPORTED = "solver_not_supported"
    ERROR_RUNNING_ENGINE = "error_running_engine"
    ERROR_BUILDING_MODEL = "error_building_model"
    ERROR_NO_SOLUTION = "error_no_solution"
    ERROR_SOLVING = "error_solving"
    ERROR_GENERATING_MODEL = "error_generating_model"
    ERRORS_SOLUTION_CHECKER = "error_solution_checker"
    ERROR_STRUCTURE_ANALYZER = "error_structure_analyzer"
    ERROR_COHERENCE_ANALYZER = "error_coherence_analyzer"


@unique
class MessageSection(StringEnum):
    EXCEL_CONVERTER = "ExcelConverterMessages"
    DATA_STRUCTURE = "DataStructureAnalyzerMessages"
    DATA_COHERENCE = "DataCoherenceAnalyzerMessages"
    DATA_EFFICIENCY = "DataEfficiencyAnalyzerMessages"
    SOLUTION = "SolutionAnalyzerMessages"
    RESPONSE = "ResponseAnalyzerMessages"
    CHECKER = "CheckerMessages"
    EXCEPTION = "ExceptionMessages"
    WARNING = "WarningMessages"


@unique
class Solvers(StringEnum):
    """This enumerate contains all the accepted solvers of the project."""
    GUROBI_DIRECT = "gurobi_direct"
    CBC = "cbc"
    GLPK = "GLPK"
    GUROBI = "gurobi"
    SCIP = "scip"
    CPLEX = "cplex"
    LOCALSOLVER = "localsolver"
    BONMIN = 'bonmin'
    COUENNE = 'couenne'
    HIGHS = 'appsi_highs'


@unique
class SolverOptions(StringEnum):
    """This enumerates contains all the sheet names (request keys)."""
    MIPGAP = 'mipgap'
    GUROBI_TIME_LIMIT = 'TimeLimit'
    SCIP_LIMITS_TIME = 'limits/time'
    SCIP_LIMITS_GAP = 'limits/gap'
    CBC_INTEGER_TOLERANCE = 'integertolerance'
    CBC_RATIO_GAP = 'ratioGAP'
    CBC_TIME_MODE = 'timeMode'
    CBC_SECONDS = 'seconds'
    ELAPSED = 'ELAPSED'
    BONMIN_ALGORITHM = 'bonmin.algorithm'
    BONMIN_FRACTION_GAP = 'bonmin.allowable_fraction_gap'
    BONMIN_TIME_LIMIT = 'bonmin.time_limit'


@unique
class Codes(StringEnum):
    """
    This enumerate contains all the codes for the errors and warnings of the project.
    """

    INVALID_KEY = "invalid_keys"
    INVALID_FORMAT = "invalid_format"
    UNDEFINED_KEY = "undefined_key"
    MISSING_KEYS = "missing_keys"


@unique
class WarningCodes(StringEnum):
    """This enumerate contains all the codes for the warnings"""

    EFFICIENCY_ACTIONS_APPLIED = "efficiency_actions_applied"
    ROWS_WITH_NANS = "warning_rows_with_nans"
    DUPLICATED_ROWS = "warning_duplicated_rows"
    DEMAND_NULL = "warning_demand_null"
    INITIAL_LEVEL = "warning_no_initial_level"
    DEMAND_NEGATIVE = "warning_negative_demand"
