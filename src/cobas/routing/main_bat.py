import os
import glob
import logging
import socket
import time
import webbrowser
import subprocess

from cobas.routing.factory.data_factory import DataFactory
from cobas.routing.factory.response_factory import ResponseFactory
from cobas.routing.model.engines.heuristic_algorithm import HeuristicSimulator

logger = logging.getLogger("Cobas Routing")
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")


# ---------------------------------------------------------
# UTILIDADES DE RUTAS (Windows compatible)
# ---------------------------------------------------------

def get_base_path():
    """Directorio raíz desde donde se ejecuta el .bat / .py"""
    return os.getcwd()


def get_data_dir():
    """Directorio ./data relativo a donde se ejecuta el .bat"""
    data_dir = os.path.join(get_base_path(), "data")
    os.makedirs(data_dir, exist_ok=True)
    return data_dir


def find_single_excel(data_dir):
    """Busca exactamente un único .xlsx dentro de ./data"""
    files = glob.glob(os.path.join(data_dir, "*.xlsx"))
    if len(files) == 0:
        raise FileNotFoundError(f"No .xlsx found inside: {data_dir}")
    if len(files) > 1:
        raise RuntimeError(f"Multiple Excel files found: {files}")
    return files[0]


# ---------------------------------------------------------
# STREAMLIT – Windows compatible
# ---------------------------------------------------------

def is_port_free(port: int, host="127.0.0.1") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.4)
        return s.connect_ex((host, port)) != 0


def find_free_port(start=8501):
    """Busca el primer puerto disponible a partir de 8501"""
    port = start
    for _ in range(20):
        if is_port_free(port):
            return port
        port += 1
    raise RuntimeError("No free ports found for Streamlit")


def run_streamlit(app_path: str, data_dir: str, port: int | None, open_browser=True):
    """
    Lanza Streamlit desde Windows usando python -m streamlit.
    """
    env = os.environ.copy()
    env["COBAS_DATA_DIR"] = data_dir  # el frontend leerá esta ruta

    final_port = port or find_free_port()

    cmd = [
        "python",
        "-m", "streamlit",
        "run", app_path,
        "--server.address=0.0.0.0",
        f"--server.port={final_port}",
        "--server.headless=true",
        "--browser.gatherUsageStats=false",
    ]

    logger.info(f"Launching Streamlit at http://localhost:{final_port}")

    proc = subprocess.Popen(cmd, env=env)

    if open_browser:
        time.sleep(1.2)
        try:
            webbrowser.open(f"http://localhost:{final_port}")
        except Exception:
            pass

    return proc


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():
    data_dir = get_data_dir()

    # 1) Detectar Excel automáticamente
    excel_path = find_single_excel(data_dir)
    logger.info(f"Detected input Excel: {excel_path}")

    # 2) Ejecutar routing
    model_data = DataFactory.create_from_excel_file(excel_path)

    sim = HeuristicSimulator(data=model_data, debug=False)
    sim.run()
    sim.build_solution()

    # 3) Guardar salida
    input_name = os.path.basename(excel_path)
    output_file = os.path.join(data_dir, f"response_algorithm_{input_name}")

    logger.info(f"Exporting response to: {output_file}")
    response = ResponseFactory.create(model_data)
    response.export_to_excel(output_file=output_file)

    logger.info("Routing completed successfully!")

    # 4) Lanzar Streamlit (si el .bat lo pidió con --ui)
    # import argparse
    # parser = argparse.ArgumentParser()
    # parser.add_argument("--ui", action="store_true", help="Launch Streamlit UI")
    # parser.add_argument("--ui-port", type=int, default=None)
    # parser.add_argument("--ui-open", action="store_true", default=True)
    # args = parser.parse_args()
    #
    # if args.ui:
    #     app_path = os.path.join(get_base_path(), "src", "cobas", "routing", "frontend", "app_solution.py")
    #
    #     if not os.path.exists(app_path):
    #         raise FileNotFoundError(f"Streamlit app not found: {app_path}")
    #
    #     proc = run_streamlit(
    #         app_path=app_path,
    #         data_dir=data_dir,
    #         port=args.ui_port,
    #         open_browser=args.ui_open
    #     )
    #
    #     proc.wait()


if __name__ == "__main__":
    main()