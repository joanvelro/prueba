from ortools.sat.python import cp_model


class EngineSolutionCallback(cp_model.CpSolverSolutionCallback):
    """
    CpSolver solution callback class
    """
    def __init__(self, name):
        cp_model.CpSolverSolutionCallback.__init__(self)
        self.name = name
        self.store_objective = []
        self.store_lb = []
        self.store_time = []

    def on_solution_callback(self):
        """
        Store objective, bounds and time on solution found
        """
        self.store_objective.append(self.ObjectiveValue())  # best solution value
        self.store_lb.append(self.BestObjectiveBound())  # best bound
        self.store_time.append(self.UserTime())  # time
