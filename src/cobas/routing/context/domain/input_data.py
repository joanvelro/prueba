from typing import Optional


class InputData:
    """

    """

    def __init__(self) -> None:
        self.__input_dict: Optional[list[dict]] = None
        self.__racks: Optional[list[dict]] = None
        self.__layout: Optional[dict] = None
        self.__edge_times: Optional[dict] = None
        self.__nodes_origin: Optional[list[str]] = None
        self.__nodes_turntable: Optional[list[str]] = None
        self.__nodes_buffer: Optional[list[str]] = None
        self.__nodes_analyzer: Optional[list[str]] = None

    # -----------------------------------------------------------------------------------------------------------------
    def __str__(self) -> str:
        return "Input Data"

    def __repr__(self) -> str:
        return "Input Data"

    # -----------------------------------------------------------------------------------------------------------------

    @property
    def input_dict(self) -> Optional[list[dict]]:
        return self.__input_dict

    @input_dict.setter
    def input_dict(self, input_dict: list[dict]) -> None:
        self.__input_dict = input_dict

    @property
    def racks(self) -> Optional[list[dict]]:
        return self.__racks

    @racks.setter
    def racks(self, racks: list[dict]) -> None:
        self.__racks = racks

    @property
    def layout(self) -> Optional[dict]:
        return self.__layout

    @layout.setter
    def layout(self, layout: dict) -> None:
        self.__layout = layout

    @property
    def edge_times(self) -> Optional[dict]:
        return self.__edge_times

    @edge_times.setter
    def edge_times(self, edge_times: dict) -> None:
        self.__edge_times = edge_times

    @property
    def nodes_origin(self) -> Optional[list[str]]:
        return self.__nodes_origin

    @nodes_origin.setter
    def nodes_origin(self, nodes_origin: list[str]) -> None:
        self.__nodes_origin = nodes_origin

    @property
    def nodes_turntable(self) -> Optional[list[str]]:
        return self.__nodes_turntable

    @nodes_turntable.setter
    def nodes_turntable(self, nodes_turntable: list[str]) -> None:
        self.__nodes_turntable = nodes_turntable

    @property
    def nodes_buffer(self) -> Optional[list[str]]:
        return self.__nodes_buffer

    @nodes_buffer.setter
    def nodes_buffer(self, nodes_buffer: list[str]) -> None:
        self.__nodes_buffer = nodes_buffer

    @property
    def nodes_analyzer(self) -> Optional[list[str]]:
        return self.__nodes_analyzer

    @nodes_analyzer.setter
    def nodes_analyzer(self, nodes_analyzer: list[str]) -> None:
        self.__nodes_analyzer = nodes_analyzer
