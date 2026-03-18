import logging

from typing import Union, Optional, Any

from cobas.routing.constants import Solvers
from cobas.routing.context.model_data import ModelData
from cobas.routing.factory.solution_factory import SolutionFactory
from cobas.routing.model.engines.pyomo_engine import PyomoEngine
from cobas.routing.model.engines.abstract_engine import MasterEngine

logger = logging.getLogger(__name__)


class Engine:
    """
    This class is in charge of modeling and optimizing the instance defined in
    the input data parameter

    Attributes:
        data (ModelData): Instance of ModelData.
        settings_opt (dict): Optional settings.
        opti_mode (str): Execution mode (packing, shelving, all).
    """

    def __init__(self,
                 data: ModelData,
                 settings_opt: Optional[dict[str, Union[str, float, int]]] = None,
                 ) -> None:
        """
        Initialize a new instance of Engine.
        Args:
            data (ModelData): Instance of ModelData.
            settings_opt (dict): Optional settings.
            opti_mode (str): Execution mode (packing, shelving, all).
        Returns:
            None
          """
        self.__has_solution: Optional[bool] = None
        self.data: ModelData = data
        self.settings_opt: Optional[dict[str, Union[str, float, int]]] = settings_opt
        self.model_engine: MasterEngine = PyomoEngine(data=self.data)

    def execute(self,
                verbosity: bool = False,
                solver: str = Solvers.SCIP,
                save_lp_model: bool = False,
                flag_print_model: bool = False,
                opt_parameters: Optional[dict[str, Any]] = None,
                engine: Optional[str] = "pyomo",
                ) -> None:
        """
        Execute
        """

        logger.info('Execute...\n')
        if engine == "pyomo":
            self.model_engine = PyomoEngine(data=self.data)
        else:
            ValueError()
        self.model_engine.execute(solver=solver,
                                  verbosity=verbosity,
                                  save_lp_model=save_lp_model,
                                  flag_print_model=flag_print_model,
                                  opt_params=opt_parameters)
        if self.has_solution():
            SolutionFactory(self.data, self.model_engine)
        else:
            ValueError()

    def has_solution(self) -> Optional[bool]:  # TODO: Needed? Delete this method??
        """
        Returns:
            has_solution_packing (Bool): Packing model has solution
        """
        self.__has_solution = self.model_engine.has_solution()
        return self.__has_solution
