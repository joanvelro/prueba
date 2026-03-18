import random

import networkx as nx
from matplotlib import pyplot as plt

from cobas.routing.context.domain.objects.nodes import Node
from cobas.routing.context.domain.objects.racks import Rack
from cobas.routing.context.model_data import ModelData


class ScenariosGenerator:
    def __init__(self) -> None:
        self.model_data: ModelData

    def draw_layout(self, diccionario_grafo, layout="spring"):

        G = nx.Graph()

        # Añadir nodos y aristas
        for nodo, conexiones in diccionario_grafo.items():
            for vecino in conexiones:
                G.add_edge(nodo, vecino)

        # si hemos construido el layout por niveles
        if layout == "levels":
            # Nivel 0 = nodos que no son BTT
            level0 = [n for n in G.nodes if not n.startswith("BTT")]
            levels = {}
            visited = set()
            current = level0
            level = 0
            while current:
                levels[level] = current
                visited.update(current)
                next_level = []
                for node in current:
                    for neigh in G.neighbors(node):
                        if neigh not in visited and neigh not in next_level:
                            next_level.append(neigh)

                current = next_level
                level += 1

            # construir posiciones
            pos = {}
            for lvl, nodes in levels.items():
                for i, node in enumerate(nodes):
                    pos[node] = (i, lvl)

        else:
            pos = nx.spring_layout(G, seed=42)

        # Dibujar
        plt.figure(figsize=(8, 6))
        nx.draw(G, pos, with_labels=True, node_color='skyblue', node_size=800, edge_color='gray', font_size=8)
        plt.show()

    def generate_nodes(self, model_data, n_nodes, node_type):
        for i in range(n_nodes):
            if node_type == "origin":
                node = Node(node_name=f"PX13-{i + 1}", node_type='Origin', node_processing_time=0.0, node_capacity=100.0)
                model_data.nodes_origin.append(node.node_name)
                model_data.nodes.append(node)
            if node_type == "analyzer":
                node = Node(node_name=f"SWA-{i + 1}", node_type='Analyzer', node_processing_time=1.0, node_capacity=100.0)
                model_data.nodes_analyzer.append(node.node_name)
                model_data.nodes.append(node)
            if node_type == "buffer":
                node = Node(node_name=f"BUF-{i + 1}", node_type='Buffer', node_processing_time=1.0, node_capacity=100.0)
                model_data.nodes_buffer.append(node.node_name)
                model_data.nodes.append(node)
            if node_type == "turntable":
                node = Node(node_name=f"BTT-{i + 1}", node_type='Turntable', node_processing_time=1.0, node_capacity=1.0)
                model_data.nodes_turntable.append(node.node_name)
                model_data.nodes.append(node)

    def generate_racks(self, model_data, n_racks, rack_equal=True, n_checkpoints=2):
        model_data.racks = []
        for i in range(n_racks):
            rack_name = f"R{i+1}"
            if rack_equal:
                # todos igual: origen 1 -> analizador 1
                checkpoints = f"{model_data.nodes_origin[0]},{model_data.nodes_analyzer[0]}"
            else:
                # variación: elegir aleatoriamente orígenes y analizadores
                origin = random.choice(model_data.nodes_origin)
                analyzers = random.sample([a for a in model_data.nodes_analyzer], n_checkpoints-1)
                checkpoints = ",".join([origin] + analyzers + [origin])
            rack = Rack(rack_name=rack_name, rack_checkpoints=checkpoints)
            model_data.racks.append(rack)

    def generate_lineal_layout(self, model_data, levels=1):
        md = model_data
        layout = {}

        # Inicializar layout
        def connect(a, b):
            layout.setdefault(a, {})
            layout.setdefault(b, {})
            layout[a][b] = 1.0
            layout[b][a] = 1.0

        # Nodos que no son turntable
        line_nodes = md.nodes_origin + md.nodes_buffer + md.nodes_analyzer
        n = len(line_nodes)

        if n == 0:
            md.layout = {}
            return

        # Turntables necesarias
        needed_tt = n * levels
        if len(md.nodes_turntable) < needed_tt:
            raise ValueError("No hay suficientes turntables para el número de niveles")

        # Crear matriz de turntables por niveles
        turntables = []
        idx = 0
        for l in range(levels):
            level = []
            for i in range(n):
                level.append(md.nodes_turntable[idx])
                idx += 1
            turntables.append(level)

        # Conectar nodos externos con la primera línea
        for i, node in enumerate(line_nodes):
            connect(node, turntables[0][i])

        # Conectar turntables horizontalmente
        for level in turntables:
            for i in range(len(level) - 1):
                connect(level[i], level[i + 1])

        # Conectar turntables verticalmente entre niveles
        for l in range(levels - 1):
            for i in range(n):
                connect(turntables[l][i], turntables[l + 1][i])

        md.layout = layout

    def generate_layout(self, model_data):
        # Generar layout: simple conexión entre turntables, origenes a turntables, turntables a analizadores
        md = model_data
        layout = {}

        # Conexión entre turntables (por filas)
        for node in md.nodes_turntable:
            layout[node] = {}

        # Conectar todos los turntables en cadena para asegurar conectividad
        for i in range(len(md.nodes_turntable) - 1):
            a, b = md.nodes_turntable[i], md.nodes_turntable[i + 1]
            layout[a][b] = 1.0
            layout[b][a] = 1.0

        # Conexiones aleatorias adicionales entre turntables
        for i in range(len(md.nodes_turntable)):
            for j in range(i + 2, len(md.nodes_turntable)):  # evitar reconectar adyacentes ya conectados
                if random.random() < 0.3:  # probabilidad más baja para no saturar
                    layout[md.nodes_turntable[i]][md.nodes_turntable[j]] = 1.0
                    layout[md.nodes_turntable[j]][md.nodes_turntable[i]] = 1.0

        # Conectar orígenes a primeros turntables
        for i, origin in enumerate(md.nodes_origin):
            tt = md.nodes_turntable[i % len(md.nodes_turntable)]
            layout.setdefault(origin, {})
            layout[origin][tt] = 1.0
            layout.setdefault(tt, {})
            layout[tt][origin] = 1.0

        # Conectar a analizadores últimos turntables
        for i, analyzer in enumerate(md.nodes_analyzer):
            tt = md.nodes_turntable[-(i % len(md.nodes_turntable)) - 1]
            layout.setdefault(tt, {})
            layout[tt][analyzer] = 1.0
            layout.setdefault(analyzer, {})
            layout[analyzer][tt] = 1.0

            # Ningún BTT queda solo con otro BTT
            for i in md.nodes_turntable:
                vecinos = layout[i].keys()
                tiene_origen_analizador = any(v in md.nodes_origin + md.nodes_analyzer for v in vecinos)
                if len(vecinos) == 1 and not tiene_origen_analizador:
                    # Conectar a otro BTT extra
                    posibles = [b for b in md.nodes_turntable if b != i and b not in vecinos]
                    if posibles:
                        b = random.choice(posibles)
                        layout[i][b] = 1.0
                        layout[b][i] = 1.0

        md.layout = layout