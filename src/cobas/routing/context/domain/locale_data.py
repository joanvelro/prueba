from typing import Optional, Any

# from opthimus.routing.constants import Languages, MessageSection
# from opthimus.routing.context.domain.messages_data import MessagesData
# from opthimus.routing.context.message import Message


class Locale:
    """All possible messages translated in all languages

    Attributes:
        locale_data (dict): Dictionary that contains the translation for each message
        (language, section, message_code).
    """

    def __init__(self) -> None:
        self.__locale_data: Optional[dict[Any, Any]] = None

    @property
    def locale_data(self) -> Optional[dict[Any, Any]]:
        return self.__locale_data

    @locale_data.setter
    def locale_data(self, locale_data: dict[Any, Any]) -> None:
        self.__locale_data = locale_data

    # def locale_message(self, language, section, code) -> str:
    #     return self.__locale_data[language][section][code]
