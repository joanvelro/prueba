import logging
from typing import Optional, Dict, Any

from cobas.routing.analyzer.coherence_analyzer import CoherenceAnalyzer
from cobas.routing.analyzer.efficiency_analyzer import EfficiencyAnalyzer
from cobas.routing.analyzer.structure_analyzer import StructureAnalyzer
from cobas.routing.constants import ExceptionCodes, WarningCodes
from cobas.routing.context.exception import OpthimusDataException
from cobas.routing.context.model_data import ModelData
from cobas.routing.context.warning import OpthimusDataWarning


logger = logging.getLogger(__name__)


class Analyzer(StructureAnalyzer, CoherenceAnalyzer, EfficiencyAnalyzer):
    """
    Main class for of input data analysis. It includes: structure, coherence and efficiency analysis.
    """
    def __init__(self) -> None:
        self.__model_data = None

        self.model_data: ModelData
        self.input_dict: dict[str, Any]
        self.solution_dict: dict[str, Any]

        StructureAnalyzer.__init__(self)
        CoherenceAnalyzer.__init__(self)
        EfficiencyAnalyzer.__init__(self)

    # -----------------------------------------------------------------------------------------------------------------
    def __str__(self) -> str:
        return "Analyzer"

    def __repr__(self) -> str:
        return "Analyzer"

    # -----------------------------------------------------------------------------------------------------------------
    @property
    def model_data(self) -> ModelData:
        return self.__model_data

    @model_data.setter
    def model_data(self, model_data: ModelData) -> None:
        self.__model_data = model_data

    # -----------------------------------------------------------------------------------------------------------------
    def analyze(self,
                model_data: ModelData,
                input_dict: Optional[dict[str, Any]] = None,
                mode: str = 'All') -> None:
        """
        Main method for execute analysis
        Args:
            model_data (ModelData): Input model data class instance.
            input_dict (dict): dictionary with input data.
            mode (str): Analyze all (structure, coherence and efficiency) or one specific.
        """

        self.model_data = model_data

        if mode == 'All' or mode == 'structure':
            self.analyze_structure(input_dict=input_dict, model_data=self.model_data)
        if mode == 'All' or mode == 'coherence':
            self.analyze_coherence(input_dict=input_dict, model_data=self.model_data)
        if mode == 'All' or mode == 'efficiency':
            self.analyze_efficiency(input_dict=input_dict, model_data=self.model_data)

    # -----------------------------------------------------------------------------------------------------------------
    def analyze_structure(self,
                          model_data: ModelData,
                          input_dict: Optional[dict[str, Any]]
                          ) -> None:
        """
        Method to execute structure analysis.
        Args:
            model_data: Input model data class instance.
            input_dict: dictionary with input data.
        Raises:
            DataException: If errors are reported.
        """
        logger.info('Analyzing structure...')

        # Execute method of StructureAnalyzer
        self.analyze_structure_of_data(
            model_data=model_data,
            input_dict=input_dict,
        )
        if len(self.model_data.error_messages) != 0:
            for message in self.model_data.error_messages['en']:
                logger.error('\t{}'.format(message))
            raise OpthimusDataException(
                message=ExceptionCodes.ERROR_STRUCTURE_ANALYZER,
                errors_dict=self.model_data.error_messages,
            )

    # -----------------------------------------------------------------------------------------------------------------
    def analyze_efficiency(self,
                           model_data: ModelData,
                           input_dict: Optional[dict[str, Any]]
                           ) -> None:
        """
        Method to execute efficiency analysis.
        Args:
           model_data: Input model data class instance.
           input_dict: dictionary with input data.
        Raises:
           DataException: If errors are reported.
        """
        logger.info('Analyzing efficiency...')

        self.analyze_efficiency_of_data(
            model_data=model_data,
            input_dict=input_dict,
        )

        if len(self.model_data.warning_messages) != 0:
            for message in self.model_data.warning_messages['en']:
                logger.info('\t{}'.format(message))
            OpthimusDataWarning(
                message=WarningCodes.EFFICIENCY_ACTIONS_APPLIED,
                warnings_dict=self.model_data.warning_messages,
            )

    # -----------------------------------------------------------------------------------------------------------------
    def analyze_coherence(self,
                          model_data: ModelData,
                          input_dict: Dict[Any, Any]
                          ) -> None:
        """
        Method to execute coherence analysis.
        Args:
           model_data: Input model data class instance.
           input_dict: dictionary with input data.
        Raises:
           DataException: If errors are reported.
        """
        logger.info('Analyzing coherence...')

        self.analyze_coherence_of_data(
            model_data=model_data,
            input_dict=input_dict,
        )

        if len(self.model_data.error_messages) != 0:
            for message in self.model_data.error_messages['en']:
                logger.error('\t{}'.format(message))
            raise OpthimusDataException(
                message=ExceptionCodes.ERROR_COHERENCE_ANALYZER,
                errors_dict=self.model_data.error_messages,
            )
