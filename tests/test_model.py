import pytest

from cobas.routing.model.engines.ortools_engine import EngineORTools


# Datos de ejemplo simples para testing

def make_test_data_case_1():
    # Caso simple línea: 1 rack, ruta única
    class Node:
        def __init__(self, name, processing_time=0, capacity=1):
            self.node_name = name
            self.node_processing_time = processing_time
            self.node_capacity = capacity

    class Rack:
        def __init__(self, name, checkpoints):
            self.rack_name = name
            self.rack_checkpoints = checkpoints

    class Data:
        def __init__(self):
            self.racks = [Rack("R1", "O1,S1")]
            self.nodes_origin = ["O1"]
            self.nodes_turntable = []
            self.nodes_analyzer = ["S1"]
            self.nodes_buffer = []
            self.nodes = [Node("O1"), Node("S1")]
            self.layout = {
                "O1": {"S1": 3},
                "S1": {}
            }
            self.edge_times = {
                ("O1","S1"): 3
            }

    return Data()

def make_test_data_case_2():
    # Caso paralelo: 2 racks llegando al mismo nodo
    class Node:
        def __init__(self, name, processing_time=0, capacity=1):
            self.node_name = name
            self.node_processing_time = processing_time
            self.node_capacity = capacity

    class Rack:
        def __init__(self, name, checkpoints):
            self.rack_name = name
            self.rack_checkpoints = checkpoints

    class Data:
        def __init__(self):
            self.racks = [Rack("R1", "O1,I1"), Rack("R2", "O2,I1")]
            self.nodes_origin = ["O1","O2"]
            self.nodes_turntable = []
            self.nodes_analyzer = ["I1"]
            self.nodes_buffer = []
            self.nodes = [Node("O1"), Node("O2"), Node("I1")]
            self.layout = {
                "O1": {"I1": 2},
                "O2": {"I1": 2},
                "I1": {}
            }
            self.edge_times = {
                ("O1","I1"): 2,
                ("O2","I1"): 2
            }

    return Data()

def make_test_data_case_3():
    # Caso ciclo: debe detectar rutas inválidas
    class Node:
        def __init__(self, name, processing_time=0, capacity=1):
            self.node_name = name
            self.node_processing_time = processing_time
            self.node_capacity = capacity

    class Rack:
        def __init__(self, name, checkpoints):
            self.rack_name = name
            self.rack_checkpoints = checkpoints

    class Data:
        def __init__(self):
            self.racks = [Rack("R1", "O1,O1")]
            self.nodes_origin = ["O1"]
            self.nodes_turntable = []
            self.nodes_analyzer = []
            self.nodes_buffer = []
            self.nodes = [Node("O1")]
            self.layout = {
                "O1": {"O1": 1}
            }
            self.edge_times = {("O1","O1"): 1}

    return Data()

# Función auxiliar para verificar overlaps de nodos
def check_node_overlaps(timeline, node_capacities):
    """
    timeline: lista de dicts {"node": n, "start": s, "end": e}
    node_capacities: dict {node_name: capacity}
    """
    for node, cap in node_capacities.items():
        events = [(t["start"], t["end"], t["rack_name"]) for t in timeline if t["node"] == node]
        print(f"Node '{node}' events (start,end,rack): {events}")
        for i in range(len(events)):
            s1,e1,rack1 = events[i]
            count = 1
            overlapping_racks = [rack1]
            for j in range(len(events)):
                if i==j: continue
                s2,e2,rack2 = events[j]
                if not (e1 <= s2 or e2 <= s1):
                    count += 1
                    overlapping_racks.append(rack2)
            if count > cap:
                print(f"Node '{node}' overcapacity! Capacity={cap}, overlapping_racks={overlapping_racks}, times={[ (s,e) for s,e,_ in events] }")
                return False
    return True

# Tests
@pytest.mark.parametrize("data_func", [make_test_data_case_1, make_test_data_case_2])
def test_model_solution(data_func):
    data = data_func()
    model = EngineORTools(data=data)
    model.execute()

    print("\n=== Selected routes and timeline ===")
    for i, sol_rack in enumerate(data.sol_rack_route_selected):
        print(f"Rack {sol_rack['rack_name']} selected path: {sol_rack['path']}")
    for t in data.sol_rack_timeline:
        print(f"Rack {t['rack_name']} at node {t['node']} start={t['start']} end={t['end']} duration={t['duration']}")

    # Selección única de ruta
    for i, sol_rack in enumerate(data.sol_rack_route_selected):
        assert len(sol_rack["path"]) >= 2
        selected_routes = sum(
            model.solver.Value(model.v_if_rack_uses_route[(i, r)])
            for r in model.set_rack_routes[i]
        )
        assert selected_routes == 1

    # Makespan >= fin de todos los nodos
    for rack_sol in data.sol_rack_route_selected:
        path = rack_sol["path"]
        i = [r.rack_name for r in data.racks].index(rack_sol["rack_name"])
        selected_route = None
        for r in model.set_rack_routes[i]:
            if model.solver.Value(model.v_if_rack_uses_route[(i,r)]) == 1:
                selected_route = r
                break
        last_node = path[-1]
        end_time = model.solver.Value(model.v_start_node[(i,selected_route,len(path)-1)]) + model._node_duration(last_node)
        assert end_time <= data.sol_objective_value

    # Node capacity
    node_capacities = {n.node_name:n.node_capacity for n in data.nodes}
    assert check_node_overlaps(data.sol_rack_timeline, node_capacities)

    # Edge capacity: cada arista no supera 5 racks simultáneamente
    for edge, intervals in model.set_edge_intervals.items():
        times = []
        for interval in intervals:
            start = model.solver.Value(interval.StartExpr())
            end = model.solver.Value(interval.EndExpr())
            times.append((start,end))
        for i,(s1,e1) in enumerate(times):
            count = 1
            for j,(s2,e2) in enumerate(times):
                if i==j: continue
                if not (e1 <= s2 or e2 <= s1):
                    count+=1
            assert count <= 5

@pytest.mark.parametrize("data_func", [make_test_data_case_3])
def test_invalid_routes(data_func):
    # Debe generar rutas vacías o lanzar error
    data = data_func()
    model = EngineORTools(data)
    routes = model._generate_routes_for_checkpoints(data.layout, ["O1","O1"])
    assert routes == []  # ruta inválida detectada

