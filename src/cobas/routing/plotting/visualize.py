import colorsys
import logging
import os
import shutil
from collections import OrderedDict, defaultdict
from datetime import datetime, timedelta

import imageio
import networkx as nx
import pandas as pd
from matplotlib import pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Rectangle
import plotly.express as px
import plotly.graph_objects as go

from cobas.routing.context.model_data import ModelData


logger = logging.getLogger(__name__)


class Visualize(object):
    """
    Class to visualize optimization results
    """

    def __init__(self, data: ModelData) -> None:
        """
        """

        self.data = data

    def _prepare_dirs(self, frame_dir, folders):
        """Prepare directories for storing frames and gifs"""
        if os.path.exists(frame_dir):
            shutil.rmtree(frame_dir)
        os.makedirs(frame_dir)
        for f in folders:
            os.makedirs(f"{frame_dir}/{f}")

    def _build_layout(self, data, pos=None, T_MAX=0, timeline=None, rack_colors=None, frame_dir="data/frames"):
        G = nx.DiGraph(data.layout)
        for u, targets in data.layout.items():
            for v in targets:
                G.add_edge(u, v)
        if pos is None:
            # Posiciones automáticas
            pos = nx.spring_layout(G, seed=42)

        # LOOP TEMPORAL
        for t in range(T_MAX + 1):
            # ---------- GRAFO ----------
            fig_g, ax_g = plt.subplots(figsize=(7, 4))
            nx.draw_networkx_nodes(G, pos, node_color="lightblue", node_size=900, ax=ax_g)
            nx.draw_networkx_edges(G, pos, alpha=0.3, ax=ax_g)
            nx.draw_networkx_labels(G, pos, font_size=9, ax=ax_g)

            for rack, evs in timeline.items():
                color = rack_colors[rack]
                for i, ev in enumerate(evs):
                    start, end = ev["start"], ev["end"]
                    node = ev["node"]

                    # Rack visible en nodo
                    if start <= t < end:
                        x, y = pos[node]
                        ax_g.scatter(x, y, s=500, color=color, zorder=5)
                        ax_g.text(x, y + 0.15, rack, ha="center", fontsize=10)
                        break

                    # Tiempo de espera/desplazamiento
                    if i < len(evs) - 1:
                        next_ev = evs[i + 1]
                        gap_start, gap_end = end, next_ev["start"]
                        if gap_start <= t < gap_end:
                            u, v = node, next_ev["node"]
                            alpha = (t - gap_start) / (gap_end - gap_start)
                            x = (1 - alpha) * pos[u][0] + alpha * pos[v][0]
                            y = (1 - alpha) * pos[u][1] + alpha * pos[v][1]
                            ax_g.scatter(x, y, s=400, color=color, alpha=0.8, zorder=5)
                            ax_g.text(x, y + 0.12, rack, ha="center", fontsize=9)
                            break

            ax_g.set_title(f"Grafo – t={t}")
            ax_g.axis("off")
            fig_g.savefig(f"{frame_dir}/layout/grafo_{t:03d}.png")
            plt.close(fig_g)

    def _build_gantt(self, timeline, rack_colors, T_MAX=0, frame_dir="data/frames", rack_names=None):
        # LOOP TEMPORAL
        for t in range(T_MAX + 1):
            fig_ga, ax_ga = plt.subplots(figsize=(9, 4))
            for i, (rack, evs) in enumerate(timeline.items()):
                color = rack_colors[rack]
                for j, ev in enumerate(evs):
                    start, end = ev["start"], ev["end"]
                    node = ev["node"]

                    # Nodo
                    active = start <= t < end
                    ax_ga.add_patch(Rectangle(
                        (start, i - 0.4),
                        end - start,
                        0.8,
                        color=color,
                        alpha=1.0 if active else 0.85
                    ))
                    if active:
                        ax_ga.text(
                            (start + end) / 2, i,
                            node,
                            ha="center", va="center",
                            color="white", fontsize=9, weight="bold"
                        )

                    # Espera / desplazamiento
                    if j < len(evs) - 1:
                        next_ev = evs[j + 1]
                        gap_start, gap_end = end, next_ev["start"]
                        if gap_end > gap_start:
                            active_gap = gap_start <= t < gap_end
                            ax_ga.add_patch(Rectangle(
                                (gap_start, i - 0.4),
                                gap_end - gap_start,
                                0.8,
                                color=color,
                                alpha=0.7 if active_gap else 0.4
                            ))
                            if active_gap:
                                ax_ga.text(
                                    (gap_start + gap_end) / 2, i,
                                    f"{node}→{next_ev['node']}",
                                    ha="center", va="center",
                                    fontsize=8
                                )

            ax_ga.set_yticks(range(len(rack_names)))
            ax_ga.set_yticklabels(rack_names)
            ax_ga.set_xlim(0, T_MAX + 1)
            ax_ga.set_ylim(-1, len(rack_names))
            ax_ga.set_xlabel("Time")
            ax_ga.set_title(f"Gantt – t={t}")
            fig_ga.savefig(f"{frame_dir}/gantt/gantt_{t:03d}.png")
            plt.close(fig_ga)

    def plot_racks_timeline(self, show="both", pos=None, frame_dir="data/frames", folders = ["layout", "gantt"]):
        logger.info("Plotting racks timeline...")
        data = self.data
        self._prepare_dirs(frame_dir, folders)

        events = getattr(data, "sol_rack_timeline", [])
        T_MAX = int(getattr(data, "sol_objective_value", 0))

        # Orden racks por aparición
        timeline = OrderedDict()
        for ev in events:
            name = ev["rack_name"]
            timeline.setdefault(name, []).append(ev)

        for evs in timeline.values():
            evs.sort(key=lambda e: e["start"])

        rack_names = list(timeline.keys())
        # Colores por rack
        colors = plt.cm.tab10.colors
        rack_colors = {
            r: colors[i % len(colors)]
            for i, r in enumerate(rack_names)
        }

        # Layout
        if show in ("layout", "both"):
            self._build_layout(
                data=data,
                pos=pos,
                T_MAX=T_MAX,
                timeline=timeline,
                rack_colors=rack_colors,
                frame_dir=frame_dir
            )

        # Gantt
        if show in ("gantt", "both"):
            self._build_gantt(
                timeline=timeline,
                rack_colors=rack_colors,
                T_MAX=T_MAX,
                frame_dir=frame_dir,
                rack_names=rack_names
            )

        # Gifs
        if show in ("layout", "both"):
            path = f"{frame_dir}/layout"
            files = sorted(f for f in os.listdir(path) if f.endswith(".png"))
            imgs = [imageio.v2.imread(os.path.join(path, f)) for f in files]
            if imgs:
                imageio.mimsave(f"{frame_dir}/layout.gif", imgs, duration=0.4)

        if show in ("gantt", "both"):
            path = f"{frame_dir}/gantt"
            files = sorted(f for f in os.listdir(path) if f.endswith(".png"))
            imgs = [imageio.v2.imread(os.path.join(path, f)) for f in files]
            if imgs:
                imageio.mimsave(f"{frame_dir}/gantt.gif", imgs, duration=0.4)

        # Animación
        if show == "both":
            ani = self.show_gifs_together(
                grafo_gif=f"{frame_dir}/layout.gif",
                gantt_gif=f"{frame_dir}/gantt.gif",
                gif_duration=0.4
            )
        else:
            ani = self.show_single_gif(
                gif_path=f"{frame_dir}/{show}.gif",
                title=show.capitalize(),
                gif_duration=0.4
            )

        return ani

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

    def show_single_gif(self, gif_path, title, gif_duration):
        imgs = imageio.mimread(gif_path)

        fig, ax = plt.subplots(figsize=(7, 5))
        ax.axis("off")

        im = ax.imshow(imgs[0])
        ax.set_title(title)

        def update(i):
            im.set_data(imgs[i])
            ax.set_title(f"{title} – t = {i}")
            return (im,)

        ani = FuncAnimation(
            fig,
            update,
            frames=len(imgs),
            interval=gif_duration * 1000,
            repeat=False
        )

        plt.tight_layout()
        plt.show()

        return ani

    def plot_node_occupancy(self, normalize=False):
        """
        Diagrama de barras de ocupación de nodos.

        normalize=False  → muestra tiempo total ocupado
        normalize=True   → muestra ratio respecto al makespan
        """

        df = pd.DataFrame(self.data.sol_rack_timeline)
        makespan = self.data.sol_objective_value

        # Sumar duración total por nodo
        occ = (
            df.groupby("node")["duration"]
            .sum()
            .reset_index()
            .sort_values("duration", ascending=False)
        )

        if normalize:
            occ["value"] = occ["duration"] / makespan
            y_label = "Utilization (0–1)"
            title = "Node Utilization Ratio"
        else:
            occ["value"] = occ["duration"]
            y_label = "Total Occupied Time"
            title = "Total Node Occupancy Time"

        fig = px.bar(
            occ,
            x="node",
            y="value",
            text="value",
            title=title
        )

        fig.update_layout(
            xaxis_title="Node",
            yaxis_title=y_label,
            template="plotly_white"
        )

        fig.update_traces(textposition="outside")

        fig.show()

    def plot_node_heatmap(self, pos=None, show=False, mode="num_visits", exclude=None):
        """
        modes:
            num_visits: número de visitas al nodo
            node_congestion: ocupación media del nodo (quitar capacidad?)
                    racks_medios=sum duracion/tiempo_total
                    poner esto? congestion= racks medios/ capacidad
                    0 vacío
                    0.5 mitad de capacidad
                    1 lleno
                    >1 saturado
            racks_hour: 1000 racks por hora
        """
        # exclude: origin, destinations, origin_destinations

        nodes = list(self.data.layout.keys())

        # MODE 1: número de visitas
        if mode == "num_visits":
            visits = defaultdict(int)
            for ev in self.data.sol_rack_timeline:
                visits[ev["node"]] += 1

            metric = visits
            cmax = max(visits.values()) if visits else 1
            title = "Number of visits"

            #Dataframe con los datos
            df = pd.DataFrame([
                {"node": n, "num_visits": visits.get(n, 0)}
                for n in nodes
            ])

        # MODE 2: congestión nodo
        elif mode == "node_congestion":
            node_time = defaultdict(float)
            for ev in self.data.sol_rack_timeline:
                node_time[ev["node"]] += ev["duration"]

            max_time = max(ev["end"] for ev in self.data.sol_rack_timeline)
            metric = {n: node_time.get(n, 0) / max_time for n in nodes}
            # metric = {}
            # for n in nodes:
            #     avg_racks = node_time.get(n, 0) / max_time
            #     capacity = node_capacity.get(n, 1)
            #     metric[n] = avg_racks / capacity
            cmax = 1
            title = "Node congestion"
            # Dataframe con los datos
            rows = []
            for n in nodes:
                total_time = node_time.get(n, 0)
                avg_occupancy = total_time / max_time if max_time else 0

                rows.append({
                    "node": n,
                    "total_time": total_time,
                    "avg_occupancy": avg_occupancy
                })

            df = pd.DataFrame(rows)

        # MODE 3: racks por hora
        elif mode == "racks_hour":
            HOUR = 3600  # segundos
            node_hour_counts = defaultdict(lambda: defaultdict(int))  # nodo-hora-num racks

            for ev in self.data.sol_rack_timeline:
                node = ev["node"]
                start = ev["start"]
                # Hora de inicio del rack
                hour = int(start // HOUR)
                node_hour_counts[node][hour] += 1  # 1 rack por evento

            # Máximo número de racks por hora para cada nodo
            metric = {}
            for n in nodes:
                if n in node_hour_counts:
                    metric[n] = max(node_hour_counts[n].values())
                else:
                    metric[n] = 0
            # DataFrame para mostrar los números
            rows = []
            for node, hours in node_hour_counts.items():
                for hour, count in hours.items():
                    rows.append({
                        "node": node,
                        "hour": hour,
                        "racks": count
                    })

            df = pd.DataFrame(rows)
            df = df.pivot(index="node", columns="hour", values="racks").fillna(0)

            cmax = 1000  # máximo para la escala de color
            title = "Racks per hour"

        else:
            raise ValueError("mode must be: num_visits, node_congestion, racks_hour")

        # Layout
        if pos is None:
            pos = nx.spring_layout(self.data.layout, seed=42)

        edge_x, edge_y = [], []
        for u, nbrs in self.data.layout.items():
            if u not in pos:
                continue
            for v in nbrs.keys():
                if v not in pos:
                    continue
                x0, y0 = pos[u]
                x1, y1 = pos[v]
                edge_x += [x0, x1, None]
                edge_y += [y0, y1, None]

        node_x, node_y = [], []
        node_color = []
        hover_text = []
        node_text = []

        for n in nodes:
            if n in pos:
                x, y = pos[n]
                value = metric.get(n, 0)

                node_x.append(x)
                node_y.append(y)
                node_text.append(n)

                hover_text.append(f"{n}<br>{title}: {value:.2f}")
                node_color.append("white" if value == 0 else value)

        # Plot
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=edge_x,
            y=edge_y,
            mode='lines',
            line=dict(width=1, color='rgba(150,150,150,0.4)'),
            hoverinfo='none'
        ))

        colorscale = [
            [0.0, "green"],
            [0.5, "orange"],
            [1.0, "red"]
        ]

        fig.add_trace(go.Scatter(
            x=node_x,
            y=node_y,
            mode='markers+text',
            text=node_text,
            textposition="bottom center",
            marker=dict(
                size=40,
                color=node_color,
                colorscale=colorscale,
                cmin=0,
                cmax=cmax,
                colorbar=dict(title=title),
                line=dict(width=1, color='black')
            ),
            hovertext=hover_text,
            hoverinfo='text'
        ))

        fig.update_layout(
            title=f"Node Heatmap: {title}",
            template="plotly_white",
            showlegend=False,
            xaxis=dict(showgrid=False, zeroline=False, visible=False),
            yaxis=dict(showgrid=False, zeroline=False, visible=False),
            height=600,
            width=1600
        )

        if show:
            fig.show()
        else:
            return fig, df

    def plot_routes_by_rack_interactive(self, pos=None, show=False):
        """
        Draw the graph with routes colored by rack, using Plotly for interactivity.
         - Edges in light gray.
         - Routes colored by rack.
         - Nodes on top with labels.
         - Hover info for nodes and routes.
        """

        # Layout
        if pos is None:
            # Posiciones automáticas
            pos = nx.spring_layout(self.data.layout, seed=42)

        fig = go.Figure()

        for u, neighbors in self.data.layout.items():
            for v in neighbors:

                if u not in pos or v not in pos:
                    continue

                x0, y0 = pos[u]
                x1, y1 = pos[v]

                fig.add_trace(go.Scatter(
                    x=[x0, x1],
                    y=[y0, y1],
                    mode="lines",
                    line=dict(width=1, color="rgba(150,150,150,0.3)"),
                    hoverinfo="none",
                    showlegend=False
                ))

        # Rutas por rack
        colors = [
            "#e41a1c", "#377eb8", "#4daf4a", "#984ea3",
            "#ff7f00", "#ffff33", "#a65628", "#f781bf"
        ]

        for idx, rack in enumerate(self.data.sol_rack_route_selected):

            path = rack["path"]
            rack_name = rack["rack_name"]

            xs = []
            ys = []

            for node in path:
                if node in pos:
                    xs.append(pos[node][0])
                    ys.append(pos[node][1])

            fig.add_trace(go.Scatter(
                x=xs,
                y=ys,
                mode="lines+markers",
                name=rack_name,
                line=dict(
                    width=4,
                    color=colors[idx % len(colors)]
                ),
                marker=dict(size=10),
                opacity=0.85
            ))

        # Nodes
        fig.add_trace(go.Scatter(
            x=[pos[n][0] for n in pos],
            y=[pos[n][1] for n in pos],
            mode="markers+text",
            text=list(pos.keys()),
            textposition="bottom center",
            marker=dict(size=18, color="black"),
            showlegend=False
        ))

        fig.update_layout(
            title="Routes per Rack (Interactive)",
            template="plotly_white",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            legend_title="Racks",
            height=600
        )

        if show:
            fig.show()
        else:
            return fig

    def plot_gantt_by_node(self, show=False):
        """
        """
        data = self.data
        events = getattr(data, "sol_rack_timeline", [])

        racks = sorted(set(ev["rack_name"] for ev in events))
        # Agrupar por rack
        events_by_rack = {r: [] for r in racks}
        for ev in events:
            events_by_rack[ev["rack_name"]].append(ev)

        # Ordenar por tiempo
        for r in racks:
            events_by_rack[r].sort(key=lambda x: x["start"])

        # Nodos en solución
        nodes = sorted(set(ev["node"] for ev in events))
        # Colores según tipo de nodo
        origin = self.data.nodes_origin
        analyzers = self.data.nodes_analyzer
        buffers = self.data.nodes_buffer
        turntables = self.data.nodes_turntable
        others = [n for n in nodes if n not in origin + analyzers + buffers + turntables]

        origin_colors = self._generate_distinct_colors(len(origin), base_hue=0.5)
        analyzers_colors = self._generate_distinct_colors(len(analyzers), base_hue=0.33)
        buffers_colors = self._generate_distinct_colors(len(buffers), base_hue=0.6)
        turntables_colors = self._generate_distinct_colors(len(turntables), base_hue=0.83)
        others_colors = self._generate_distinct_colors(len(others), base_hue=0.17)

        COLORS = {
            **dict(zip(origin, origin_colors)),
            **dict(zip(analyzers, analyzers_colors)),
            **dict(zip(buffers, buffers_colors)),
            **dict(zip(turntables, turntables_colors)),
            **dict(zip(others, others_colors))
        }

        # dynamic_colors = self._generate_distinct_colors(len(nodes))
        # COLORS = {node: dynamic_colors[i] for i, node in enumerate(nodes) if node in self.data.nodes_origin}
        TRANSIT_COLOR = "#85929E"  # gris claro

        # traces_data
        traces_data = {}

        for node in nodes:
            traces_data[node] = {"dur": [], "rack": [], "start": [], "end": []}
        traces_data["Edge"] = {"dur": [], "rack": [], "start": [], "end": []}

        for r in racks:
            evs = events_by_rack[r]

            for i, ev in enumerate(evs):

                # Nodo normal
                traces_data[ev["node"]]["dur"].append(ev["duration"])
                traces_data[ev["node"]]["rack"].append(r)
                traces_data[ev["node"]]["start"].append(ev["start"])
                traces_data[ev["node"]]["end"].append(ev["end"])

                # Edge
                if i < len(evs) - 1:
                    next_ev = evs[i + 1]
                    if ev["end"] < next_ev["start"]:
                        gap_start = ev["end"]
                        gap_end = next_ev["start"]

                        traces_data["Edge"]["dur"].append(gap_end - gap_start)
                        traces_data["Edge"]["rack"].append(r)
                        traces_data["Edge"]["start"].append(gap_start)
                        traces_data["Edge"]["end"].append(gap_end)


        fig = go.Figure()

        for el, d in traces_data.items():

            if el == "Edge":
                color = TRANSIT_COLOR
                opacity = 0.5
            else:
                color = COLORS[el]
                opacity = 0.95

            fig.add_trace(go.Bar(
                name=el,
                showlegend=False,
                orientation="h",
                y=d["rack"],
                x=d["dur"],
                base=d["start"],
                marker_color=color,
                opacity=opacity,
                # text=[el] * len(d["rack"]),
                # textposition="inside",
                customdata=d["end"],
                hovertemplate=(
                    "Rack: %{y}<br>"
                    f"Elemento: {el}<br>"
                    "Inicio: %{base}<br>"
                    "Duración: %{x}<br>"
                    "Fin: %{customdata}"
                    "<extra></extra>"
                ),
            ))

        # ---------------------------------
        # Leyenda manual
        # ---------------------------------
        for node, color in COLORS.items():
            fig.add_trace(go.Scatter(
                x=[None], y=[None],
                mode='markers',
                marker=dict(size=14, color=color, symbol="square"),
                name=node,
                showlegend=True,
                hoverinfo='skip'
            ))

        # Añadir edge a leyenda
        fig.add_trace(go.Scatter(
            x=[None], y=[None],
            mode='markers',
            marker=dict(size=14, color=TRANSIT_COLOR, symbol="square"),
            name="Edge",
            showlegend=True,
            hoverinfo='skip'
        ))

        fig.update_layout(
            barmode="overlay",
            bargap=0.2,
            xaxis_title="Time",
            yaxis_title="Rack",
            title="Schedule Gantt Chart",
            legend=dict(orientation="h", y=-0.25),
            template="plotly_white",
            height=450
        )

        fig.update_yaxes(categoryorder="array", categoryarray=racks[::-1])

        if show:
            fig.show()
        else:
            return fig

    def _generate_distinct_colors(self, n, base_hue=None, spread=1.0, saturation=0.5, lightness=0.5):
        # colores intensos: saturation = 0.75 lightness = 0.5
        # colores suaves: saturation = 0.35 lightness = 0.8
        # base_hue=0.0 rojo
        # base_hue=0.17 amarillo
        # base_hue=0.33 verde
        # base_hue=0.5 cian
        # base_hue=0.6 azul
        # base_hue=0.83 magenta
        colors = []
        for i in range(n):
            if base_hue is None:
                hue = i / n
            else:
                hue = base_hue
                min_l = 0.35  # más oscuro
                max_l = 0.85  # más claro
                if n > 1:
                    lightness = min_l + (max_l - min_l) * (i / (n - 1))
                else:
                    lightness = (min_l + max_l) / 2
            #     hue = (base_hue + (i / n - 0.5) * spread) % 1.0
            r, g, b = colorsys.hls_to_rgb(hue, lightness, saturation)
            colors.append(f"rgb({int(r * 255)}, {int(g * 255)}, {int(b * 255)})")
        return colors


    def plot_timeline_grouped(self):

        data = self.data
        events = getattr(data, "sol_rack_timeline", [])

        # Clasificar nodos por grupo
        nodes_origin = set(getattr(self.data, "nodes_origin", []))
        nodes_buffer = set(getattr(self.data, "nodes_buffer", []))
        nodes_analysis = set(getattr(self.data, "nodes_analysis", []))
        nodes_turntable = set(getattr(self.data, "nodes_turntable", []))

        def get_group(node):
            if node in nodes_origin:
                return "Origen"
            elif node in nodes_buffer:
                return "Buffer"
            elif node in nodes_analysis:
                return "Analizador"
            elif node in nodes_turntable:
                return "Turntable"
            else:
                return "Otro"

        # Fecha base ficticia
        base_time = datetime(2000, 1, 1)

        rows = []

        for ev in events:
            rows.append({
                "Inicio": base_time + timedelta(seconds=float(ev["start"])),
                "Fin": base_time + timedelta(seconds=float(ev["end"])),
                "Rack": ev["rack_name"],
                "Grupo": get_group(ev["node"]),
                "Tipo": ev["node"]
            })

        fig = px.timeline(
            rows,
            x_start="Inicio",
            x_end="Fin",
            y="Rack",
            color="Grupo",
            pattern_shape="Tipo"
        )

        fig.update_yaxes(autorange="reversed")

        fig.update_layout(
            title="Gantt por Grupo y Nodo",
            legend_title="Grupo / Nodo",
            bargap=0.2,
            # template="plotly_white",
            height=450
        )

        fig.show()

    def plot_rack_completions(self, show=False):
        """
        """

        finish_times = [r["route_cost"] for r in self.data.sol_rack_route_selected]
        finish_times.sort()
        times = finish_times
        completed = list(range(1, len(times) + 1))

        df = pd.DataFrame({
            "time": times,
            "completed_racks": completed
        })

        # Plot
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df["time"],
            y=df["completed_racks"],
            mode="lines",
            line=dict(shape="hv", width=3),
            name="Completed racks"
        ))

        # Layout
        fig.update_layout(
            title="Rack completions over time",
            template="plotly_white",
            xaxis_title="Time",
            yaxis_title="Completed racks",
            height=500,
            width=1000
        )

        if show:
            fig.show()
        else:
            return fig, df
