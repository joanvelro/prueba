from cobas.routing.context.domain.input_data import InputData
from cobas.routing.context.domain.solution import Solution
from cobas.routing.context.domain.locale_data import Locale
from cobas.routing.context.domain.messages_data import MessagesData


class ModelData(InputData, Solution, Locale, MessagesData):
    """This class provides access to all the available data
    through inheritance.

    Attributes:
        InputData: class of type InputData with everything relating to the particular instance to solve
        Solution: class of type InputData with the solution
        Locale: _description_
        MessagesData: _description_
    """

    # TODO: mejorar tipado
    def __init__(self) -> None:
        InputData.__init__(self)
        Solution.__init__(self)
        Locale.__init__(self)
        MessagesData.__init__(self)

    # -----------------------------------------------------------------------------------------------------------------
    def __str__(self) -> str:
        return "Model data"

    def __repr__(self) -> str:
        return "Model data"
