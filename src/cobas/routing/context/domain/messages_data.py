
from typing import Any


class MessagesData:
    """Raised messages already translated.

    Attributes:
        __warning_messages: Dictionary that contains the warning messages
        for each language {language: [message1, message2, ...]}.
        __error_messages: Dictionary that contains the error messages
        for each language {language: [message1, message2, ...]}.
    """

    def __init__(self) -> None:
        self.__warning_messages: dict[Any, Any] = {}
        self.__error_messages: dict[Any, Any] = {}

    @property
    def error_messages(self) -> dict[Any, Any]:
        return self.__error_messages

    @error_messages.setter
    def error_messages(self, error_messages: dict[Any, Any]) -> None:
        self.__error_messages = error_messages

    def error_language_messages(self, language: str) -> Any:
        return self.__error_messages[language]

    def add_error_message(self, language: str, message: Any) -> None:
        if language not in self.__error_messages:
            self.__error_messages[language] = []
        self.__error_messages[language].append(message)

    @property
    def warning_messages(self) -> dict[Any, Any]:
        return self.__warning_messages

    @warning_messages.setter
    def warning_messages(self, warning_messages: dict[Any, Any]) -> None:
        self.__warning_messages = warning_messages

    def warning_language_messages(self, language: str) -> Any:
        return self.__warning_messages[language]

    def add_warning_message(self, language: str, message: Any) -> None:
        if language not in self.__warning_messages:
            self.__warning_messages[language] = []
        self.__warning_messages[language].append(message)
