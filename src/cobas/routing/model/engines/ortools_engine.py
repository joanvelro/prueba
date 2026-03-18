import time
import traceback
from collections import OrderedDict

from ortools.sat.python import cp_model
from heapq import heappush, heappop
import logging

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle

import os
import imageio
import shutil

from pandas import DataFrame

from cobas.routing.context.exception import OpthimusException, OpthimusDataException
from cobas.routing.context.model_data import ModelData
from cobas.routing.factory.response_factory import ResponseFactory
from cobas.routing.model.engine_solution_callback import EngineSolutionCallback

logger = logging.getLogger(__name__)


class EngineORTools:
    """

    """

    def __init__(self, data: ModelData) -> None:
        self.data: ModelData = data
        self.response = ResponseFactory

        self.model = None
        self.solver = None
        self.status = None

        self.T_MAX = None

    def get_response(self) -> ResponseFactory:
        """
        Get response model instance
        """
        return self.response

    def execute(
        self,
        # solver: str = cp_model.CpModel(),
        # opt_parameters: Optional[dict[str, Any]] = None,
        # verbosity: bool = False,
        # generate_lp_file: bool = False,
        # lp_file_path: Path | None = None,
        plot_results: bool = False
    ) -> None:
        """
        Builds and solves the optimization model, then processes the solution to create the response object.
        """
        logger.info("Starting optimization engine execution...")
        try:
            self._config_model_params()
            self._build_model()
            self._solve_model()
            # if generate_lp_file:
            #     self.generate_lp_file(file_path=lp_file_path)
            # self._solve(solver=cp_model.CpSolver())
            if self.status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                self._build_solution()
                if plot_results:
                    self.build_plot()
                    # self.plot_node_heatmap(show=False)

            logger.info("\nExecution completed!")

        except (OpthimusException, OpthimusDataException):
            raise

        except Exception as err:
            logger.exception("There was an unexpected error running the optimization engine")
            raise OpthimusException("There was an unexpected error running the optimization engine") from err

    #############################################################################################################

    def _config_model_params(self):
        logger.info('Config model params...')
        self.engine_solution_callback = EngineSolutionCallback(name='EngineSolutionCallback')

    def _build_model(self):
        """
            Builds the optimization model using OR-Tools CP-SAT solver.
                - Define parameters and sets based on input data
                - Create decision variables for route selection, node start times, and intervals
                - Add constraints for route selection, temporal chaining, node capacity, and edge capacity
                - Set the objective function to minimize makespan
            """
        logger.info("Building optimization model...")
        start = time.time()
        self.model = cp_model.CpModel()
        try:
            self._build_parameters()
            self._build_sets()
            self._build_variables()
            self._build_constraints()
            self._build_objective()
        except Exception as err:
            logger.exception(f'Error building model: {err}\n{traceback.format_exc()}')
            self.model = None
            raise OpthimusException('Error building model') from err

        end = time.time()
        logger.info(f'done! It took {round(end - start, 3)} seconds')
        logger.info('\n')

    def _build_parameters(self) -> None:
        logger.info('\tBuilding parameters...')
        # horizonte temporal
        self.p_horizon = 99999
        # capacidad por defecto de las aristas (hacer configurable según input)
        self.edge_capacity = getattr(self.data, "edge_capacity", 5)

        scaled_limit = min(600, max(5, int(len(self.data.racks)) * 0.5))
        # límite de tiempo por defecto (segundos) para problemas grandes aumenta aquí si es necesario
        self.solver_time_limit = getattr(self.data, "solver_time_limit", scaled_limit)  # ej. 300 son 5 minutos
        # num de hilos para el solver
        self.num_search_workers = getattr(self.data, "num_search_workers", True)  # parallelization
        self.num_workers = getattr(self.data, "num_workers", 0)  # 0 -> auto, 1 -> determinismo
        # Para reproducibilidad y menos variabilidad en tiempos
        self.random_seed = getattr(self.data, "random_seed", 42)
        # Si solo se necesita cualquier solución factible rápido
        # self.fast_feasible = getattr(self.data, "solver_fast_feasible", True)
        self.relative_gap_limit = getattr(self.data, "relative_gap_limit", 0.01)
        # self.stop_after_first_solution = getattr(self.data, "stop_after_first_solution", True)
        self.log_search_progress = getattr(self.data, "log_search_progress", True)
        # activar logging de búsqueda para diagnóstico
        # Logging para diagnóstico (actívalo cuando investigues)
        # self.solver_log_search = getattr(self.data, "solver_log_search", False)
        # if getattr(self, "solver_log_search", False):
        #    self.log_search_progress = True
        #    self.cp_model_presolve = True

    def _build_sets(self):
        logger.info('\tBuilding sets...')

        self.set_racks = list(range(len(self.data.racks)))
        self.rack_data = {i: self.data.racks[i] for i in self.set_racks}

        # conjunto de nodos
        self.set_nodes = (self.data.nodes_origin + self.data.nodes_turntable + self.data.nodes_analyzer +
                          self.data.nodes_buffer)

        # acceso rápido por nombre
        self.node_dict = {n.node_name: n for n in self.data.nodes}

        # rutas por rack
        self.set_rack_routes = {}
        self.route_data = {}
        self.set_route_nodes = {}

        for i in self.set_racks:
            rack = self.rack_data[i]
            checkpoints = rack.rack_checkpoints.split(",")

            # Generamos rutas candidatas combinando tramos
            routes = self._generate_routes_for_checkpoints(self.data.layout, checkpoints)

            self.set_rack_routes[i] = list(range(len(routes)))

            for r, (path, cost) in enumerate(routes):
                self.route_data[(i, r)] = {
                    "path": path,
                    "cost": cost
                }
                self.set_route_nodes[(i, r)] = path

    def _node_duration(self, node_name):
        node = self.node_dict[node_name]
        return int(1 + node.node_processing_time)

    def _build_variables(self):
        logger.info('\tBuilding variables...')

        # selección de ruta
        self.v_if_rack_uses_route = {
            (i, r): self._bool_variable(f"use_rack_{i}_route_{r}")
            for i in self.set_racks
            for r in self.set_rack_routes[i]
        }

        # start time en cada nodo
        # Cada aparición de un nodo tiene su propia variable
        self.v_start_node = {}
        for i in self.set_racks:
            for r in self.set_rack_routes[i]:
                path = self.set_route_nodes[(i, r)]
                for k, node_name in enumerate(path):
                    self.v_start_node[(i, r, k)] = self._integer_variable(
                        0, self.p_horizon,
                        f"start_rack_{i}_route_{r}_pos_{k}_{node_name}"
                    )

        # start time en cada arista
        self.v_start_edge = {}
        # espera en la arista
        self.v_edge_wait = {}

        # intervalos de nodo
        self.v_interval_node = {}
        for i in self.set_racks:
            for r in self.set_rack_routes[i]:
                path = self.set_route_nodes[(i, r)]
                for k, node_name in enumerate(path):
                    duration = self._node_duration(node_name)
                    # start = v_start_node + espera en la arista anterior
                    # si k==0 no hay arista anterior
                    if k == 0 or (i, r, k-1) not in self.v_edge_wait:
                        start_expr = self.v_start_node[(i, r, k)]
                    else:
                        # start = cuando termina la arista + espera en la arista
                        start_expr = (self.v_start_edge[(i, r, k - 1)] + self.data.edge_times[(path[k - 1], path[k])]
                                      + self.v_edge_wait[(i, r, k - 1)])

                    self.v_interval_node[(i, r, k)] = self.model.NewOptionalIntervalVar(
                        start_expr,
                        duration,
                        start_expr + duration,
                        self.v_if_rack_uses_route[(i, r)],
                        f"I_node_item_{i}_route_{r}_pos_{k}_{node_name}"
                    )

        # intervalos de arista
        self.v_interval_edge = {}
        self.set_edge_intervals = {}
        for i in self.set_racks:
            for r in self.set_rack_routes[i]:
                path = self.set_route_nodes[(i, r)]
                for k in range(len(path) - 1):
                    u, v = path[k], path[k + 1]

                    # por seguridad: la ruta debería cumplirlo, pero por si acaso
                    if v not in self.data.layout.get(u, {}):
                        # continue
                        raise ValueError(f"Invalid route: no connection from {u} to {v} in layout")

                    edge_time = int(self.data.layout[u][v])
                    edge = (u, v)  # arista dirigida

                    self.v_start_edge[(i, r, k)] = self._integer_variable(
                        0, self.p_horizon,
                        f"start_edge_rack_{i}_route_{r}_pos_{k}"
                    )
                    self.v_edge_wait[(i, r, k)] = self._integer_variable(
                        0, self.p_horizon,
                        f"wait_edge_rack_{i}_route_{r}_pos_{k}")

                    interval = self.model.NewOptionalIntervalVar(
                        self.v_start_edge[(i, r, k)],
                        edge_time,
                        self.v_start_edge[(i, r, k)] + edge_time,
                        self.v_if_rack_uses_route[(i, r)],
                        f"I_edge_rack_{i}_route_{r}_{u}_{v}_pos_{k}"
                    )

                    self.v_interval_edge[(i, r, k)] = interval
                    self.set_edge_intervals.setdefault(edge, []).append(interval)

        # makespan
        self.v_makespan = self._integer_variable(0, self.p_horizon, "makespan")

    def _validate_path(self, path):
        """
        Comprueba que la ruta es válida respecto al layout:
        - todas las aristas existen
        - todas tienen tiempo > 0
        """
        for u, v in zip(path[:-1], path[1:]):
            if u not in self.data.layout:
                return False
            if v not in self.data.layout[u]:
                return False
            if self.data.layout[u][v] <= 0:
                return False
        return True

    def generate_routes(self, layout, origin, destination, max_len=20, max_cost=100, max_routes=5):

        grafo = layout
        routes = []
        heap = []
        heappush(heap, (0, [origin]))

        while heap and len(routes) < max_routes:
            cost, path = heappop(heap)

            if cost > max_cost:
                continue
            if path[-1] == destination:
                routes.append((path, cost))
                continue
            if len(path) >= max_len:
                continue

            for nxt, c in grafo.get(path[-1], {}).items():
                if nxt not in path:
                    heappush(heap, (cost + c, path + [nxt]))

        return routes

    def _generate_routes_for_checkpoints(self, layout, checkpoints, max_routes=5):
        """
        Generate candidate routes for a rack given its checkpoints.
        """
        all_segment_routes = []

        # Generar rutas por cada tramo Ci → Ci+1
        for a, b in zip(checkpoints[:-1], checkpoints[1:]):
            segment_routes = self.generate_routes(layout, a, b)
            all_segment_routes.append(segment_routes)

        # Combinar tramos (producto cartesiano limitado)
        full_routes = []

        def combine(idx, current_path, current_cost):
            if idx == len(all_segment_routes):
                full_routes.append((current_path, current_cost))
                return
            for path, cost in all_segment_routes[idx]:
                if not current_path:
                    combine(idx + 1, path, cost)
                else:
                    # evitar repetir el nodo unión
                    combine(idx + 1,
                            current_path + path[1:],
                            current_cost + cost)

        combine(0, [], 0)

        # Limitar número de rutas
        full_routes.sort(key=lambda x: x[1])

        valid_routes = []
        for path, cost in full_routes:
            # if not self._validate_path(path):
            #     raise ValueError(f"Invalid route: {path}")
            if len(path) < 2:
                continue  # ignorar rutas de un solo nodo
            if self._validate_path(path):
                valid_routes.append((path, cost))

        return valid_routes[:max_routes]
        # return full_routes[:max_routes]

    # =====================================================
    def _build_constraints(self):
        logger.info('\tBuilding constraints...')
        self.__c_only_one_route_for_rack()
        self.__c_temporal_chaining_nodes()
        self.__c_node_capacity()
        self.__c_edge_capacity()

    # selección única de ruta por ítem
    def __c_only_one_route_for_rack(self):
        for i in self.set_racks:
            self.model.Add(
                sum(
                    self.v_if_rack_uses_route[(i, r)]
                    for r in self.set_rack_routes[i]
                ) == 1
            )

    # encademanmiento temporal de nodos
    def __c_temporal_chaining_nodes(self):
        for i in self.set_racks:
            for r in self.set_rack_routes[i]:
                path = self.set_route_nodes[(i, r)]
                for k in range(len(path) - 1):
                    # nodo empieza después de la arista
                    self.model.Add(
                        self.v_start_node[(i, r, k + 1)] >=
                        self.v_start_edge[(i, r, k)] + int(self.data.edge_times[(path[k], path[k + 1])])
                    ).OnlyEnforceIf(self.v_if_rack_uses_route[(i, r)])
                    # la arista solo puede empezar cuando termina el nodo
                    self.model.Add(
                        self.v_start_edge[(i, r, k)] >=
                        self.v_start_node[(i, r, k)] + self._node_duration(path[k]) + self.v_edge_wait[(i, r, k)]
                    ).OnlyEnforceIf(self.v_if_rack_uses_route[(i, r)])

                    # espera >= 0
                    self.model.Add(self.v_edge_wait[(i, r, k)] >= 0)

    # capacidad de nodos
    def __c_node_capacity(self):
        for node_name in self.set_nodes:
            node = self.node_dict[node_name]
            if node.node_capacity == 1:
                self.model.AddNoOverlap([
                    self.v_interval_node[(i, r, k)]
                    for i in self.set_racks
                    for r in self.set_rack_routes[i]
                    for k, n in enumerate(self.set_route_nodes[(i, r)])
                    if n == node_name
                ])

    # capacidad de aristas
    def __c_edge_capacity(self):
        for edge, intervals in self.set_edge_intervals.items():
            self.model.AddCumulative(
                intervals,
                [1] * len(intervals),  # cada rack consume 1 unidad de la capacidad
                self.edge_capacity  # capacidad max de la arista dirigida
            )

    # =====================================================
    def _build_objective(self):
        """
        Minimize makespan: time by which all racks have completed their routes.
        Calculated as the maximum end time across all selected routes.
        """
        logger.info('\tBuilding objective...')

        for i in self.set_racks:
            for r in self.set_rack_routes[i]:
                path = self.set_route_nodes[(i, r)]
                last_k = len(path) - 1
                last_node = path[last_k]

                end_time = self.v_start_node[(i, r, last_k)] + self._node_duration(last_node)

                # Solo si esta ruta se selecciona
                self.model.Add(self.v_makespan >= end_time).OnlyEnforceIf(
                    self.v_if_rack_uses_route[(i, r)]
                )

        self.model.Minimize(self.v_makespan)

    def _solve_model(self):
        """
        Ejecuta el solver con parámetros ampliados/diagnóstico.
        """
        logger.info('Solving model...')
        self.solver = cp_model.CpSolver()
        # parámetros configurables
        self.solver.parameters.max_time_in_seconds = self.solver_time_limit  # solver time
        self.solver.parameters.num_search_workers = self.num_search_workers  # parallelization
        self.solver.parameters.num_workers = self.num_workers  # mode
        self.solver.parameters.relative_gap_limit = self.relative_gap_limit  # gap
        self.solver.parameters.log_search_progress = self.log_search_progress  # log
        # aumentar log si se quiere diagnosticar
        # if getattr(self, "solver_log_search", False):
        #     self.solver.parameters.log_search_progress = True
        #     self.solver.parameters.cp_model_presolve = True
        # opcionales: mejorar heurísticas
        self.solver.parameters.random_seed = 42
        # self.solver.parameters.maximize = False
        self.status = self.solver.Solve(self.model, callback=self.engine_solution_callback)

        # registrar estado textual para diagnóstico
        try:
            status_name = self.solver.StatusName(self.status)
        except Exception:
            status_name = str(self.status)
        logger.info(f"Solver status: {status_name}")

        if self.status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            # si es INFEASIBLE, conviene inspeccionar restricciones y capacidades
            raise RuntimeError(f"No solution found. Solver status: {status_name}")

    # =====================================================
    def _integer_variable(self, min_value: int, max_value: int, name: str) -> cp_model.IntVar:
        return self.model.NewIntVar(min_value, max_value, name)

    def _bool_variable(self, name: str) -> cp_model.BoolVarT:
        return self.model.NewBoolVar(name)

    def _interval_variable(self, start: cp_model.IntVar,
                           size: int,
                           end: cp_model.IntVar,
                           presence: cp_model.BoolVarT,
                           name: str) -> cp_model.IntervalVar:
        return self.model.NewOptionalIntervalVar(start, size, end, presence, name)

    # =====================================================
    # SOLUCIÓN
    # =====================================================

    def _build_solution(self):
        """
        Extrae la solución del solver en formato usable.
        Guarda información por ítem:
          - Ruta seleccionada
          - Timeline de nodos con start/end
          - Duración en cada nodo
          - Coste total de la ruta
          - Aristas usadas y su intervalo
        """
        logger.info('Building solution...')
        solver = self.solver
        racks_sol = []
        timeline = []
        edges_info = []
        for i in self.set_racks:

            selected_route = None
            # Buscamos la ruta elegida para el ítem
            for r in self.set_rack_routes[i]:
                if solver.Value(self.v_if_rack_uses_route[(i, r)]) == 1:
                    selected_route = r
                    break

            if selected_route is None:
                # Ninguna ruta seleccionada (posible si modelo no resolvió)
                continue

            path = self.set_route_nodes[(i, selected_route)]
            for k, n in enumerate(path):
                node_start = solver.Value(self.v_start_node[(i, selected_route, k)])
                if k == 0:
                    wait = 0
                else:
                    wait = solver.Value(self.v_edge_wait[(i, selected_route, k - 1)])
                start = node_start + wait
                end = start + self._node_duration(n)
                timeline.append({
                    "rack_name": self.rack_data[i].rack_name,
                    "node": n,
                    "start": start,
                    "end": end,
                    "duration": end - start
                })

                # --- aristas y espera ---
                for k in range(len(path) - 1):
                    u, v = path[k], path[k + 1]
                    start_edge = solver.Value(self.v_start_edge[(i, selected_route, k)])
                    edge_time = int(self.data.edge_times[(u, v)])
                    wait_time = solver.Value(self.v_edge_wait[(i, selected_route, k)])
                    edges_info.append({
                        "from": u,
                        "to": v,
                        "start_edge": start_edge,
                        "end_edge": start_edge + edge_time,
                        "edge_time": edge_time,
                        "wait_before": wait_time
                    })

            # Guardar información completa de la solución
            racks_sol.append({
                "rack_name": self.rack_data[i].rack_name,
                "path": path,
                "route_cost": self.route_data[(i, selected_route)]["cost"],
                # "edges_used": edges_used
            })

        self.data.sol_rack_route_selected = racks_sol
        self.data.sol_rack_timeline = timeline

        # Makespan
        self.T_MAX = solver.Value(self.v_makespan)
        self.data.sol_objective_value = self.T_MAX

        self.response = ResponseFactory.create(self.data)
        logger.info(f"MAKESPAN: {self.T_MAX}")

        self._build_solution_events()
        self._build_solution_for_callback()

    def _build_solution_for_callback(self):

        normed_quality = [1 - (abs(self.engine_solution_callback.store_objective[i] -
                                   self.engine_solution_callback.store_lb[i]) /
                               max(self.engine_solution_callback.store_objective))
                          for i in range(len(self.engine_solution_callback.store_objective))]
        solution_quality_data = DataFrame(list(zip(self.engine_solution_callback.store_time,
                                                   normed_quality)),
                                          columns=['Time', 'NormedQuality'])
        print(solution_quality_data)

    def _build_solution_events(self):
        """
        Construye eventos de nodo, arista y espera
        a partir de las variables del solver.
        """

        self.data.sol_rack_events = []
        for i, rack in enumerate(self.data.racks):
            rack_name = rack.rack_name
            selected_route = self._get_selected_route(i)
            if selected_route is None:
                continue

            self._add_node_events(i, rack_name, selected_route)
            self._add_edge_events(i, rack_name, selected_route)
            self._add_wait_events(rack_name)

        self.data.sol_rack_events.sort(
            key=lambda e: (e["start"], e["rack_name"])
        )

    def _get_selected_route(self, i):
        for r in self.set_rack_routes[i]:
            if self.solver.Value(self.v_if_rack_uses_route[(i, r)]) == 1:
                return r
        return None

    def _add_node_events(self, i, rack_name, route):
        route_ = self.set_route_nodes[(i, route)]
        for k, node in enumerate(route_):
            start = self.solver.Value(self.v_start_node[(i, route, k)])
            end = start + self._node_duration(node)

            self.data.sol_rack_events.append({
                "rack_name": rack_name,
                "type": "node",
                "node": node,
                "from": None,
                "to": None,
                "start": start,
                "end": end,
            })

    def _add_edge_events(self, i, rack_name, route):
        route_ = self.set_route_nodes[(i, route)]
        for k in range(len(route_) - 1):
            u, v = route_[k], route_[k + 1]
            start = self.solver.Value(self.v_start_edge[(i, route, k)])
            end = start + int(self.data.edge_times[(u, v)])

            self.data.sol_rack_events.append({
                "rack_name": rack_name,
                "type": "edge",
                "node": None,
                "from": u,
                "to": v,
                "start": start,
                "end": end,
            })

    def _add_wait_events(self, rack_name):

        events = [
            e for e in self.data.sol_rack_events
            if e["rack_name"] == rack_name
        ]
        events.sort(key=lambda e: e["start"])

        waits = []
        for prev, curr in zip(events, events[1:]):
            if prev["end"] < curr["start"]:
                waits.append({
                    "rack_name": rack_name,
                    "type": "wait",
                    "node": None,
                    "from": prev.get("node") or prev.get("to"),
                    "to": curr.get("node") or curr.get("from"),
                    "start": prev["end"],
                    "end": curr["start"],
                })

        self.data.sol_rack_events.extend(waits)

# VISUALIZACIÓN

    def build_plot(self, frame_dir="data/frames", gif_duration=0.4, show_plots=True):

        # -------------------------
        # Preparar carpetas
        # -------------------------
        if os.path.exists(frame_dir):
            shutil.rmtree(frame_dir)
        os.makedirs(frame_dir)
        os.makedirs(f"{frame_dir}/layout")
        os.makedirs(f"{frame_dir}/gantt")

        events = getattr(self.data, "sol_rack_events", [])
        T_MAX = int(getattr(self.data, "sol_objective_value", 0))

        # -------------------------
        # Orden racks por aparición
        # -------------------------
        timeline = OrderedDict()
        for ev in events:
            name = ev["rack_name"]
            timeline.setdefault(name, []).append(ev)

        for evs in timeline.values():
            evs.sort(key=lambda e: e["start"])

        rack_names = list(timeline.keys())

        # -------------------------
        # Colores por rack
        # -------------------------
        colors = plt.cm.tab10.colors
        rack_colors = {
            r: colors[i % len(colors)]
            for i, r in enumerate(rack_names)
        }

        # -------------------------
        # Grafo
        # -------------------------
        G = nx.DiGraph(self.data.layout)
        # G = nx.DiGraph()
        # for u, targets in GRAFO.items():
        #     for v in targets:
        #         G.add_edge(u, v)

        # -------------------------
        # Posiciones automáticas
        # -------------------------
        # pos = nx.spring_layout(G, seed=42)
        # Posiciones nodos
        pos = {}
        for i, n in enumerate(self.data.nodes_origin + self.data.nodes_analyzer + self.data.nodes_buffer):
            pos[n] = (i, 0)
        for i, n in enumerate(["I1", "I2", "I3", "I4", "I5", "I6", "I7"]):
            pos[n] = (i, 1)
        for i, n in enumerate(["S1", "S2", "S3", "S4", "S5", "S6", "S7"]):
            pos[n] = (i, 2)

        # =====================================================
        # LOOP TEMPORAL
        # =====================================================
        for t in range(T_MAX + 1):

            # -------------------------
            # GRAFO
            # -------------------------
            fig_g, ax_g = plt.subplots(figsize=(7, 4))
            nx.draw_networkx_nodes(G, pos, node_color="lightblue", node_size=900, ax=ax_g)
            # for u, v in G.edges():
            #     if G.has_edge(v, u):
            #         # dibuja ambas aristas con curva
            #         nx.draw_networkx_edges(
            #             G, pos,
            #             edgelist=[(u, v)],
            #             ax=ax_g,
            #             alpha=0.3,
            #             connectionstyle="arc3,rad=0.15"
            #         )
            #         nx.draw_networkx_edges(
            #             G, pos,
            #             edgelist=[(v, u)],
            #             ax=ax_g,
            #             alpha=0.3,
            #             connectionstyle="arc3,rad=-0.15"
            #         )
            #     else:
            #         nx.draw_networkx_edges(
            #             G, pos,
            #             edgelist=[(u, v)],
            #             ax=ax_g,
            #             alpha=0.3
            #         )

            nx.draw_networkx_edges(G, pos, alpha=0.3, ax=ax_g)
            nx.draw_networkx_labels(G, pos, font_size=9, ax=ax_g)

            for rack, evs in timeline.items():
                for ev in evs:
                    if ev["start"] <= t < ev["end"]:
                        color = rack_colors[rack]

                        if ev["type"] == "node":
                            x, y = pos[ev["node"]]
                            ax_g.scatter(x, y, s=500, color=color, zorder=5)
                            ax_g.text(x, y + 0.15, rack, ha="center", fontsize=10)

                        else:
                            u, v = ev["from"], ev["to"]
                            x = (pos[u][0] + pos[v][0]) / 2
                            y = (pos[u][1] + pos[v][1]) / 2

                            alpha = 0.7 if ev["type"] == "edge" else 0.4
                            marker = "o" if ev["type"] == "edge" else "s"

                            ax_g.scatter(x, y, s=400, color=color,
                                         alpha=alpha, marker=marker, zorder=5)
                            ax_g.text(x, y + 0.12, rack, ha="center", fontsize=9)

                        break

            ax_g.set_title(f"Grafo – t={t}")
            ax_g.axis("off")
            fig_g.savefig(f"{frame_dir}/layout/grafo_{t:03d}.png")
            plt.close(fig_g)

            # -------------------------
            # GANTT
            # -------------------------
            fig_ga, ax_ga = plt.subplots(figsize=(9, 4))

            for i, (rack, evs) in enumerate(timeline.items()):
                for ev in evs:
                    start, end = ev["start"], ev["end"]
                    width = end - start

                    if ev["type"] == "node":
                        alpha = 0.9
                        label = ev["node"]
                    elif ev["type"] == "edge":
                        alpha = 0.7
                        label = f"{ev['from']}→{ev['to']}"
                    else:
                        alpha = 0.3
                        label = f"wait {ev['from']}→{ev['to']}"

                    active = start <= t < end

                    ax_ga.add_patch(Rectangle(
                        (start, i - 0.4), width, 0.8,
                        color=rack_colors[rack],
                        alpha=alpha if not active else 1.0
                    ))

                    if active:
                        ax_ga.text(
                            start + width / 2, i,
                            label,
                            ha="center", va="center",
                            color="white", fontsize=9, weight="bold"
                        )

            ax_ga.set_yticks(range(len(rack_names)))
            ax_ga.set_yticklabels(rack_names)
            ax_ga.set_xlim(0, T_MAX + 1)
            ax_ga.set_ylim(-1, len(rack_names))
            ax_ga.set_xlabel("Time")
            ax_ga.set_title(f"Gantt – t={t}")

            fig_ga.savefig(f"{frame_dir}/gantt/gantt_{t:03d}.png")
            plt.close(fig_ga)

        # -------------------------
        # GIFs
        # -------------------------
        for kind in ["layout", "gantt"]:
            files = sorted(f for f in os.listdir(f"{frame_dir}/{kind}") if f.endswith(".png"))
            imgs = [imageio.v2.imread(f"{frame_dir}/{kind}/{f}") for f in files]
            imageio.mimsave(f"{frame_dir}/{kind}.gif", imgs, duration=gif_duration)

        if show_plots:
            self.show_gifs_together(
                f"{frame_dir}/layout.gif",
                f"{frame_dir}/gantt.gif",
                gif_duration
            )

        print("✅ Visualización generada correctamente")

    def show_gifs_together(self, grafo_gif, gantt_gif, gif_duration):

        imgs_grafo = imageio.mimread(grafo_gif)
        imgs_gantt = imageio.mimread(gantt_gif)

        n_frames = min(len(imgs_grafo), len(imgs_gantt))

        fig, (ax_g, ax_ga) = plt.subplots(
            1, 2, figsize=(14, 6),
            gridspec_kw={"width_ratios": [1, 1.3]}
        )

        for ax in (ax_g, ax_ga):
            ax.axis("off")

        im_g = ax_g.imshow(imgs_grafo[0])
        ax_g.set_title("Grafo")

        im_ga = ax_ga.imshow(imgs_gantt[0])
        ax_ga.set_title("Gantt")

        def update(i):
            im_g.set_data(imgs_grafo[i])
            im_ga.set_data(imgs_gantt[i])
            fig.suptitle(f"Time t = {i}", fontsize=14)
            return im_g, im_ga

        ani = FuncAnimation(
            fig,
            update,
            frames=n_frames,
            interval=gif_duration * 1000,
            repeat=False
        )

        plt.tight_layout()
        plt.show()

        return ani

    def compute_node_visits(self):
        """
        Cuenta cuántas veces los ítems visitan cada nodo.
        Retorna un diccionario {nodo: visitas}
        """
        visits = {node: 0 for node in self.data.layout.keys()}

        for rack in self.racks_sol:
            for seg in rack["timeline"]:
                visits[seg["node"]] += 1

        return visits

    def plot_node_heatmap(self, frame_dir="data/frames", show=True):
        """
        Dibuja el layout con un mapa de calor según número de visitas por nodo.
        """
        visits = self.compute_node_visits()
        GRAFO = self.data.layout

        # -------------------------
        # Posiciones (las mismas)
        # -------------------------
        pos = {}
        for i, n in enumerate(self.data.origin_nodes + self.data.buffer_nodes + self.data.analysis_nodes):
            pos[n] = (i, 0)
        for i, n in enumerate(self.data.conveyor2):
            pos[n] = (i, 1)
        for i, n in enumerate(self.data.conveyor2):
            pos[n] = (i, 2)

        # -------------------------
        # Intensidades de color
        # -------------------------
        max_visits = max(visits.values()) if visits else 1
        node_colors = [visits[n] / max_visits for n in GRAFO.keys()]

        G = nx.Graph(GRAFO)

        fig, ax = plt.subplots(figsize=(8, 5))

        nx.draw_networkx_edges(G, pos, ax=ax, alpha=0.3)
        nodes = nx.draw_networkx_nodes(
            G, pos,
            node_color=node_colors,
            cmap=plt.cm.hot_r,  # 🔥 mapa de calor
            node_size=900,
            ax=ax
        )
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=9)

        cbar = plt.colorbar(nodes, ax=ax)
        cbar.set_label("Number of Visits", rotation=270, labelpad=15)

        ax.set_title("Heatmap node visits")
        ax.axis("off")

        plt.savefig(f"{frame_dir}/node_heatmap.png", bbox_inches="tight")

        if show:
            plt.show()
        else:
            plt.close(fig)
