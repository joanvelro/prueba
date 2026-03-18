import networkx as nx
import random
import matplotlib.pyplot as plt
from collections import defaultdict

# -------------------------------------------------
# PARÁMETROS
# -------------------------------------------------

BELT_CAPACITY = 5
BELT_MOVE_TIME = 3
DEST_PROCESS_TIME = 6
HORIZON = 50

# -------------------------------------------------
# LAYOUT
# -------------------------------------------------

G = nx.DiGraph()

origin = "PX13"
buffers = ["B1", "B2"]
destinations = ["A1", "A2", "A3", "A4", "A5"]
tables = [f"T{i}" for i in range(1, 13)]

# Añadir nodos
for n in [origin] + buffers + destinations + tables:
    G.add_node(n)

G.add_edge(origin, "T9")
G.add_edge("B1", "T1")
G.add_edge("B2", "T11")
G.add_edge("A1", "T10")
G.add_edge("A2", "T12")
G.add_edge("A3", "T2")
G.add_edge("A4", "T3")
G.add_edge("A5", "T4")
G.add_edge('T1', "T5")
G.add_edge('T1', "B1")
G.add_edge('T2', "T1")
G.add_edge('T2', "A3")
G.add_edge('T2', "T6")
G.add_edge('T2', "T3")
G.add_edge('T3', "A4")
G.add_edge('T3', "T2")
G.add_edge('T3', "T4")
G.add_edge('T3', "T7")
G.add_edge('T4', "T3")
G.add_edge('T4', "A5")
G.add_edge('T4', "T8")
G.add_edge("T5", 'T1')
G.add_edge('T5', "T6")
G.add_edge('T5', "T9")
G.add_edge('T6', "T7")
G.add_edge('T6', "T2")
G.add_edge('T6', "T10")
G.add_edge('T6', "T5")
G.add_edge('T7', "T3")
G.add_edge('T7', "T6")
G.add_edge('T7', "T11")
G.add_edge('T7', "T8")
G.add_edge('T8', "T4")
G.add_edge('T8', "T7")
G.add_edge('T9', "T5")
G.add_edge('T9', "T10")
G.add_edge('T9', origin)
G.add_edge('T8', "T12")
G.add_edge('T10', "T9")
G.add_edge('T10', "T6")
G.add_edge('T10', "T11")
G.add_edge('T10', "A1")
G.add_edge('T11', "T10")
G.add_edge('T11', "T7")
G.add_edge('T11', "T12")
G.add_edge('T11', "B2")
G.add_edge('T12', "A2")
G.add_edge('T12', "T8")
G.add_edge('T12', "T11")



# -------------------------------------------------
# GENERAR RACKS
# -------------------------------------------------


def generate_racks(n=50):
    racks = []
    for i in range(n):
        racks.append({
            "id": i,
            "origin": origin,
            "dest": random.choice(destinations),
            "location": origin,
            "state": "to_dest",
            "available_time": 0,
            "path_timed": []  ,# (start_time, end_time, from, to, state)
            "process_finish": None,
            "path": [origin]
        })
    # racks = sorted(racks, key=lambda x: x['dest'])
    return racks


class HeuristicSimulator:

    def __init__(self, racks, debug=False):
        self.time = 0
        self.racks = racks
        self.completed = 0
        self.debug = debug

        self.routes_by_dest = {}  # destino → ruta fijada

        # cintas activas: (u,v) -> [(rack_id, finish_time)]
        self.belts = defaultdict(list)

    def shortest_path(self, start, end):
        try:
            return nx.shortest_path(G, start, end)
        except nx.NetworkXNoPath:
            return None

    def clean_belts(self):
        for k in self.belts:
            self.belts[k] = [
                (r, t) for (r, t) in self.belts[k]
                if t > self.time
            ]

    # def try_move(self, rack, next_node):
    #
    #     belt = (rack["location"], next_node)
    #
    #     # limpiar terminados
    #     self.clean_belts()
    #
    #     if len(self.belts[belt]) >= BELT_CAPACITY:
    #         return False
    #
    #     finish = self.time + BELT_MOVE_TIME
    #     self.belts[belt].append((rack["id"], finish))
    #
    #     rack["location"] = next_node
    #     rack["available_time"] = finish
    #     rack["path"].append(next_node)
    #
    #     if self.debug:
    #         print(f"t={self.time} rack {rack['id']} -> {next_node}")
    #
    #     return True

    # def try_move(self, rack, next_node):
    #
    #     belt = (rack["location"], next_node)
    #     self.clean_belts()
    #
    #     if len(self.belts[belt]) >= BELT_CAPACITY:
    #         return False
    #
    #     start = self.time
    #     finish = self.time + BELT_MOVE_TIME
    #
    #     self.belts[belt].append((rack["id"], finish))
    #
    #     rack["path_timed"].append(
    #         (start, finish, rack["location"], next_node, "move")
    #     )
    #
    #     rack["location"] = next_node
    #     rack["available_time"] = finish
    #     rack["path"].append(next_node)
    #
    #     return True

    def try_move(self, rack, next_node):

        belt = (rack["location"], next_node)
        self.clean_belts()

        if len(self.belts[belt]) >= BELT_CAPACITY:
            return False

        start = self.time
        finish = self.time + BELT_MOVE_TIME

        self.belts[belt].append((rack["id"], finish))

        # Evento cinta
        rack["path_timed"].append(
            (start, finish, rack["location"], next_node, "belt")
        )

        rack["location"] = next_node
        rack["available_time"] = finish
        rack["path"].append(next_node)

        # Si llega a mesa, registrar ocupación 1 unidad tiempo
        if next_node.startswith("T"):
            rack["path_timed"].append(
                (finish, finish + 1, next_node, next_node, "table")
            )



        return True

    def step(self):

        for rack in self.racks:

            if rack["state"] == "done":
                continue

            # esperar movimiento o proceso
            if rack["available_time"] > self.time:
                continue

            # procesamiento
            if rack["state"] == "processing":
                if self.time >= rack["process_finish"]:
                    rack["state"] = "return"
                else:
                    continue

            # determinar objetivo
            if rack["state"] == "to_dest":
                target = rack["dest"]
            elif rack["state"] == "return":
                target = rack["origin"]
            else:
                continue



            # llegada
            # if rack["location"] == target:
            #
            #     if rack["state"] == "to_dest":
            #         rack["state"] = "processing"
            #         rack["process_finish"] = self.time + DEST_PROCESS_TIME
            #     else:
            #         rack["state"] = "done"
            #         self.completed += 1
            #
            #     continue

            if rack["location"] == target:

                if rack["state"] == "to_dest":

                    start = self.time
                    finish = self.time + DEST_PROCESS_TIME

                    rack["path_timed"].append(
                        (start, finish, target, target, "destination")
                    )

                    rack["state"] = "processing"
                    rack["process_finish"] = finish

                else:
                    rack["state"] = "done"
                    self.completed += 1

                continue

            # siguiente paso
            path = self.shortest_path(rack["location"], target)

            if not path:
                continue

            if len(path) < 2:
                continue

            next_node = path[1]
            self.try_move(rack, next_node)

    def run(self):

        while self.time < HORIZON:
            self.step()
            self.time += 1

        return self.completed

def plot_schedule(racks):

    plt.figure(figsize=(14,8))

    for idx, rack in enumerate(racks):

        for event in rack["path_timed"]:

            start, end, n1, n2, etype = event

            if etype == "belt":
                color = "blue"
            elif etype == "table":
                color = "orange"
            elif etype == "destination":
                color = "green"
            else:
                continue

            plt.barh(
                idx,
                end - start,
                left=start,
                height=0.6,
                color=color
            )

    plt.xlabel("Tiempo")
    plt.ylabel("Rack")
    plt.title("Schedule operativo")
    plt.grid(True, axis='x', alpha=0.3)
    plt.tight_layout()
    plt.show()

def plot_belt_occupation(racks):

    time_series = [0] * HORIZON

    for rack in racks:
        for start, end, n1, n2, etype in rack["path_timed"]:
            if etype == "belt":
                for t in range(int(start), int(end)):
                    if t < HORIZON:
                        time_series[t] += 1

    plt.figure()
    plt.plot(time_series)
    plt.title("Ocupación total de cintas")
    plt.xlabel("Tiempo")
    plt.ylabel("Racks en cintas")
    plt.grid(True)
    plt.show()

def plot_table_utilization(racks):

    table_usage = {t: [0]*HORIZON for t in tables}

    for rack in racks:
        for start, end, n1, n2, etype in rack["path_timed"]:
            if etype == "table":
                for t in range(int(start), int(end)):
                    if t < HORIZON:
                        table_usage[n1][t] += 1

    plt.figure(figsize=(10,6))

    for t in tables:
        utilization = sum(table_usage[t]) / HORIZON
        plt.bar(t, utilization)

    plt.xticks(rotation=45)
    plt.title("Utilización promedio mesas")
    plt.ylabel("Uso promedio")
    plt.tight_layout()
    plt.show()

def compute_makespan(racks):

    end_times = []

    for rack in racks:
        if rack["state"] == "done":
            last_event = rack["path_timed"][-1]
            end_times.append(last_event[1])

    if end_times:
        makespan = max(end_times)
    else:
        makespan = 0

    print("Makespan total:", makespan)
    return makespan

def plot_throughput(racks):

    completion_times = []

    for rack in racks:
        if rack["state"] == "done":
            last_event = rack["path_timed"][-1]
            completion_times.append(last_event[1])

    completion_times.sort()

    cumulative = []
    times = []

    count = 0
    for t in range(HORIZON):
        while completion_times and completion_times[0] <= t:
            completion_times.pop(0)
            count += 1
        cumulative.append(count)
        times.append(t)

    plt.figure()
    plt.plot(times, cumulative)
    plt.title("Throughput acumulado")
    plt.xlabel("Tiempo")
    plt.ylabel("Racks completados")
    plt.grid(True)
    plt.show()


def plot_routes(racks):

    pos = nx.spring_layout(G, seed=2)
    plt.figure(figsize=(12,8))

    nx.draw(G, pos, with_labels=True,
            node_size=1500,
            node_color='lightblue')

    for r in racks:
        coords = [pos[n] for n in r["path"]]
        if len(coords) > 1:
            xs = [c[0] for c in coords]
            ys = [c[1] for c in coords]
            plt.plot(xs, ys, alpha=0.6)

    plt.title("Rutas recorridas (Heurístico)")
    plt.show()


def print_summary(racks):

    done = [r for r in racks if r["state"] == "done"]
    print("\n========== RESUMEN ==========")
    print("Total racks:", len(racks))
    print("Completados:", len(done))



def plot_directed_layout():

    pos = {}

    # ---------------------------
    # CAPA 1: ORIGEN
    # ---------------------------
    pos["PX13"] = (0, 5)

    # ---------------------------
    # CAPA 2: BUFFERS
    # ---------------------------
    for i, b in enumerate(buffers):
        pos[b] = (2, 6 - i*2)

    # ---------------------------
    # CAPA 3: MESAS (12)
    # ---------------------------
    for i, t in enumerate(tables):
        pos[t] = (5, 11 - i)

    # ---------------------------
    # CAPA 4: DESTINOS
    # ---------------------------
    for i, d in enumerate(destinations):
        pos[d] = (9, 8 - i*2)

    plt.figure(figsize=(14,10))

    # Colores por tipo
    node_colors = []
    for n in G.nodes():
        if n == "PX13":
            node_colors.append("red")
        elif n in buffers:
            node_colors.append("purple")
        elif n in tables:
            node_colors.append("orange")
        elif n in destinations:
            node_colors.append("green")
        else:
            node_colors.append("gray")

    nx.draw(
        G,
        pos,
        with_labels=True,
        node_size=1500,
        node_color=node_colors,
        arrows=True,
        arrowstyle='-|>',
        arrowsize=20
    )

    plt.title("Layout dirigido ordenado")
    plt.axis("off")
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":

    racks = generate_racks(n=50)

    sim = HeuristicSimulator(racks, debug=False)
    completed = sim.run()

    plot_directed_layout()
    print_summary(racks)
    plot_schedule(racks)
    plot_belt_occupation(racks)
    plot_table_utilization(racks)
    compute_makespan(racks)
    plot_throughput(racks)
