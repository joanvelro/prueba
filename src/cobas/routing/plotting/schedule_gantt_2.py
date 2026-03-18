"""
Gantt/schedule horizontal para un circuito de transporte (cintas + mesas),
con 5 racks y trayecto de ida y vuelta. El tiempo está en el eje X (horizontal).

Incluye leyenda de colores explícita:
 - Rojo  = Cinta 1
 - Verde = Cinta 2
 - Naranja = Cinta 3
 - Azul  = Mesa 1
 - Morado = Mesa 2
"""

from typing import List, Tuple, Dict
import plotly.graph_objects as go

# -----------------------------
# Parámetros principales
# -----------------------------
RACKS = [f"Rack {i}" for i in range(1, 6)]
START_OFFSET_BETWEEN_RACKS = 2.0  # separación de arranque entre racks (s)

# Definición del circuito (ida y vuelta)
ida: List[Tuple[str, float]] = [
    ("Cinta 1", 3.0),
    ("Mesa 1", 2.0),
    ("Cinta 2", 4.0),
    ("Mesa 2", 2.0),
    ("Cinta 3", 3.0),
]
vuelta: List[Tuple[str, float]] = [
    ("Cinta 3", 3.0),
    ("Mesa 2", 2.0),
    ("Cinta 2", 4.0),
    ("Mesa 1", 2.0),
    ("Cinta 1", 3.0),
]

# Colores: rojo Cinta 1, verde Cinta 2, azul Mesa 1; extras para el resto
COLORS: Dict[str, str] = {
    "Cinta 1": "#E74C3C",  # rojo
    "Cinta 2": "#2ECC71",  # verde
    "Cinta 3": "#F39C12",  # naranja
    "Mesa 1": "#3498DB",   # azul
    "Mesa 2": "#9B59B6",   # morado
}

# -----------------------------
# Construcción de datos
# -----------------------------
# Estructura por elemento (trazas separadas por tipo de recurso: Cinta/Mesa)
traces_data = {el: {"dur": [], "rack": [], "start": [], "end": [], "sentido": []} for el in COLORS}

# offset de arranque por rack
start_offsets = {r: i * START_OFFSET_BETWEEN_RACKS for i, r in enumerate(RACKS)}

for r in RACKS:
    t = start_offsets[r]
    # Ida
    for el, dur in ida:
        traces_data[el]["dur"].append(dur)
        traces_data[el]["rack"].append(r)
        traces_data[el]["start"].append(t)
        traces_data[el]["end"].append(t + dur)
        traces_data[el]["sentido"].append("Ida")
        t += dur
    # Vuelta
    for el, dur in vuelta:
        traces_data[el]["dur"].append(dur)
        traces_data[el]["rack"].append(r)
        traces_data[el]["start"].append(t)
        traces_data[el]["end"].append(t + dur)
        traces_data[el]["sentido"].append("Vuelta")
        t += dur

# -----------------------------
# Figura: barras horizontales (tiempo en X)
# -----------------------------
fig = go.Figure()

for el, data in traces_data.items():
    fig.add_trace(go.Bar(
        name=el,                # NO sale en la leyenda (showlegend=False)
        showlegend=False,
        orientation="h",
        y=data["rack"],
        x=data["dur"],          # duración
        base=data["start"],     # inicio
        marker_color=COLORS[el],
        customdata=list(zip(data["end"], data["sentido"])),
        hovertemplate=(
            "Rack: %{y}<br>"
            f"Elemento: {el}<br>"
            "Sentido: %{customdata[1]}<br>"
            "Inicio: %{base:.1f} s<br>"
            "Duración: %{x:.1f} s<br>"
            "Fin: %{customdata[0]:.1f} s<extra></extra>"
        ),
    ))

# -----------------------------
# Leyenda de colores (manual)
# -----------------------------
for el, color in COLORS.items():
    fig.add_trace(go.Scatter(
        x=[None], y=[None],                       # no se dibuja en el plano
        mode='markers',
        marker=dict(size=14, color=color, symbol="square"),
        name=el,                                  # aparece en la leyenda
        showlegend=True,
        hoverinfo='skip'
    ))

# -----------------------------
# Layout
# -----------------------------
fig.update_layout(
    barmode="overlay",
    bargap=0.2,
    xaxis_title="Tiempo (s)",
    yaxis_title="Rack",
    title="Circuito de transporte: ida y vuelta (5 racks) — Schedule horizontal",
    legend=dict(orientation="h", y=-0.15),
    margin=dict(l=100, r=30, t=40, b=80),
)

# Mostrar Rack 5 arriba → Rack 1 abajo (opcional)
fig.update_yaxes(categoryorder="array", categoryarray=RACKS[::-1])

fig.show()