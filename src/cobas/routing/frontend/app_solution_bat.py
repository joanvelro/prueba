import time
from pathlib import Path
import os
from typing import Union
import logging

import networkx as nx
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from cobas import get_data_path
from cobas.routing.context.model_data import ModelData
from cobas.routing.factory.data_factory import DataFactory
from cobas.routing.model.engines.heuristic_algorithm import HeuristicSimulator
from cobas.routing.plotting.visualize import Visualize

logger = logging.getLogger("Cobas Routing")
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

st.set_page_config(page_title="Cobas Routing", page_icon=":desktop_computer:", layout="wide")

IMAGE_UPPER_LEFT = "images/Roche-Logo.jpg"
BASE_PATH = Path(__file__).parent
st.sidebar.image(BASE_PATH / IMAGE_UPPER_LEFT)
st.sidebar.title("Routing Optimization Solution Viewer")
st.sidebar.caption("Developed by Capgemini Engineering 2026")



visualize = Visualize(data=ModelData())



st.title("Cobas Ultra Integrated Solutions - Dual Deployment")
st.divider()

model_data = None
pos = None



# DIRECTORIO DONDE EL DOCKER MONTA LOS EXCELS
#DATA_DIR = Path("data")
try:
    DATA_DIR = Path(get_data_path())
except Exception as err:
    print(err)

def get_latest_excel(prefix: str) -> Union[str, Path]:
    """
    Devuelve el Excel más reciente en /app/data cuyo nombre empieza por <prefix>.
    Por ejemplo:
      prefix="input_"  -> input_data_XXXX.xlsx
      prefix="response_" -> response_algorithm_XXXX.xlsx
    """
    files = list(DATA_DIR.glob(f"{prefix}*.xlsx"))

    if not files:
        logger.error(f"No excel files found in {DATA_DIR}")
        return None

    # Ordenar por fecha de modificación
    files.sort(key=lambda f: f.stat().st_mtime)
    return files[-1]


# Buscar INPUT y RESPONSE reales
file_name =  'input_data_3PX13_2SWA'

DATA_PATH_INPUT = get_latest_excel("input")
DATA_PATH_RESPONSE = get_latest_excel("response")


#DATA_PATH_RESPONSE = os.path.join(BASE_PATH, f"data/response_algorithm_{file_name}.xlsx")
#DATA_PATH_INPUT = os.path.join(BASE_PATH, f"data/{file_name}.xlsx")

if not os.path.exists(DATA_PATH_INPUT):
    st.error(f"❌ El archivo de salida no existe en la ruta {DATA_PATH_INPUT}")
else:
    model_data = DataFactory.create_from_excel_file(request_data_path=DATA_PATH_INPUT)

    st.subheader("Layout")
    st.caption('Below is indicated the graph that represent the transport system to be optimized:')
    grafo = model_data.layout
    G = nx.Graph(grafo)
    # Posiciones automáticas
    pos = nx.spring_layout(G, seed=42)

    nx.draw_networkx_nodes(G, pos, node_color="lightblue", node_size=900)
    nx.draw_networkx_edges(G, pos, alpha=0.3)
    nx.draw_networkx_labels(G, pos, font_size=9)

    # Dibujar el grafo
    fig, ax = plt.subplots(figsize=(12, 4))
    #pos = nx.spring_layout(G)
    nx.draw(G, pos, with_labels=True, node_color="lightblue", ax=ax)
    # Mostrar en Streamlit
    st.pyplot(fig, use_container_width=False)

    st.subheader("Racks Info")
    st.caption('Below is indicated the racks of samples to be routed in the previous transport layout')
    st.dataframe(pd.read_excel(DATA_PATH_INPUT, sheet_name="Racks"))

if not os.path.exists(DATA_PATH_RESPONSE) or model_data is None or pos is None:
    st.error(f"❌ El archivo de salida no existe en la ruta {DATA_PATH_RESPONSE}")
else:




    with st.spinner("Executing model..."):
        start = time.time()
        sim = HeuristicSimulator(data=model_data, debug=False)
        sim.run()
        sim.build_solution()
        end = time.time()

    st.subheader("Solution KPIs")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Execution Time (s)", f"{end - start:.2f}")
    col2.metric("Total Simulation Time (s)", f"{model_data.sol_objective_value:.2f}")
    col3.metric("Total Simulation Time (h)", f"{model_data.sol_objective_value / 3600:.2f}")
    col4.metric("Number of Racks", f"{len(model_data.racks)}")

    st.subheader("Solution Racks Routes")
    st.caption('Below is indicated the racks of samples to be routed in the previous transport layout')
    st.dataframe(pd.read_excel(DATA_PATH_RESPONSE, sheet_name="SolutionRacks"))


    st.subheader("Solution Routes")
    st.dataframe(pd.DataFrame(model_data.sol_rack_route_selected))

    st.subheader("Plots")

    visualize = Visualize(model_data)
    # fig1 = visualize.plot_routes_by_rack_interactive(pos=pos, show=False)
    # st.plotly_chart(fig1, use_container_width=True)

    # fig2 = visualize.plot_gantt_by_node(show=False)
    # st.plotly_chart(fig2, use_container_width=True)

    # heatmap racks_hour
    fig3, df3 = visualize.plot_node_heatmap(pos=pos, show=False, mode="racks_hour")
    st.plotly_chart(fig3, use_container_width=True)
    st.write("Racks per hour: the maximum number of racks processed by each node within any one-hour interval. "
             "This helps identify nodes that experience high peak throughput.")
    st.dataframe(df3)

    # heatmap node_congestion
    fig4, df4 = visualize.plot_node_heatmap(pos=pos, show=False, mode="node_congestion")
    st.plotly_chart(fig4, use_container_width=True)
    st.write("Node congestion: the average occupancy of each node over the total simulation time "
             "(i.e., how long racks spend at that node relative to the simulation duration). "
             "Higher values indicate nodes that tend to be busy or congested.")
    st.dataframe(df4)

    # plot_rack_completions
    fig5, df5 = visualize.plot_rack_completions(show=False)
    st.plotly_chart(fig5, use_container_width=True)
    # st.dataframe(df5)
