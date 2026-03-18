from typing import Optional, Any, List, Tuple


class Solution:
    """
    This class defines the solution model data
    """

    def __init__(self) -> None:
        # sol_rack_timeline: expected to be a list of tuples (name, node, start, end, duration)
        self.__sol_rack_timeline: Optional[List[Tuple[Any, Any, Any, Any, Any]]] = None
        # sol_rack_route_selected: expected to be a list of tuples (name, path, cost)
        self.__sol_rack_route_selected: Optional[List[Tuple[Any, Any, Any]]] = None
        # sol_objective_value: expected to be a float with the value of the objective function for the solution
        self.__sol_objective_value: Optional[float] = None

    # --------------------------------------------------------------------------------------------------
    def __str__(self) -> str:
        return "Solution Data"

    def __repr__(self) -> str:
        return "Solution Data"

    # --------------------------------------------------------------------------------------------------

    @property
    def sol_rack_timeline(self) -> Optional[List[Tuple[Any, Any, Any, Any, Any]]]:
        """List of tuples describing the timeline for each rack: (name, node, start, end, duration)."""
        return self.__sol_rack_timeline

    @sol_rack_timeline.setter
    def sol_rack_timeline(self, value: List[Tuple[Any, Any, Any, Any, Any]]) -> None:
        self.__sol_rack_timeline = value

    # --------------------------------------------------------------------------------------------------
    @property
    def sol_rack_route_selected(self) -> Optional[List[Tuple[Any, Any, Any]]]:
        """List of tuples describing selected routes per rack: (name, path, cost)."""
        return self.__sol_rack_route_selected

    @sol_rack_route_selected.setter
    def sol_rack_route_selected(self, value: List[Tuple[Any, Any, Any]]) -> None:
        self.__sol_rack_route_selected = value

    # --------------------------------------------------------------------------------------------------
    @property
    def sol_objective_value(self) -> Optional[float]:
        """Value of the objective function for the solution."""
        return self.__sol_objective_value

    @sol_objective_value.setter
    def sol_objective_value(self, value: float) -> None:
        self.__sol_objective_value = value
