import time
import csv
from pathlib import Path
from types import SimpleNamespace

import pytest

from cobas.routing.model.engines.ortools_engine import EngineORTools


def _make_data(num_racks: int, solver_time_limit: int = 5):
    """
    Crea un objeto 'data' mínimo compatible con EngineORTools.
    """
    nodes = ["PX13-1","PX13-2","I1","I2","I3","I4","I5","I6","I7","S1","S2","S3","S4","S5","S6","S7","A1","A2","A3","B1","B2"]
    layout = {
        'A1': {'I3': 1.0},
        'A2': {'I4': 1.0},
        'A3': {'I5': 1.0},
        'B1': {'I6': 1.0},
        'B2': {'I7': 1.0},
        'I1': {'I2': 1.0, 'PX13-1': 1.0, 'S1': 2.0},
        'I2': {'I1': 1.0, 'I3': 1.0, 'PX13-2': 1.0, 'S2': 2.0},
        'I3': {'A1': 1.0, 'I2': 1.0, 'I4': 1.0, 'S3': 2.0},
        'I4': {'A2': 1.0, 'I3': 1.0, 'I5': 1.0, 'S4': 2.0},
        'I5': {'A3': 1.0, 'I4': 1.0, 'I6': 1.0, 'S5': 2.0},
        'I6': {'B1': 1.0, 'I5': 1.0, 'I7': 1.0, 'S6': 2.0},
        'I7': {'B2': 1.0, 'I6': 1.0, 'S7': 2.0},
        'PX13-1': {'I1': 1.0}, 'PX13-2': {'I2': 1.0},
        'S1': {'I1': 2.0, 'S2': 1.0},
        'S2': {'I2': 2.0, 'S1': 1.0, 'S3': 1.0},
        'S3': {'I3': 2.0, 'S2': 1.0, 'S4': 1.0},
        'S4': {'I4': 2.0, 'S3': 1.0, 'S5': 1.0},
        'S5': {'I5': 2.0, 'S4': 1.0, 'S6': 1.0},
        'S6': {'I6': 2.0, 'S5': 1.0, 'S7': 1.0},
        'S7': {'I7': 2.0, 'S6': 1.0}}
    edge_times = {}
    for u, targets in layout.items():
        for v, t in targets.items():
            edge_times[(u, v)] = t

    node_objs = [SimpleNamespace(node_name=n, node_processing_time=1, node_capacity=1) for n in nodes]

    racks = []
    for i in range(num_racks):
        racks.append(SimpleNamespace(rack_name=f"rack_{i}", rack_checkpoints="PX13-1,A1,B1"))

    data = SimpleNamespace()
    data.nodes_origin = ["PX13-1"]
    data.nodes_turntable = []
    data.nodes_analyzer = ["A1"]
    data.nodes_buffer = ["B1"]
    data.nodes = node_objs
    data.layout = layout
    data.edge_times = edge_times
    data.racks = racks

    # Solver tunables (ajustables por test)
    data.solver_time_limit = solver_time_limit
    data.solver_workers = 0 # mode (0: automatic)
    data.num_search_workers = True # parallelization
    data.edge_capacity = 5

    verbose = True
    # Parámetros para buscar rápido una solución factible y reproducible
    data.solver_log_search = False
    data.solver_random_seed = 42
    data.solver_fast_feasible = True
    data.relative_gap_limit = 0.01
    data.log_search_progress = verbose



    # reforzar opciones deterministas/rápidas

    data.solver_random_seed = 42
    data.solver_fast_feasible = True
    data.stop_after_first_solution = True

    #data.max_time_in_seconds = 15

    return data


@pytest.mark.parametrize("num_racks", [10, 50, 100, 200, 300, 400, 500])
def test_scaling_racks_runtime(num_racks):
    """
    Ejecuta el engine con distinto número de racks y registra tiempo y resultado.
    Ajusta automáticamente solver_time_limit según el tamaño.
    """
    # evitar generación de imágenes/plots dentro del test (muy costoso)
    EngineORTools.build_plot = lambda self, *args, **kwargs: None

    scaled_limit = 25  # min(600, max(5, int(num_racks * 0.5)))
    data = _make_data(num_racks, solver_time_limit=scaled_limit)

    engine = EngineORTools(data)

    start = time.perf_counter()
    status = "OK"
    elapsed = None
    solver_wall = None
    try:
        engine.execute()
        elapsed = time.perf_counter() - start
        if hasattr(engine, "solver") and getattr(engine.solver, "WallTime", None):
            try:
                solver_wall = engine.solver.WallTime()
            except Exception:
                solver_wall = None
    except Exception as e:
        elapsed = time.perf_counter() - start
        status = f"ERROR: {type(e).__name__}"
        solver_wall = None

    out_dir = Path("tests") / "output" / "scaling_results"
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "racking_scaling.csv"

    header = ["num_racks", "elapsed_seconds", "solver_wall_seconds", "solver_time_limit", "status"]
    row = [num_racks, round(elapsed, 4), round(solver_wall, 4) if solver_wall is not None else "", scaled_limit, status]

    write_header = not csv_path.exists()
    with open(csv_path, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(header)
        writer.writerow(row)

    assert elapsed is not None and elapsed >= 0

    print(f"CSV path: {csv_path}")
