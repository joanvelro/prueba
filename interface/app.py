import time
from pathlib import Path

import networkx as nx
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from cobas.routing.context.model_data import ModelData
from cobas.routing.factory.data_factory import DataFactory
from cobas.routing.model.engines.heuristic_algorithm import HeuristicSimulator
from cobas.routing.plotting.visualize import Visualize


st.set_page_config(page_title="Cobas Routing", page_icon=":desktop_computer:", layout="wide")

IMAGE_UPPER_LEFT = "images/Roche-Logo.jpg"
BASE_PATH = Path(__file__).parent
st.sidebar.image(BASE_PATH / IMAGE_UPPER_LEFT)
st.sidebar.title("Cobas Ultra Dual")
st.sidebar.caption("Developed by Capgemini Engineering 2026")
st.subheader("Routing")

demo_selection = st.sidebar.selectbox(label='Demos',
                     options=['Demo 1', 'Demo 2', 'Example1', 'Example2', 'Example3'])

run = st.sidebar.button(label='Execute Routing')

st.sidebar.subheader("Settings")
st.sidebar.caption("Time step resolution: 1")
st.sidebar.caption("Transition Time BTT: 1")
st.sidebar.caption("Transition Time BC: 1")
st.sidebar.caption("Transition Time BRT: 1")
st.sidebar.caption("Processing time (Analyzer): 5")


visualize = Visualize(data=ModelData())


filename = 'input_data_2PX13_5SWA_1BUFFER.xlsx' #default

if demo_selection == 'Demo 2':
    st.subheader("""Demo 2: 2PX13 5SWA 1BUFFER""")
    st.caption("Execution Time: TBD")
    st.caption("Total Routing Time: TBD")
    st.caption("Max throughput: TBD (racks/hour)")
    st.caption("No. Racks: TBD")
    st.caption("No. BTTs: TBD")
    st.caption("No. Workflows: TBD")

    filename = 'input_data_2PX13_5SWA_1BUFFER.xlsx'

    pos = {}
    for i, n in enumerate(["PX13_2", "Analyzer_1", "Buffer_1", "Analyzer_2"]):
        pos[n] = (i, 0)
    for i, n in enumerate(["BTT3", "BTT6", "BTT9", "BTT12"]):
        pos[n] = (i, 1)
    for i, n in enumerate(["BTT2", "BTT5", "BTT8", "BTT11"]):
        pos[n] = (i, 2)
    for i, n in enumerate(["BTT1", "BTT4", "BTT7", "BTT10"]):
        pos[n] = (i, 3)
    for i, n in enumerate(["PX13_1", "Analyzer_3", "Analyzer_4", "Analyzer_5"]):
        pos[n] = (i, 4)


if demo_selection == 'Demo 1':
    st.subheader("""Demo 1: 3PX13 2SWA""")
    st.caption("Execution Time: TBD")
    st.caption("Total Routing Time: TBD")
    st.caption("Max throughput: TBD (racks/hour)")
    st.caption("No. Racks: TBD")
    st.caption("No. BTTs: TBD")
    st.caption("No. Workflows: TBD")

    filename = 'input_data_3PX13_2SWA.xlsx'

    pos = {}
    for i, n in enumerate(["BTT-7","BTT-5","BTT-4","SWA-1"]):
        pos[n] = (i+1, 0)
    for i, n in enumerate(["BTT-6","BTT-3","BTT-1", "BTT-2","SWA-2"]):
        pos[n] = (i, 1)
    for i, n in enumerate(["PX13-3","PX13-2","PX13-1"]):
        pos[n] = (i, 2)

if demo_selection == 'Example1':
    st.subheader("""Example1""")
    # st.caption("Execution Time: TBD")
    # st.caption("Total Routing Time: TBD")
    # st.caption("Max throughput: TBD (racks/hour)")
    # st.caption("No. Racks: TBD")
    # st.caption("No. BTTs: TBD")
    # st.caption("No. Workflows: TBD")

    filename = 'outputFile_example1.xlsx'

    pos = {}
    for i, n in enumerate(["PX13_1.2", "PX13_1.1", "SWA3", "SWA4", "SWA5"]):
        pos[n] = (i - 1, 0)
    for i, n in enumerate(["BTT13", "BTT1", "BTT4", "BTT7", "BTT10"]):
        pos[n] = (i - 1, 1)
    for i, n in enumerate(["BTT2", "BTT5", "BTT8", "BTT11"]):
        pos[n] = (i, 2)
    for i, n in enumerate(["BTT3", "BTT6", "BTT9", "BTT12"]):
        pos[n] = (i, 3)
    for i, n in enumerate(["FRI", "SWA1", "BUF", "SWA2"]):
        pos[n] = (i, 4)

if demo_selection == 'Example2':
    st.subheader("""Example2""")
    # st.caption("Execution Time: TBD")
    # st.caption("Total Routing Time: TBD")
    # st.caption("Max throughput: TBD (racks/hour)")
    # st.caption("No. Racks: TBD")
    # st.caption("No. BTTs: TBD")
    # st.caption("No. Workflows: TBD")

    filename = 'outputFile_example2.xlsx'

    pos = {}
    for i, n in enumerate(
            ['PX13_1.2', 'PX13_1.1', 'PX13_2.2', 'PX13_2.1', 'BUF1', 'BUF2', 'BUF3', 'FRI1', 'FRI2', 'FRI3', 'SWA1',
             'SWA2', 'SWA3', 'SWA4', 'SWA5']):
        pos[n] = (i, 0)
    for i, n in enumerate(
            ['BTT1', 'BTT2', 'BTT3', 'BTT4', 'BTT5', 'BTT6', 'BTT7', 'BTT8', 'BTT9', 'BTT10', 'BTT11', 'BTT12', 'BTT13',
             'BTT14', 'BTT15']):
        pos[n] = (i, 1)

if demo_selection == 'Example3':
    st.subheader("""Example3""")
    # st.caption("Execution Time: TBD")
    # st.caption("Total Routing Time: TBD")
    # st.caption("Max throughput: TBD (racks/hour)")
    # st.caption("No. Racks: TBD")
    # st.caption("No. BTTs: TBD")
    # st.caption("No. Workflows: TBD")

    filename = 'outputFile_example3.xlsx'

    pos = {}
    for i, n in enumerate(
            ['PX13_1.2', 'PX13_1.1', 'PX13_2.2', 'PX13_2.1', 'PX13_3.2', 'PX13_3.1', 'PX13_4.2', 'PX13_4.1', 'BUF1',
             'FRI1', 'FRI2', 'FRI3', 'FRI4', 'FRI5', 'FRI6', 'SWA1', 'SWA2', 'SWA3', 'SWA4', 'SWA5', 'SWA6', 'SWA7']):
        pos[n] = (i, 0)
    for i, n in enumerate(
            ['BTT7', 'BTT8', 'BTT11', 'BTT12', 'BTT14', 'BTT16', 'BTT18', 'BTT20', 'BTT22', 'BTT24', 'BTT26', 'BTT28',
             'BTT30', 'BTT32', 'BTT34', 'BTT36', 'BTT38', 'BTT40']):
        pos[n] = (i + 4, 1)
    for i, n in enumerate(
            ['BTT1', 'BTT2', 'BTT3', 'BTT4', 'BTT5', 'BTT6', 'BTT9', 'BTT10', 'BTT13', 'BTT15', 'BTT17', 'BTT19',
             'BTT21', 'BTT23', 'BTT25', 'BTT27', 'BTT29', 'BTT31', 'BTT33', 'BTT35', 'BTT37', 'BTT39']):
        pos[n] = (i, 2)


DATA_PATH = f'{BASE_PATH}/data/{filename}'

if run:

    df = pd.read_excel(DATA_PATH)
    model_data = DataFactory.create_from_excel_file(request_data_path=DATA_PATH)

    st.subheader("Layout")
    grafo = model_data.layout
    G = nx.Graph(grafo)
    # Posiciones automáticas
    # pos = nx.spring_layout(G, seed=42)

    nx.draw_networkx_nodes(G, pos, node_color="lightblue", node_size=900)
    nx.draw_networkx_edges(G, pos, alpha=0.3)
    nx.draw_networkx_labels(G, pos, font_size=9)

    # Dibujar el grafo
    fig, ax = plt.subplots(figsize=(12, 4))
    #pos = nx.spring_layout(G)
    nx.draw(G, pos, with_labels=True, node_color="lightblue", ax=ax)
    # Mostrar en Streamlit
    st.pyplot(fig, use_container_width=False)


    st.subheader("Data Racks")
    st.dataframe(pd.read_excel(DATA_PATH, sheet_name="Racks"))

    with st.spinner("Executing model..."):
        start = time.time()
        sim = HeuristicSimulator(data=model_data, debug=False)
        sim.run()
        sim.build_solution()
        end = time.time()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Execution Time (s)", f"{end - start:.2f}")
    col2.metric("Total Simulation Time (s)", f"{model_data.sol_objective_value:.2f}")
    col3.metric("Total Simulation Time (h)", f"{model_data.sol_objective_value / 3600:.2f}")
    col4.metric("Number of Racks", f"{len(model_data.racks)}")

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
