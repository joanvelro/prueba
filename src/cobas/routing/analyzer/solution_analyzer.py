from collections import defaultdict

from cobas.routing.context.model_data import ModelData


class SolutionAnalyzer:
    """

    """
    def __init__(self) -> None:
        self.model_data: ModelData = ModelData()

    def check_workflows(self, model_data, sol_rack_route_selected):
        turntables = model_data.nodes_turntable
        destinations = [n.node_name for n in model_data.nodes if n.node_type != 'BTT']
        # (start_of_segment, turntable, destination) -> set(next_nodes)
        exits = defaultdict(set)

        for sol in sol_rack_route_selected:
            path = sol["path"]
            # recorrer el path buscando destinos
            for i, node in enumerate(path):
                if node not in destinations:
                    continue
                destination = node
                # tramo = desde último destino (o inicio) hasta este
                start = 0
                for j in range(i - 1, -1, -1):
                    if path[j] in destinations:
                        start = j
                        break
                segment = path[start:i + 1]
                start_node = segment[0]  # origen del tramo
                # analizar turntables dentro del tramo
                for k in range(len(segment) - 1):
                    n = segment[k]
                    nxt = segment[k + 1]
                    if n in turntables:
                        exits[(start_node, n, destination)].add(nxt)

        # comprobar unicidad
        errors = {
            (start, n, d): list(nexts)
            for (start, n, d), nexts in exits.items()
            if len(nexts) > 1
        }

        assert not errors, (
                "Output unique exit violation by turntable and destination:\n"
                + "\n".join(
            f"Turntable {n}, Destination {d}: Exits {nexts}"
            for (n, d), nexts in errors.items()
        )
        )
