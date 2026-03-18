from pydantic.dataclasses import dataclass, Field
import pandas as pd


@dataclass(config=dict(arbitrary_types_allowed=True))
class Response:
    """Response data class

    Class that contains the results of the scheduling model.
        df_routes (DataFrame): Daily route itinerary
        df_centers (DataFrame): Daily center information (demands served and pending demands)
        df_costs (DataFrame): Daily costs information
    """
    df_solution_racks: pd.DataFrame = Field(default_factory=pd.DataFrame)
    df_solution_routes: pd.DataFrame = Field(default_factory=pd.DataFrame)

    class Config:
        arbitrary_types_allowed = True
