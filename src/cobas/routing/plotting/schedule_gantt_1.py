from pathlib import Path
import json

# Definición del circuito (ida y vuelta)
ida = [
    ("Cinta 1", 3.0),
    ("Mesa 1", 2.0),
    ("Cinta 2", 4.0),
    ("Mesa 2", 2.0),
    ("Cinta 3", 3.0),
]
vuelta = [
    ("Cinta 3", 3.0),
    ("Mesa 2", 2.0),
    ("Cinta 2", 4.0),
    ("Mesa 1", 2.0),
    ("Cinta 1", 3.0),
]

# Colores: rojo Cinta 1, verde Cinta 2, azul Mesa 1; extras para el resto
colors = {
    "Cinta 1": "#E74C3C",  # rojo
    "Cinta 2": "#2ECC71",  # verde
    "Cinta 3": "#F39C12",  # naranja
    "Mesa 1": "#3498DB",   # azul
    "Mesa 2": "#9B59B6",   # morado
}

# 5 racks con arranque escalonado
racks = [f"Rack {i}" for i in range(1, 6)]
start_offsets = {r: (i-1) * 2.0 for i, r in enumerate(racks, start=1)}  # separación entre racks

# Datos por elemento (para traza de barras horizontales)
traces_data = {el: {"x": [], "y": [], "base": [], "end": [], "sentido": []} for el in colors}

for r in racks:
    t = start_offsets[r]
    # Ida
    for el, dur in ida:
        traces_data[el]["x"].append(dur)
        traces_data[el]["y"].append(r)
        traces_data[el]["base"].append(t)
        traces_data[el]["end"].append(t + dur)
        traces_data[el]["sentido"].append("Ida")
        t += dur
    # Vuelta
    for el, dur in vuelta:
        traces_data[el]["x"].append(dur)
        traces_data[el]["y"].append(r)
        traces_data[el]["base"].append(t)
        traces_data[el]["end"].append(t + dur)
        traces_data[el]["sentido"].append("Vuelta")
        t += dur

# Trazas para Plotly JS
trace_list = []
for el, data in traces_data.items():
    trace = {
        "type": "bar",
        "orientation": "h",
        "name": el,
        "x": data["x"],           # duración
        "y": data["y"],           # rack
        "base": data["base"],     # inicio
        "customdata": list(zip(data["end"], data["sentido"])),
        "marker": {"color": colors[el]},
        "hovertemplate": (
            "Rack: %{y}<br>Elemento: " + el +
            "<br>Sentido: %{customdata[1]}" +
            "<br>Inicio: %{base:.1f} s" +
            "<br>Duración: %{x:.1f} s" +
            "<br>Fin: %{customdata[0]:.1f} s<extra></extra>"
        ),
    }
    trace_list.append(trace)

category_order = racks[::-1]  # Rack 5 arriba → Rack 1 abajo

html_template = f"""
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Schedule Transporte (Gantt) - Plotly</title>
  <script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
  <style>
    html, body {{ height: 100%; margin: 0; }}
    #gantt {{ width: 100%; height: 100vh; }}
  </style>
</head>
<body>
  <div id="gantt"></div>
  <script>
    const traces = {json.dumps(trace_list)};
    const layout = {{
      barmode: 'overlay',
      bargap: 0.2,
      xaxis: {{ title: 'Tiempo (s)', zeroline: true, gridcolor: '#eee' }},
      yaxis: {{ title: 'Rack', categoryorder: 'array', categoryarray: {json.dumps(category_order)} }},
      legend: {{ orientation: 'h', y: -0.15 }},
      margin: {{ l: 100, r: 30, t: 40, b: 80 }},
      title: {{ text: 'Circuito de transporte: ida y vuelta (5 racks)', x: 0.02 }}
    }};
    Plotly.newPlot('gantt', traces, layout, {{responsive: true}});
  </script>
</body>
</html>
"""
Path("schedule_gantt.html").write_text(html_template, encoding="utf-8")