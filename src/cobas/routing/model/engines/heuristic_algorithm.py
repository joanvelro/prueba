import networkx as nx
from collections import defaultdict
import logging

from cobas.routing.analyzer.solution_analyzer import SolutionAnalyzer
from cobas.routing.context.model_data import ModelData


logger = logging.getLogger(__name__)

# PARÁMETROS
HORIZON = 50000


class HeuristicSimulator:

    def __init__(self, data: ModelData, debug=False):
        self.data = data
        self.time = 0
        self.debug = debug
        self.edge_capacity = 5
        self.node_dict = {n.node_name: n for n in self.data.nodes}

        self.completed = 0
        # cintas activas: (u,v) -> [(rack_id, finish_time)]
        self.belts = defaultdict(list)

        self.racks = self._build_racks()
        self.G = self.build_graph()

        self.edge_schedule = defaultdict(list)  # (u,v) -> [(start, end, rack_id)]
        self.node_schedule = defaultdict(list)  # node -> [(start, end, rack_id)]

    def build_graph(self):
        logger.info("Building graph...")
        G = nx.DiGraph()
        for u, nbrs in self.data.layout.items():
            for v, w in nbrs.items():
                if w > 0:
                    G.add_edge(u, v, weight=w)
        return G

    def _node_duration(self, node_name):
        node = self.node_dict[node_name]
        return int(1 + node.node_processing_time)

    def _build_racks(self):
        logger.info("Building racks...")
        racks = []
        for i, r in enumerate(self.data.racks):
            checkpoints = r.rack_checkpoints.split(",")
            racks.append({
                "id": i,
                "name": r.rack_name,
                "checkpoints": checkpoints,
                "checkpoint_idx": 0,
                "location": checkpoints[0],
                "path_index": 0,
                "state": "to_dest",
                "available_time": 0,
                "timeline": [],
                "path": [checkpoints[0]]
            })
        return racks

    def shortest_path(self, G, start, end):
        try:
            return nx.shortest_path(G, start, end)
        except nx.NetworkXNoPath:
            return None

    def build_rack_paths(self):
        """
        """
        logger.info("Building rack paths based on checkpoints...")
        sol_rack_route_selected = []

        # Agrupar todos los tramos únicos
        tramos_unicos = set()
        for rack in self.racks:
            checkpoints = rack["checkpoints"]
            for i in range(len(checkpoints) - 1):
                tramos_unicos.add((checkpoints[i], checkpoints[i + 1]))

        # Calcular shortest_path para cada tramo único
        tramo_a_path = {}
        for start, end in tramos_unicos:
            path_segment = self.shortest_path(self.G, start, end)
            if path_segment is None:
                raise ValueError(f"No path from {start} to {end}")
            tramo_a_path[(start, end)] = path_segment

        # Construir el path completo de cada rack usando los tramos calculados
        for rack in self.racks:
            full_path = [rack["checkpoints"][0]]
            checkpoints = rack["checkpoints"]
            for i in range(len(checkpoints) - 1):
                start, end = checkpoints[i], checkpoints[i + 1]
                segment = tramo_a_path[(start, end)]
                # Evitar duplicar el nodo de inicio del segmento
                if full_path[-1] == segment[0]:
                    segment = segment[1:]
                full_path.extend(segment)
            rack["path"] = full_path
            sol_rack_route_selected.append({
                "rack_name": rack["name"],
                "path": full_path})

        solution_analyzer = SolutionAnalyzer()
        solution_analyzer.check_workflows(self.data, sol_rack_route_selected)
        logger.info("Rack paths built:")
        # path_unicos = []
        # for item in sol_rack_route_selected:
        #     t = item["path"]
        #     if t not in path_unicos:
        #         path_unicos.append(t)
        for rack in sol_rack_route_selected:
            logger.info(f"{rack['rack_name']}: {rack['path']}")

    def try_move(self, rack, u, v):
        """
        Intenta mover rack de u a v por una arista, respetando capacidad.
        Retorna True si pudo moverse, False si debe esperar.
        Actualiza timeline con start, end y duración.
        """
        # limpiar aristas ocupadas
        self.edge_schedule[(u, v)] = [
            (s, e, r) for (s, e, r) in self.edge_schedule[(u, v)] if e > self.time
        ]

        # Capacidad de arista
        if len(self.edge_schedule[(u, v)]) >= self.edge_capacity:
            return False  # debe esperar

        travel_time = int(self.data.layout[u][v])  # tiempo que tarda en recorrer la arista (u,v)
        start = self.time
        finish = start + travel_time

        # registrar la ocupación de la arista
        self.edge_schedule[(u, v)].append((start, finish, rack["id"]))

        # actualizar rack
        rack["available_time"] = finish

        # timeline con tiempos reales
        rack["timeline"].append({
            "type": "edge",
            "from": u,
            "to": v,
            "start": start,
            "end": finish,
            "duration": travel_time
        })

        return True

    def step(self):
        """
        - Avanza racks según la ruta ya generada (rack['path'])
        - Se respeta capacidad de aristas
        - Se respeta capacidad de nodos
        - Se registran los tiempos reales de aristas y nodos en rack['timeline']
        """

        for rack in list(self.racks):

            # Rack ya completado
            if rack["state"] == "done":
                continue

            # Rack aún ocupado por movimiento previo o procesamiento
            if rack["available_time"] > self.time:
                continue

            # Procesar primer nodo
            if len(rack["timeline"]) == 0:
                first_node = rack["location"]
                proc_time = self._node_duration(first_node)
                # Limpiar nodos ocupados
                self.node_schedule[first_node] = [
                    (s, e, r) for (s, e, r) in self.node_schedule[first_node] if e > self.time
                ]
                # Revisar capacidad
                if len(self.node_schedule[first_node]) >= self.node_dict[first_node].node_capacity:
                    rack["timeline"].append({
                        "type": "node",
                        "node": first_node,
                        "start": self.time,
                        "end": self.time + 1,
                        "duration": 1,
                        "waiting": True  # para diferenciar visualmente
                    })
                    rack["available_time"] = self.time + 1
                    continue  # nodo lleno, rack espera

                # Registrar ocupación en el nodo
                start = self.time
                end = start + proc_time
                self.node_schedule[first_node].append((start, end, rack["id"]))
                rack["timeline"].append({
                    "type": "node",
                    "node": first_node,
                    "start": start,
                    "end": end,
                    "duration": proc_time
                })
                rack["available_time"] = end
                continue

            # Siguiente nodo en la ruta
            idx = rack["path_index"]
            if rack["path_index"] == len(rack["path"]) - 1:
                # Rack llegó al destino final
                rack["state"] = "done"
                self.completed += 1
                continue

            u = rack["location"]
            v = rack["path"][idx + 1]

            # Limpiar nodos ocupados
            self.node_schedule[v] = [
                (s, e, r) for (s, e, r) in self.node_schedule[v] if e > self.time
            ]
            # Verificar capacidad del nodo
            if len(self.node_schedule[v]) >= self.node_dict[v].node_capacity:
                # Nodo lleno, rack espera 1 más
                rack["available_time"] = self.time + 1
                continue

            # Intentar mover por arista (respetando capacidad)
            moved = self.try_move(rack, u, v)
            if not moved:
                continue  # espera
            rack["path_index"] += 1

            # Procesamiento en nodo
            proc_time = self._node_duration(v)
            start_node = rack["available_time"]  # fin de arista
            end_node = start_node + proc_time
            self.node_schedule[v].append((start_node, end_node, rack["id"]))

            rack["timeline"].append({
                "type": "node",
                "node": v,
                "start": start_node,
                "end": end_node,
                "duration": proc_time
            })

            # Actualizar disponibilidad para siguiente movimiento
            rack["available_time"] = end_node

            # Actualizar ubicación actual
            rack["location"] = v

    def run(self):

        self.build_rack_paths()
        while self.time < HORIZON:
            self.step()
            self.time += 1

        return self.completed

    def build_solution(self):
        """
        Construye la solución en el MISMO formato
        que HeuristicRouter._build_solution()
        """

        racks_sol = []
        timeline = []
        edges_info = []
        makespan = 0

        for rack in self.racks:
            rack_path_with_time = []
            rack_name = rack["name"]
            path = rack["path"]
            rack_timeline = rack["timeline"]

            if not rack_timeline:
                continue

            for ev in rack_timeline:
                if ev["type"] == "node":
                    timeline.append({
                        "rack_name": rack_name,
                        "node": ev["node"],
                        "start": ev["start"],
                        "end": ev["end"],
                        "duration": ev["duration"]
                    })
                    # agregar al path con duración
                    rack_path_with_time.append({
                        "location": ev["node"],
                        "duration": ev["duration"]
                    })
                elif ev["type"] == "edge":
                    edges_info.append({
                        "rack_name": rack_name,
                        "from": ev["from"],
                        "to": ev["to"],
                        "start_edge": ev["start"],
                        "end_edge": ev["end"],
                        "edge_time": ev["duration"]
                    })
                    # agregar al path con duración
                    rack_path_with_time.append({
                        "location": ev["to"],
                        "duration": ev["duration"]
                    })

            total_time = max(ev["end"] for ev in rack_timeline)
            makespan = max(makespan, total_time)

            racks_sol.append({
                "rack_name": rack_name,
                "path": path,
                "route_cost": total_time
            })

        logger.info(f"Simulation completed. Makespan: {makespan}, Completed racks: {self.completed}/{len(self.racks)}")

        # Guardar en ModelData
        self.data.sol_rack_route_selected = racks_sol
        self.data.sol_rack_timeline = timeline
        self.data.sol_rack_edges = edges_info
        self.data.sol_objective_value = makespan

        return makespan
