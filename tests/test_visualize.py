
import unittest

import pandas as pd

from cobas.routing.context.model_data import ModelData
from cobas.routing.plotting.visualize import Visualize

class TestVisualize(unittest.TestCase):

    @classmethod
    def setUpClass(cls) -> None:
        super(TestVisualize, cls).setUpClass()

        # Definition and setting of the model data
        cls.visualize = Visualize(data=ModelData())

    # @unittest.skip("skip test")
    def test_ganttchart(self):
        # Datos de ejemplo
        df = pd.DataFrame({
            "Racks": ["R1", "R2", "R1", "R2", "R1", "R2"],
            "Inicio": pd.to_datetime([
                "2025-01-01",
                "2025-01-05",
                "2025-01-02",
                "2025-01-07",
                "2025-01-03",
                "2025-01-08"
            ]),
            "Fin": pd.to_datetime([
                "2025-01-04",
                "2025-01-10",
                "2025-01-06",
                "2025-01-12",
                "2025-01-07",
                "2025-01-14"
            ]),
            "Grupo": ["BTT",
                      "BTT",
                      "BC",
                      "BC",
                      "BRT",
                      "BRT"],
            "Tipo": ["1",
                     "2",
                     "3",
                     "2",
                     "1",
                     "3"]
        })

        self.visualize.plot_gantchart_1(df=df, show=True)
