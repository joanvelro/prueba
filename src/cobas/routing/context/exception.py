from typing import Any


class OpthimusException(Exception):
    """ Opthimus runtime exception. """

    def __init__(self, message: Any) -> None:  # real signature unknown
        super().__init__(message)


class OpthimusDataException(Exception):
    """Opthimus Data exception."""

    def __init__(self, message: Any, errors_dict: dict[str, list[Any]]) -> None:
        super().__init__(message)
        self.__errors_dict = errors_dict

    @property
    def errors_dict(self) -> dict[str, list[Any]]:
        return self.__errors_dict

    @errors_dict.setter
    def errors_dict(self, errors_dict: dict[str, list[Any]]) -> None:
        self.__errors_dict = errors_dict


class OpthimusUnfeasibleException(OpthimusDataException):
    """ Opthimus unfeasible instance exception. """
    def __init__(self, message: Any, errors_dict: dict[str, list[Any]]) -> None:
        super().__init__(message, errors_dict)
