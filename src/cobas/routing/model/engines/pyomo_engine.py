import traceback
import time
import logging
from typing import Union, Any, Optional

import pyomo.environ as pyo
from pyomo.util.infeasible import log_infeasible_constraints
from pyomo.opt.base.solvers import SolverFactoryClass

from cobas.routing.context.exception import OpthimusException, OpthimusDataException
from cobas.routing.constants import Solvers, SolverOptions
from cobas.routing.context.model_data import ModelData
from cobas.routing.model.engines.abstract_engine import MasterEngine

logger = logging.getLogger(__name__)


class PyomoEngine(MasterEngine):
    """
    Optimization Engine MILP
    """

    def __init__(self, data: ModelData):
        super().__init__(data)
        self.solution: Optional[bool] = None
        self.status = ''
        self.flag_print_model: Optional[bool] = None
        self.solver = ''

    def has_solution(self) -> Optional[bool]:
        """Check whether the optimization problem has been solved.

        Returns:
            bool: If true, the problem has been solved. Otherwise, false.
        """
        status = self.results.solver.status
        condition = self.results.solver.termination_condition

        max_time_limit = condition == pyo.TerminationCondition.maxTimeLimit
        feasible = condition == pyo.TerminationCondition.optimal or condition == pyo.TerminationCondition.feasible
        self.solution = (status == pyo.SolverStatus.ok and feasible) or \
                        (status == pyo.SolverStatus.aborted and max_time_limit)

        if condition == pyo.TerminationCondition.optimal:
            self.status = 'Optimal'
        if condition == pyo.TerminationCondition.feasible:
            self.status = 'Feasible'
        if condition == pyo.TerminationCondition.infeasible:
            self.status = 'Infeasible'
            if logger.getEffectiveLevel() <= logging.DEBUG:
                log_infeasible_constraints(self.model, logger=logger, log_expression=True, log_variables=True)
                # TODO: Check log_infeasible_constraints and its script

        elif not self.solution:
            logger.error(self.results)
            logger.error(f'Something is wrong -> status {status} and condition {condition}')
            raise OpthimusException('No solution found!')

        return self.solution

    def generate_lp_file(self) -> None:

        lp_file_name = self.model.name + ".lp"
        logger.info('\tGenerating LP model...{}'.format(lp_file_name))
        logger.info("\tdone!")
        self.save_model(file_directory=lp_file_name, variable_names=True)

    def save_model(self, file_directory: str = 'model', variable_names: bool = True) -> Any:
        return self.model.Warehousesrite(file_directory, io_options={"symbolic_solver_labels": variable_names})

    def get_model_dimensions(self) -> tuple[int, int, int]:

        return self.number_variables, self.number_constraints, self.number_objectives

    def execute(self,
                solver: str = 'cbc',
                opt_params: dict[str, Union[float, int, str]] = {'limits/time': 300},
                verbosity: bool = False,
                flag_print_model: bool = False,
                save_lp_model: bool = False) -> None:
        """
        Build and solve the optimization problem modeled.
        Args:
            verbosity (bool): Control verbosity level.
            solver (string): Solver from those compatible with pyomo to be used ('cbc', 'glpk', ...)
        """
        self.solver = solver
        self.flag_print_model = flag_print_model
        try:
            self._build_model()
            self._solve(verbosity, solver, opt_params)

            logger.info('\nExecution completed!')

        except (OpthimusException, OpthimusDataException):
            raise

        except Exception as err:
            logger.exception('There was an unexpected error running the optimization engine')
            raise OpthimusException('There was an unexpected error running the optimization engine') from err

    def __config_solver_params(self,
                               solver: str,
                               opt_params: Optional[dict[str, Union[float, int, str]]] = None) -> SolverFactoryClass:
        """
        Configure the internal solver and its parameters.
         Args:
            solver (str): Name of the internal solver.
            opt_params (dict): Parameters for the internal solver.
        Returns:
            pyo.SolverFactory: A pyo.SolverFactory class instance with the configuration of the internal solver.
        """
        # Define solver: glpk, cbc, cplex, gurobi
        opt_params = dict() if opt_params is None else opt_params

        opt = pyo.SolverFactory(solver)
        opt.options.update(opt_params)

        if solver == Solvers.GLPK:
            opt.options["mipgap"] = opt_params.get("mipgap", 0.001)

        if solver == Solvers.SCIP:
            opt.options[SolverOptions.SCIP_LIMITS_TIME] = opt_params.get(SolverOptions.SCIP_LIMITS_TIME, 150)
            # solving stops, if the relative gap = |primal - dual|/MIN(|dual|,|primal|) is below the given value,
            opt.options[SolverOptions.SCIP_LIMITS_GAP] = opt_params.get(SolverOptions.SCIP_LIMITS_GAP,
                                                                        0.005)  # 0.1 %

        elif solver == Solvers.CBC:
            opt.options['integertolerance'] = opt_params.get('integertolerance', 1e-11)
            opt.options['ratioGAP'] = opt_params.get('ratioGAP', 0.0005)  # (0.05 %)
            opt.options['timeMode'] = opt_params.get('timeMode', 'elapsed')
            opt.options['seconds'] = opt_params.get('seconds', 150)

        elif solver == Solvers.CPLEX:

            opt.options["mipgap"] = opt_params.get("mipgap", 0.001)
            opt.options["timelimit"] = opt_params.get("timelimit", 300)

        elif solver == Solvers.GUROBI:

            opt.options["TimeLimit"] = opt_params.get("TimeLimit", 60 * 15)
            opt.options["GURO_PAR_MIPCLEANUP"] = opt_params.get("GURO_PAR_MIPCLEANUP", 0)
            opt.options["MIPFocus"] = opt_params.get("MIPFocus", 1)
            opt.options['MIPGap'] = opt_params.get('MIPGap', 0.001)

        elif solver == 'couenne':
            pass

        elif solver == 'bonmin':
            opt.options['bonmin.algorithm'] = opt_params.get('bonmin.algorithm', 'B-Hyb')
            opt.options['bonmin.allowable_fraction_gap'] = opt_params.get('bonmin.allowable_fraction_gap', 1e-3)
            # opt.options['bonmin.relative_gap_tolerance'] = opt_params.get('bonmin.relative_gap_tolerance', 0.001)
            # opt.options['integer_tolerance'] = opt_params.get('integer_tolerance', 1e-11)
            # opt.options['iteration_limit'] = opt_params.get('iteration_limit', 1e6)
            opt.options['bonmin.time_limit'] = opt_params.get('bonmin.time_limit', 150)

        return opt

    def _build_model(self) -> None:

        """
        Build Optimization model
        """
        logger.info('Building optimization model...')
        start = time.time()
        self.model = pyo.ConcreteModel(
            name='opthimus-routing-solver',
            doc='Route planning engine for multi-period, multi-vehicle, multi-product last mile transport')
        self.instance = None
        try:
            self._build_sets()
            self._build_parameters()
            self._build_variables()
            self._build_constraints()
            self._build_objective()

            self.number_variables = self.model.nvariables()
            self.number_constraints = self.model.nconstraints()
            self.number_objectives = self.model.nobjectives()
            logger.info('Num. variables: {}'.format(self.number_variables))
            logger.info('Num. constraints: {}'.format(self.number_constraints))
            logger.info('Num. objectives: {}'.format(self.number_objectives))

        except Exception as err:
            logger.exception(f'Error building pyomo model: {err}\n{traceback.format_exc()}')
            self.model = None
            raise OpthimusException('Error building pyomo model') from err

        end = time.time()
        logger.info(f'done! It took {round(end - start, 3)} seconds\n')

    # Model

    def _build_sets(self) -> None:
        # Sets
        self.model.Garages = pyo.Set(initialize=[g.id for g in self.data.garages])
        self.model.Warehouses = pyo.Set(initialize=[w.id for w in self.data.warehouses])
        self.model.Stores = pyo.Set(initialize=[s.id for s in self.data.stores])
        self.model.Products = pyo.Set(initialize=[p.id for p in self.data.products])
        self.model.Vehicles = pyo.Set(initialize=[v.id for v in self.data.vehicles])
        self.model.Routes = pyo.Set(initialize=self.data.routes)
        self.model.VehicleCompatibiliy = pyo.Set(self.model.Vehicles,
                                                 initialize=dict(zip([v.id for v in self.data.vehicles],
                                                                     [v.product_compatib for v in self.data.vehicles])))

    def _build_parameters(self) -> None:
        # Parameters
        self.model.demand = pyo.Param(self.model.Stores, self.model.Products,
                                      initialize=dict(zip([(s.id, p.id)
                                                           for s in self.data.stores for p in self.data.products],
                                                          [s.demand[p.id]
                                                           for s in self.data.stores for p in self.data.products])))
        self.model.capWeight = pyo.Param(self.model.Vehicles,
                                         initialize=dict(zip([v.id for v in self.data.vehicles],
                                                             [v.cap_weight for v in self.data.vehicles])))
        self.model.capVolume = pyo.Param(self.model.Vehicles,
                                         initialize=dict(zip([v.id for v in self.data.vehicles],
                                                             [v.cap_volume for v in self.data.vehicles])))
        self.model.weight = pyo.Param(self.model.Products,
                                      initialize=dict(zip([p.id for p in self.data.products],
                                                          [p.weight for p in self.data.products])))
        self.model.volume = pyo.Param(self.model.Products,
                                      initialize=dict(zip([p.id for p in self.data.products],
                                                          [p.volume for p in self.data.products])))
        self.model.fixedCost = pyo.Param(self.model.Vehicles,
                                         initialize=dict(zip([v.id for v in self.data.vehicles],
                                                             [v.fixed_cost for v in self.data.vehicles])))
        self.model.stock = pyo.Param(self.model.Warehouses, self.model.Products,
                                     initialize=dict(zip([(w.id, p.id)
                                                          for w in self.data.warehouses for p in self.data.products],
                                                         [w.stock[p.id]
                                                          for w in self.data.warehouses for p in self.data.products])))
        self.model.time = pyo.Param(self.model.Warehouses | self.model.Stores | self.model.Garages,
                                    self.model.Warehouses | self.model.Stores | self.model.Garages,
                                    initialize=self.data.map.time_matrix)
        self.model.timeCost = pyo.Param(self.model.Vehicles,
                                        initialize=dict(zip([v.id for v in self.data.vehicles],
                                                            [v.time_cost for v in self.data.vehicles])))
        self.model.workday = pyo.Param(self.model.Vehicles,
                                       initialize=dict(zip([v.id for v in self.data.vehicles],
                                                           [v.workday for v in self.data.vehicles])))
        self.model.garageCap = pyo.Param(self.model.Garages,
                                         initialize=dict(zip([g.id for g in self.data.garages],
                                                             [g.capacity for g in self.data.garages])))

    def _build_variables(self) -> None:
        # Decision Variables
        # TODO: rename variables for clear read
        # TODO: define set index for variables before
        # Movement variable. 1 if vehicle v goes directly from location j to location k with route r (0 otherwise)
        self.model.movement = pyo.Var(self.model.Vehicles,  # x[v,r,j,k]
                                      self.model.Routes,
                                      self.model.Warehouses | self.model.Stores | self.model.Garages,
                                      self.model.Warehouses | self.model.Stores | self.model.Garages,
                                      domain=pyo.Binary)
        # Units variable. Units of item i that warehouse w delivers to store s through vehicle v and route r
        self.model.units = pyo.Var(self.model.Vehicles,  # y[v,r,i,w,s]
                                   self.model.Routes,
                                   self.model.Products,
                                   self.model.Warehouses,
                                   self.model.Stores,
                                   domain=pyo.NonNegativeIntegers)
        # Serves variable. 1 if warehouse w serves store s through vehicle v and route r (0 otherwise)
        self.model.serves = pyo.Var(self.model.Vehicles,  # z[v,r,w,s]
                                    self.model.Routes,
                                    self.model.Warehouses,
                                    self.model.Stores,
                                    domain=pyo.Binary)

    def _build_constraints(self) -> None:
        # Constraints
        # TODO: constraints names in lower case
        self.model.constr_SatisfyDemand = pyo.Constraint(self.model.Stores, self.model.Products,
                                                         rule=self._SatisfyDemand)
        self.model.constr_NotExceedStock = pyo.Constraint(self.model.Warehouses, self.model.Products,
                                                          rule=self._NotExceedStock)
        self.model.constr_NoReturnToStore = pyo.Constraint(self.model.Stores, self.model.Vehicles, self.model.Routes,
                                                           rule=self._NoReturnToStore)
        self.model.constr_NotExceedWeightCap = pyo.Constraint(self.model.Vehicles, self.model.Routes,
                                                              rule=self._NotExceedWeightCap)
        self.model.constr_NotExceedVolumeCap = pyo.Constraint(self.model.Vehicles, self.model.Routes,
                                                              rule=self._NotExceedVolumeCap)
        self.model.constr_SpecialVehicles = pyo.Constraint(self.model.Vehicles, rule=self._SpecialVehicles)
        self.model.constr_RouteContinuity = pyo.Constraint(self.model.Stores, self.model.Vehicles, self.model.Routes,
                                                           rule=self._RouteContinuity)
        self.model.constr_NoSplitting = pyo.Constraint(self.model.Warehouses | self.model.Stores | self.model.Garages,
                                                       self.model.Vehicles,
                                                       self.model.Routes, rule=self._NoSplitting)
        self.model.constr_NoTurnBack = pyo.Constraint(self.model.Warehouses | self.model.Stores | self.model.Garages,
                                                      self.model.Warehouses | self.model.Stores | self.model.Garages,
                                                      self.model.Vehicles,
                                                      self.model.Routes, rule=self._NoTurnBack)
        self.model.constr_NotMultipleRoutesV = pyo.Constraint(self.model.Vehicles, self.model.Routes,
                                                              rule=self._NotMultipleRoutesV)
        self.model.constr_OnlyGo1ToWarehouse = pyo.Constraint(self.model.Vehicles, self.model.Routes,
                                                              rule=self._OnlyGo1ToWarehouse)
        self.model.constr_RelationZ1 = pyo.Constraint(self.model.Products, self.model.Warehouses, self.model.Stores,
                                                      self.model.Vehicles,
                                                      self.model.Routes, rule=self._RelationZ1)
        self.model.constr_RelationZ2 = pyo.Constraint(self.model.Warehouses, self.model.Stores, self.model.Vehicles,
                                                      self.model.Routes,
                                                      rule=self._RelationZ2)
        self.model.constr_RelationZ3 = pyo.Constraint(self.model.Warehouses, self.model.Stores, self.model.Vehicles,
                                                      self.model.Routes,
                                                      rule=self._RelationZ3)
        self.model.constr_Route0 = pyo.Constraint(self.model.Vehicles, rule=self._Route0)
        # self.model.constr_NoOutOfGmore1 = pyo.Constraint(self.model.Garages, self.model.Vehicles,
        #                                                  rule=self._NoOutOfGmore1)
        self.model.constr_NoOutOfGmore1 = pyo.Constraint(self.model.Vehicles, rule=self._NoOutOfGmore1)
        self.model.constr_OutOfGaragOnlyIn0 = pyo.Constraint(self.model.Vehicles, rule=self._OutOfGaragOnlyIn0)
        # self.model.constr_StartFromGarage = pyo.Constraint(self.model.Vehicles, rule=self._StartFromGarage)
        self.model.constr_StartFromGarage = pyo.Constraint(self.model.Vehicles, self.model.Routes,
                                                           rule=self._StartFromGarage)
        self.model.constr_ReturnToGarage = pyo.Constraint(self.model.Vehicles, rule=self._ReturnToGarage)
        self.model.constr_NotExceedGarageCap = pyo.Constraint(self.model.Garages, rule=self._NotExceedGarageCap)
        self.model.constr_NotExceedWorkday = pyo.Constraint(self.model.Vehicles, rule=self._NotExceedWorkday)
        self.model.constr_PrecedingRoute = pyo.Constraint(self.model.Vehicles,
                                                          self.model.Routes - pyo.Set(initialize=[0]),
                                                          self.model.Warehouses, rule=self._PrecedingRoute)

    def _build_objective(self) -> None:
        # Objective Function
        # TODO: objective funciion lower case and better name

        self.model.objective_function = pyo.Objective(rule=self._objective_func_expression, sense=pyo.minimize)

    def _objective_func_expression(self, mod: pyo.ConcreteModel) -> Any:
        first_term = sum(mod.fixedCost[v] * mod.movement[v, 1, j, k] for v in mod.Vehicles for k in mod.Stores
                         for j in mod.Warehouses)
        second_term = sum(mod.timeCost[v] * mod.time[j, k] * mod.movement[v, r, j, k] for r in mod.Routes
                          for v in mod.Vehicles
                          for j in (mod.Warehouses | mod.Stores | mod.Garages)
                          for k in (mod.Warehouses | mod.Stores | mod.Garages))
        return first_term + second_term

    def _solve(self, verbosity: bool = False, solver: str = 'cbc',
               opt_parameters: dict[str, Union[float, int, str]] = {'limits/time': 300}) -> None:
        """
        Solve optimization model instance
        """
        try:
            opt = self.__config_solver_params(solver, opt_parameters)

            start = time.time()
            logger.info('Solving pyomo problem...')

            self.results = opt.solve(self.model, tee=verbosity)

            if self.flag_print_model:
                # self.instance.pprint()
                logger.info(self.results.problem())
                logger.info(self.results.Solver())

            logger.info(f'done! It took {round(time.time() - start, 3)} seconds\n')

            if self.has_solution():
                logger.info('Solution founded')

                optVal = pyo.value(self.model.objective_function)

                print('\n')
                print('Objective: {}'.format(optVal))
                print('\n')

        except (OpthimusException, OpthimusDataException):
            raise

        except Exception as err:
            logger.exception(f'Error solving pyomo optimization problem: {err}\n{traceback.format_exc()}')
            self.results = None
            raise OpthimusException('Error solving pyomo optimization problem') from err

    # Satisfy stores demand of product p
    @staticmethod
    def _SatisfyDemand(mod: pyo.ConcreteModel, store: str, product: str) -> Any:
        return (sum(mod.units[vehicle, route, product, warehouse, store]
                    for route in mod.Routes for vehicle in mod.Vehicles for warehouse in mod.Warehouses)
                == mod.demand[store, product])  # or >=

    # Not exceed stock of warehouse w for any product p
    @staticmethod
    def _NotExceedStock(mod: pyo.ConcreteModel, warehouse: str, product: str) -> Any:
        return (sum(mod.units[vehicle, route, product, warehouse, store]
                    for route in mod.Routes for vehicle in mod.Vehicles for store in mod.Stores)
                <= mod.stock[warehouse, product])

    # Routes only visit at most once each store
    @staticmethod
    def _NoReturnToStore(mod: pyo.ConcreteModel, store: str, vehicle: str, route: int) -> Any:
        return sum(mod.movement[vehicle, route, node, store] for node in mod.Warehouses | mod.Stores) <= 1

    # Vehicles cannot exceed their weight capacity
    @staticmethod
    def _NotExceedWeightCap(mod: pyo.ConcreteModel, vehicle: str, route: int) -> Any:
        weight_carried = sum(mod.weight[product] * mod.units[vehicle, route, product, warehouse, store]
                             for store in mod.Stores for warehouse in mod.Warehouses for product in mod.Products)
        return weight_carried <= mod.capWeight[vehicle]

    # Vehicles cannot exceed their volume capacity
    @staticmethod
    def _NotExceedVolumeCap(mod: pyo.ConcreteModel, vehicle: str, route: int) -> Any:
        volume_carried = sum(mod.volume[product] * mod.units[vehicle, route, product, warehouse, store]
                             for store in mod.Stores for warehouse in mod.Warehouses for product in mod.Products)
        return volume_carried <= mod.capVolume[vehicle]

    # Special Vehicles
    @staticmethod
    def _SpecialVehicles(mod: pyo.ConcreteModel, vehicle: str) -> Any:
        list_not_compatib_products = list(set(mod.Products[None]) - set(mod.VehicleCompatibiliy[vehicle]))
        # Si no hay incompatibilidades para ese vehiculo, i.e. puede llevar cualquier product, esta restriccion no
        # tiene sentido y devolvemos TRUE. Necesario para no obtener un error
        if list_not_compatib_products == []:
            return pyo.Constraint.Skip
        else:  # En otro caso
            return sum(mod.units[vehicle, route, product, warehouse, store]
                       for route in mod.Routes for store in mod.Stores for warehouse in mod.Warehouses
                       for product in list_not_compatib_products) == 0

    # Route continuity
    @staticmethod
    def _RouteContinuity(mod: pyo.ConcreteModel, store: str, vehicle: str, route: int) -> Any:
        return (sum(mod.movement[vehicle, route, prev_node, store]
                    for prev_node in mod.Warehouses | mod.Stores)
                - sum(mod.movement[vehicle, route, store, next_node]
                      for next_node in mod.Warehouses | mod.Stores | mod.Garages)
                == 0)

    # Vehicles/route can not start from same node twice (splitting)
    @staticmethod
    def _NoSplitting(mod: pyo.ConcreteModel, start_node: str, vehicle: str, route: int) -> Any:
        return sum(mod.movement[vehicle, route, start_node, end_node]
                   for end_node in mod.Warehouses | mod.Stores | mod.Garages) <= 1

    # No turn backs
    @staticmethod
    def _NoTurnBack(mod: pyo.ConcreteModel, start_node: str, end_node: str, vehicle: str, route: int) -> Any:
        return (mod.movement[vehicle, route, start_node, end_node]
                + mod.movement[vehicle, route, end_node, start_node] <= 1)

    # Vehicle v cannot start 2 routes from 2 warehouses SOBRA?!?!?!?
    @staticmethod
    def _NotMultipleRoutesV(mod: pyo.ConcreteModel, vehicle: str, route: int) -> Any:
        return sum(mod.movement[vehicle, route, warehouse, store]
                   for store in mod.Stores for warehouse in mod.Warehouses) <= 1

    # A route can only go to a warehouse once
    @staticmethod
    def _OnlyGo1ToWarehouse(mod: pyo.ConcreteModel, vehicle: str, route: int) -> Any:
        return (sum(mod.movement[vehicle, route, start_node, warehouse]
                    for warehouse in mod.Warehouses for start_node in mod.Warehouses | mod.Stores | mod.Garages)
                <= 1)

    # Relation x and y via z (1) / Si w envia algo de i a s via v -> z[w,s,v]=1
    @staticmethod
    def _RelationZ1(mod: pyo.ConcreteModel, product: str, warehouse: str, store: str, vehicle: str, route: int) -> Any:
        return (mod.units[vehicle, route, product, warehouse, store]
                <= mod.stock[warehouse, product] * mod.serves[vehicle, route, warehouse, store])

    # Relation x and y via z  (2)
    @staticmethod
    def _RelationZ2(mod: pyo.ConcreteModel, warehouse: str, store: str, vehicle: str, route: int) -> Any:
        # Si w envia/conectado con s via v-r -> existe arista de v-r que llega a s
        # return sum(mod.movement[v,r,j,s] for j in pyo.Set(initialize=[w]) | mod.Stores) >= mod.serves[v,r,w,s] # Error
        return (sum(mod.movement[vehicle, route, start_node, store]
                    for start_node in [warehouse] + list(mod.Stores[None]))
                >= mod.serves[vehicle, route, warehouse, store])

    # Relation x and y via z  (3)
    @staticmethod
    def _RelationZ3(mod: pyo.ConcreteModel, warehouse: str, store: str, vehicle: str, route: int) -> Any:
        # Si w envia conectado con s via v-r -> existe arista de v-r que una a w con alguna tienda k
        return (sum(mod.movement[vehicle, route, warehouse, some_store] for some_store in mod.Stores)
                >= mod.serves[vehicle, route, warehouse, store])

    # Route r=0 goes from a garage to a warehouse only
    @staticmethod
    def _Route0(mod: pyo.ConcreteModel, vehicle: str) -> Any:
        return sum(mod.movement[vehicle, 0, start_node, end_node]
                   for end_node in mod.Stores | mod.Garages for start_node in mod.Warehouses | mod.Stores) == 0

    # Vehicle v cannot leave G more than one time (start of vehicle workday)
    # @staticmethod
    # def _NoOutOfGmore1(mod: pyo.ConcreteModel, j, v):
    #     return sum(mod.movement[v,r,j,k] for r in mod.Routes for k in mod.Warehouses | mod.Stores | mod.Garages) <= 1

    # Vehicle v can at most once leave from one garage g in G to another node
    @staticmethod
    def _NoOutOfGmore1(mod: pyo.ConcreteModel, vehicle: str) -> Any:
        return sum(mod.movement[vehicle, route, start_garage, end_node]
                   for start_garage in mod.Garages for route in mod.Routes
                   for end_node in mod.Warehouses | mod.Stores | mod.Garages) <= 1

    # Vehicles can only leave from a garage to another node in route/trip number 0
    @staticmethod
    def _OutOfGaragOnlyIn0(mod: pyo.ConcreteModel, vehicle: str) -> Any:
        return sum(mod.movement[vehicle, route, start_garage, end_node]
                   for start_garage in mod.Garages for end_node in mod.Warehouses | mod.Stores | mod.Garages
                   for route in mod.Routes - [0]) <= 1

    # All vehicle that is used, r=1 from a w to s, starts a r=0 from a g to a w
    # @staticmethod
    # def _StartFromGarage(mod: pyo.ConcreteModel, v):
    #    return (sum(mod.movement[v,1,j,k] for k in mod.Stores for j in mod.Warehouses)
    #            - sum(mod.movement[v,0,j,k] for k in mod.Warehouses for j in mod.Garages) == 0)

    # All vehicle that is used, starts a r=0 from a g to a w
    @staticmethod
    def _StartFromGarage(mod: pyo.ConcreteModel, vehicle: str, route: int) -> Any:
        return (sum(mod.movement[vehicle, route, start_warehouse, end_store]
                    for end_store in mod.Stores for start_warehouse in mod.Warehouses)
                - sum(mod.movement[vehicle, 0, start_garage, end_warehouse]
                      for end_warehouse in mod.Warehouses for start_garage in mod.Garages) <= 0)

    # All vehicle that starts in a G, i.e. is used, returns to a garage
    @staticmethod
    def _ReturnToGarage(mod: pyo.ConcreteModel, vehicle: str) -> Any:
        return (sum(mod.movement[vehicle, 0, start_garage, end_warehouse]
                    for end_warehouse in mod.Warehouses for start_garage in mod.Garages)
                - sum(mod.movement[vehicle, route, start_store, end_garage]
                      for route in mod.Routes for end_garage in mod.Garages for start_store in mod.Stores) == 0)

    # Not exceed garage capacity
    @staticmethod
    def _NotExceedGarageCap(mod: pyo.ConcreteModel, garage: str) -> Any:
        return (sum(mod.movement[vehicle, route, node, garage]
                    for route in mod.Routes for vehicle in mod.Vehicles for node in mod.Stores)
                <= mod.garageCap[garage])

    # Not exceed workday time units
    @staticmethod
    def _NotExceedWorkday(mod: pyo.ConcreteModel, vehicle: str) -> Any:
        return (sum(mod.movement[vehicle, route, start_node, end_node] * mod.time[start_node, end_node]
                    for route in mod.Routes for start_node in mod.Warehouses | mod.Stores
                    for end_node in mod.Warehouses | mod.Stores)
                <= mod.workday[vehicle])

    # Existance of preceding route that ends in starting warehouse
    @staticmethod
    def _PrecedingRoute(mod: pyo.ConcreteModel, vehicle: str, route: int, warehouse: str) -> Any:
        # (for all minus route 0)
        return (sum(mod.movement[vehicle, route, warehouse, store] for store in mod.Stores)
                - sum(mod.movement[vehicle, route - 1, start_node, warehouse]
                      for start_node in mod.Stores | mod.Garages) == 0)
