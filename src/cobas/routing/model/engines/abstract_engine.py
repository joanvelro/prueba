import logging
from typing import Optional

from abc import ABC, abstractmethod

from cobas.routing.context.model_data import ModelData

logger = logging.getLogger(__name__)


class MasterEngine(ABC):
    """
    Engine responsible for coordinating and executing other engines.
    """

    def __init__(self, data: ModelData) -> None:
        """
        Initialize a new instance of MasterEngine.

        Args:
            data (ModelData): Instance of ModelData.

        Returns:
            None
        """
        self.data = data

    @abstractmethod
    def execute(self) -> None:
        pass

    @abstractmethod
    def has_solution(self) -> Optional[bool]:
        pass
