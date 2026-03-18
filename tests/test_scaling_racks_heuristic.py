import time
import logging

import pandas as pd
from cobas.routing.context.model_data import ModelData
from cobas.routing.model.engines.heuristic_algorithm import HeuristicSimulator
from tests.scenario_generator import ScenariosGenerator

logger = logging.getLogger(__name__)


def build_model_data():
    md = ModelData()
    md.racks = []
    md.nodes = []
    md.nodes_analyzer = []
    md.nodes_buffer = []
    md.nodes_origin = []
    md.nodes_turntable = []
    return md

def build_scenario(scenario, md, n_origins, n_analyzers, n_turntables, n_buffers=0,
                   levels=0, draw_layout=False):
    scenario.generate_nodes(model_data=md, n_nodes=n_origins, node_type="origin")
    scenario.generate_nodes(md, n_analyzers, "analyzer")
    scenario.generate_nodes(md, n_turntables, "turntable")
    scenario.generate_nodes(md, n_buffers, "buffer")
    if levels > 0:
        scenario.generate_lineal_layout(md, levels)
    else:
        scenario.generate_layout(md)
    if draw_layout:
        scenario.draw_layout(md.layout)

class TestScaling:

    def test_lineal_layout(self):
        md = build_model_data()

        n_origins = 4
        n_analyzers = 7
        n_buffers = 7
        levels = 2
        n_turntables = levels * (n_origins + n_analyzers + n_buffers)
        scenario = ScenariosGenerator()
        build_scenario(scenario, md, n_origins, n_analyzers, n_turntables, n_buffers, levels=levels)
        # scenario.draw_layout(md.layout, layout="levels")

        time_execution = {}
        for n_racks in [100, 200, 500, 1000, 2000]:
            logger.info(f"Num racks {n_racks}")
            for n_checkpoints in range(2, n_analyzers + 1):
                logger.info(f"Num checkpoints {n_checkpoints}")
                scenario.generate_racks(model_data=md, n_racks=n_racks, n_checkpoints=n_checkpoints, rack_equal=False)
                start = time.time()
                sim = HeuristicSimulator(data=md, debug=False)
                sim.run()
                sim.build_solution()
                end = time.time()
                time_execution[f"scenario1|{n_racks}|{n_checkpoints}"] = round(end - start, 3)  # seconds

        df = pd.DataFrame(list(time_execution.items()), columns=["scenario", "time"])
        df[['name', 'racks', 'checkpoints']] = df['scenario'].str.split('|', expand=True)
        df['racks'] = df['racks'].astype(int)
        df['checkpoints'] = df['checkpoints'].astype(int)
        df.to_csv("times_scenarios_analysis/scenario1_.csv", index=False)
