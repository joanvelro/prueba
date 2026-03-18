import logging
import re
from string import Template
from typing import Any


logger = logging.getLogger(__name__)


class Message:
    def __init__(self, section: Any, code: Any, **kwargs: Any) -> None:
        self.__section = section.strip()
        self.__code = code.strip()
        self.__params = kwargs

        if len(self.__section) == 0:
            logger.error(f"Error creating message because section is empty - {__name__}")
            raise Exception("Error creating message")
        elif len(self.__code) == 0:
            logger.error(f"Error creating message because code is empty - {__name__}")
            raise Exception("Error creating message")

    def check_locale_message(self, locale_msg: str) -> None:
        expected_params = self.__get_params_from_locale_message(locale_msg)
        unmatched_params = [param for param in expected_params if param not in self.__params.keys()]
        if len(expected_params) != len(self.__params) or len(unmatched_params) > 0:
            logger.error(f"Error creating message: {self.__params} " f"does not fit the pattern {locale_msg}")
            raise Exception("Error creating message")

    def translate_locale_message(self, locale_msg: str) -> Any:
        return self.__replace_params_from_locale_message(self.__params, locale_msg)

    @staticmethod
    def __get_params_from_locale_message(locale_message: str) -> Any:
        return list(set(re.findall(r"\$\{(.*?)\}", locale_message)))

    @staticmethod
    def __replace_params_from_locale_message(param_dict: dict[Any, Any], locale_message: str) -> Any:
        template = Template(locale_message)
        return template.substitute(param_dict)
