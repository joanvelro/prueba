from typing import Dict, List, Any


class OpthimusWarning(Warning):
    """Opthimus runtime warning."""

    def __init__(self, message: Any) -> None:
        super().__init__(message)


class OpthimusDataWarning(Warning):
    """Opthimus Data warning."""

    def __init__(self, message: Any, warnings_dict: Dict[str, List[str]]) -> None:
        super().__init__(message)
        self.__warnings_dict = warnings_dict

    @property
    def warnings_dict(self) -> Dict[str, List[str]]:
        return self.__warnings_dict

    @warnings_dict.setter
    def warnings_dict(self, warnings_dict: Dict[str, List[str]]) -> None:
        self.__warnings_dict = warnings_dict
