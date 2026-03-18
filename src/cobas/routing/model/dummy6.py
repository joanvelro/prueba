import matplotlib.pyplot as plt
import networkx as nx
from ortools.sat.python import cp_model
from collections import deque, defaultdict
import random

# ==========================================================
# CONFIGURACIÓN DEL SISTEMA
# ==========================================================

HORIZON = 200
BELT_CAPACITY = 5
ROTATION_TIME_PER_90 = 2
BELT_MOVE_TIME = 1
DEST_PROCESS_TIME = 8

random.seed(42)

# ==========================================================
# LAYOUT (12 mesas + origen + destinos + buffers)
# ==========================================================

nodes = [
    "Px13",        # origen
    "n1",
    "n2",
    "n3",
    "n4",
    "n5",
    "n6",
    "n7",
    "n8",
    "n9",
    "n10",
    "n11",
    "n12",
    "Analyzer1",
    "Analyzer2",
    "Analyzer3",
    "Analyzer4",
    "Analyzer5",
    "Buffer1",
    "Buffer2"
]

# Conexiones simplificadas tipo grid
edges = [
    ("Px13","n9"),
    ("n9","n10"),
    ("n10","n11"),
    ("n11","n12"),
    ("n9","n5"),
    ("n5","n1"),
    ("n10","n6"),
    ("n6","n2"),
    ("n11","n7"),
    ("n7","n3"),
    ("n12","n8"),
    ("n8","n4"),
    ("n1","Analyzer3"),
    ("n2","Analyzer4"),
    ("n4","Analyzer5"),
    ("n6","Analyzer1"),
    ("n12","Analyzer2"),
    ("n7","Buffer1"),
    ("n11","Buffer2")
]

G = nx.DiGraph()
G.add_edges_from(edges)

# ==========================================================
# WORKFLOWS
# ==========================================================

#DESTINATIONS = ["Analyzer1","Analyzer2","Analyzer3","Analyzer4","Analyzer5"]
destination_list = ["Analyzer1", "Analyzer1","Analyzer1","Analyzer2","Analyzer2",
                     "Analyzer2", "Analyzer2","Analyzer3","Analyzer3","Analyzer3",
                     "Analyzer4", "Analyzer4","Analyzer1","Analyzer2","Analyzer5"]
def generate_racks(n=15):
    racks = []
    for i in range(len(destination_list)):
        dest = destination_list[i] #random.choice(DESTINATIONS)
        racks.append({
            "id": i,
            "origin": "Px13",
            "dest1": dest,
            "dest2": None,
            "state": "to_dest",
            "location": "Px13",
            "path": []
        })
    return racks

# ==========================================================
# HEURÍSTICO MEJORADO (SIMULACIÓN EVENTO DISCRETO REAL)
# ==========================================================

class HeuristicSimulator:

    def __init__(self, racks):
        self.time = 0
        self.racks = racks
        self.completed = 0

        # Estado dinámico
        self.belts = defaultdict(list)   # (u,v) -> [(rack_id, finish_time)]
        self.node_busy_until = defaultdict(int)
        self.history_positions = defaultdict(list)

    def shortest_path(self, start, end):
        try:
            return nx.shortest_path(G, start, end)
        except:
            return None

    def move_rack(self, rack, next_node):
        belt_key = (rack["location"], next_node)

        # limpiar cintas finalizadas
        self.belts[belt_key] = [
            (r, t) for (r, t) in self.belts[belt_key]
            if t > self.time
        ]

        if len(self.belts[belt_key]) >= BELT_CAPACITY:
            return False

        finish_time = self.time + BELT_MOVE_TIME
        self.belts[belt_key].append((rack["id"], finish_time))

        rack["location"] = next_node
        rack["available_time"] = finish_time
        rack["path"].append((self.time, next_node))
        self.history_positions[rack["id"]].append((self.time, next_node))

        return True

    def step(self):

        for rack in self.racks:

            if rack["state"] == "done":
                continue

            # esperar si aún está moviéndose o procesando
            if rack.get("available_time", 0) > self.time:
                continue

            if rack["state"] == "processing":
                if self.time >= rack["process_finish"]:
                    rack["state"] = "return"
                else:
                    continue

            if rack["state"] == "to_dest":
                target = rack["dest1"]
            elif rack["state"] == "return":
                target = rack["origin"]
            else:
                continue

            # llegada
            if rack["location"] == target:

                if rack["state"] == "to_dest":
                    rack["state"] = "processing"
                    rack["process_finish"] = self.time + DEST_PROCESS_TIME
                else:
                    rack["state"] = "done"
                    self.completed += 1
                continue

            path = self.shortest_path(rack["location"], target)
            if not path or len(path) < 2:
                continue

            next_node = path[1]
            self.move_rack(rack, next_node)

    def run(self):

        while self.time < HORIZON:
            self.step()
            self.time += 1

        return self.completed


# ==========================================================
# VISUALIZACIÓN RESULTADOS HEURÍSTICO
# ==========================================================

def plot_routes(racks):

    pos = nx.spring_layout(G, seed=3)
    plt.figure(figsize=(12,8))

    nx.draw(G, pos, with_labels=True,
            node_size=1500,
            node_color='lightblue',
            font_size=9)

    for rack in racks:
        xs = []
        ys = []
        for _, node in rack["path"]:
            xs.append(pos[node][0])
            ys.append(pos[node][1])
        if len(xs) > 1:
            plt.plot(xs, ys, alpha=0.7)

    plt.title("Rutas recorridas por racks (Heurístico)")
    plt.savefig('routes.png')
    plt.show()


def plot_completion_timeline(racks):

    completion_times = []

    for rack in racks:
        for t, node in rack["path"]:
            if rack["state"] == "done":
                completion_times.append(t)

    plt.figure()
    plt.hist(completion_times, bins=15)
    plt.title("Distribución tiempos finalización")
    plt.xlabel("Tiempo")
    plt.ylabel("Racks completados")
    plt.show()


def print_summary(racks):

    print("\n========== RESUMEN ==========")

    done = [r for r in racks if r["state"] == "done"]
    processing = [r for r in racks if r["state"] == "processing"]
    moving = [r for r in racks if r["state"] not in ["done", "processing"]]

    print("Total racks:", len(racks))
    print("Completados:", len(done))
    print("En procesamiento:", len(processing))
    print("En movimiento:", len(moving))

    for r in done:
        print(f"Rack {r['id']} completado")



# ==========================================================
# CP-SAT MODEL
# ==========================================================

def cp_sat_model(num_racks=10):

    model = cp_model.CpModel()
    racks = range(num_racks)
    T = HORIZON

    # Variables: tiempo llegada destino
    arrival = {}
    for r in racks:
        arrival[r] = model.NewIntVar(0, T, f"arrival_{r}")

    # procesamiento
    end_proc = {}
    for r in racks:
        end_proc[r] = model.NewIntVar(0, T, f"endproc_{r}")
        model.Add(end_proc[r] == arrival[r] + DEST_PROCESS_TIME)

    # retorno
    return_time = {}
    for r in racks:
        return_time[r] = model.NewIntVar(0, T, f"return_{r}")
        model.Add(return_time[r] >= end_proc[r] + 5)

    # capacidad simple agregada (no más de 5 llegando al mismo tiempo)
    for t in range(T):
        bools = []
        for r in racks:
            b = model.NewBoolVar(f"arrive_{r}_{t}")
            model.Add(arrival[r] == t).OnlyEnforceIf(b)
            model.Add(arrival[r] != t).OnlyEnforceIf(b.Not())
            bools.append(b)
        model.Add(sum(bools) <= BELT_CAPACITY)

    # objetivo: maximizar retornos dentro del horizonte
    completed = []
    for r in racks:
        b = model.NewBoolVar(f"completed_{r}")
        model.Add(return_time[r] <= HORIZON).OnlyEnforceIf(b)
        model.Add(return_time[r] > HORIZON).OnlyEnforceIf(b.Not())
        completed.append(b)

    model.Maximize(sum(completed))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10
    status = solver.Solve(model)

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        print("Racks completados:", solver.ObjectiveValue())
    else:
        print("No solución encontrada")

# ==========================================================
# PLOT RUTAS
# ==========================================================

def plot_layout(racks):

    pos = nx.spring_layout(G, seed=42)
    plt.figure(figsize=(12,8))

    nx.draw(G, pos, with_labels=True, node_size=1500, node_color='lightblue')

    for rack in racks:
        xs = []
        ys = []
        for _, node in rack["path"]:
            xs.append(pos[node][0])
            ys.append(pos[node][1])
        if xs:
            plt.plot(xs, ys)

    plt.title("Rutas de racks")
    plt.show()

# ==========================================================
# EJECUCIÓN
# ==========================================================

if __name__ == "__main__":

    racks = generate_racks()

    # Inicialización adicional necesaria
    for r in racks:
        r["available_time"] = 0
        r["path"] = []

    sim = HeuristicSimulator(racks)
    completed = sim.run()

    print("Racks completados (heurístico):", completed)

    print_summary(racks)
    plot_routes(racks)
    plot_completion_timeline(racks)

    plot_layout(racks)

    print("\nEjecutando CP-SAT...")
    cp_sat_model(10)






