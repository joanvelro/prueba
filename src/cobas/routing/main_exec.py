import sys
import os
import argparse
import logging
import glob

from cobas.routing.factory.data_factory import DataFactory
from cobas.routing.factory.response_factory import ResponseFactory
from cobas.routing.model.engines.heuristic_algorithm import HeuristicSimulator

logger = logging.getLogger("Cobas Routing")
logging.basicConfig(level=logging.INFO)


def get_base_path():
    """
    Devuelve el directorio base tanto si se ejecuta como script normal
    como si está congelado en un ejecutable (.exe).
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_data_dir(base_path):
    """Devuelve la ruta a la carpeta data/ junto al ejecutable."""
    return os.path.join(base_path, "data")


def find_single_excel(data_dir):
    excel_files = glob.glob(os.path.join(data_dir, "*.xlsx"))

    if len(excel_files) == 0:
        raise FileNotFoundError(f"No .xlsx files found in {data_dir}")

    if len(excel_files) > 1:
        raise RuntimeError(
            f"Multiple Excel files found in {data_dir}. Expected only one: {excel_files}"
        )

    return excel_files[0]


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Cobas Routing Algorithm Initialization...")
    parser.add_argument(
        "--input",
        type=str,
        required=False,
        help="Excel file with input data for routing",
    )
    args = parser.parse_args()

    base_path = get_base_path()
    data_dir = get_data_dir(base_path)

    # 1️⃣ Selección del archivo de entrada
    if args.input:
        excel_path = args.input
    else:
        excel_path = find_single_excel(data_dir)

    logger.info(f"Executing routing for file: {excel_path}")

    # 2️⃣ Crear modelo
    model_data = DataFactory.create_from_excel_file(request_data_path=excel_path)

    # 3️⃣ Ejecutar algoritmo
    sim = HeuristicSimulator(data=model_data, debug=False)
    sim.run()
    sim.build_solution()

    # 4️⃣ Guardar archivo de salida en /data
    input_filename = os.path.basename(excel_path)
    output_filename = f"response_algorithm_{input_filename}"
    output_path = os.path.join(data_dir, output_filename)

    logger.info(f"Exporting routing response to: {output_path}")

    response = ResponseFactory.create(model_data)
    response.export_to_excel(output_file=output_path)

    logger.info("Routing completed successfully!")