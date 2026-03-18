from typing import Optional, Any

from cobas.routing.context.model_data import ModelData


class EfficiencyAnalyzer:
    """
    Class for efficiency analysis.
    """

    def __init__(self) -> None:
        self.input_data: dict[str, Any] = dict()
        self.model_data: ModelData = ModelData()

    def analyze_efficiency_of_data(self,
                                   model_data: ModelData,
                                   input_dict: Optional[dict[str, Any]],
                                   ) -> None:
        """
        Analyze efficiency of input data instance
        Args:
            model_data: ModelData instance.
            input_dict: Input data dictionary with data.
        """
        if input_dict is not None:

            self.__analyze_efficiency_of_layout(model_data)

    @staticmethod
    def __analyze_efficiency_of_layout(model_data: ModelData) -> None:
        """
        """
        pass


