import logging

from pandas import DataFrame

from cobas.routing.context.model_data import ModelData
from cobas.routing.context.exception import OpthimusException
from cobas.routing.model.engines.abstract_engine import MasterEngine

logger = logging.getLogger(__name__)


class SolutionFactory(object):
    """
    This class is in charge of converting the solution of the Engine class into a structured solution format.

    Attributes:
        __model_data (ModelData): Instance of ModelData with results.
    """

    def __init__(self, model_data: ModelData, engine: MasterEngine) -> None:
        self._model_data: ModelData = model_data
        self._engine: MasterEngine = engine
        self._generate_soltion()

    def _generate_soltion(self) -> None:
        try:
            logger.info('\n')
            logger.info('Building solution...')
            varX = DataFrame([[(v, r, j, k), v, r, j, k, round(self._engine.model.movement[(v, r, j, k)]())]
                              for v in [v.id for v in self._model_data.vehicles]  # self.__model_data.get_vehicles()
                              for r in self._model_data.routes  # self.__model_data.get_routes()
                              for j in ([w.id for w in self._model_data.warehouses]
                                        + [s.id for s in self._model_data.stores]
                                        + [g.id for g in self._model_data.garages])
                              for k in ([w.id for w in self._model_data.warehouses]
                                        + [s.id for s in self._model_data.stores]
                                        + [g.id for g in self._model_data.garages])],
                             columns=['id', 'v', 'r', 'j', 'k', 'value'])
            varY = DataFrame([[(v, r, p, w, s), v, r, p, w, s, round(self._engine.model.units[(v, r, p, w, s)]())]
                             for v in [v.id for v in self._model_data.vehicles]
                             for r in self._model_data.routes
                             for p in [p.id for p in self._model_data.products]
                             for w in [w.id for w in self._model_data.warehouses]
                             for s in [s.id for s in self._model_data.stores]],
                             columns=['id', 'v', 'r', 'p', 'w', 's', 'value'])
            varZ = DataFrame([[(v, r, w, s), v, r, w, s, round(self._engine.model.serves[(v, r, w, s)]())]
                             for v in [v.id for v in self._model_data.vehicles]
                             for r in self._model_data.routes
                             for w in [w.id for w in self._model_data.warehouses]
                             for s in [s.id for s in self._model_data.stores]],
                             columns=['id', 'v', 'r', 'w', 's', 'value'])

            self._model_data.solution_benchmarks = {
                'Lower Bound': self._engine.results['Problem'][0]['Lower bound'],
                'Upper Bound': self._engine.results['Problem'][0]['Upper bound'],
                'Number of objectives': self._engine.results['Problem'][0]['Number of objectives'],
                'Number of constraints': self._engine.results['Problem'][0]['Number of constraints'],
                'Number of variables': self._engine.results['Problem'][0]['Number of variables'],
                'Time': self._engine.results['Solver'][0]['Time'],
                'Gap': self._engine.results['Solver'][0]['Gap'] if self._engine.solver == 'scip' else None
            }
            self._model_data.objective_function = self._engine.model.objective_function()
            self._model_data.var_x = varX
            self._model_data.var_y = varY
            self._model_data.var_z = varZ
            self._model_data.status_message = self._engine.results['Solver'][0]['Message']
            self._model_data.termination_condition = self._engine.results['Solver'][0]['Termination condition']

            logger.info('done!\n')

        except OpthimusException:
            raise
        except Exception as err:
            raise OpthimusException('(!) Unexpected error building solution') from err
