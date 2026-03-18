import sys
import os
import argparse
import logging
import glob
import socket
import time
import subprocess
import webbrowser

from cobas.routing.factory.data_factory import DataFactory
from cobas.routing.factory.response_factory import ResponseFactory
from cobas.routing.model.engines.heuristic_algorithm import HeuristicSimulator

logger = logging.getLogger("Cobas Routing")
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")


# ----------------------------
# Paths helpers (soporta .exe)
# ----------------------------
def get_base_path():
    """
    Directorio base del ejecutable:
    - En .exe (PyInstaller): carpeta del ejecutable
    - En script normal: carpeta del archivo
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_data_dir(base_path):
    """Carpeta data junto al ejecutable/script."""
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


def resolve_streamlit_app_path(explicit_path: str | None = None) -> str:
    """
    Resuelve la ruta al app de Streamlit.
    - Si se pasa por argumento (--ui-app), se usa esa.
    - En .exe onefile: buscar dentro de sys._MEIPASS si se añadió como data.
    - En .exe onedir / script: buscar relativo al proyecto.
    """
    if explicit_path:
        if os.path.exists(explicit_path):
            return explicit_path
        raise FileNotFoundError(f"Streamlit app not found: {explicit_path}")

    candidates = []

    # Caso PyInstaller (onefile): ficheros metidos como data
    if hasattr(sys, "_MEIPASS"):
        # Ajusta si en tu .spec los datos se copian a otra subcarpeta
        candidates.append(os.path.join(sys._MEIPASS, "cobas", "routing", "frontend", "app_solution.py"))
        candidates.append(os.path.join(sys._MEIPASS, "frontend", "app_solution.py"))

    base = get_base_path()
    # Caso onedir o ejecución desde fuentes
    candidates.append(os.path.join(base, "src", "cobas", "routing", "frontend", "app_solution.py"))
    candidates.append(os.path.join(base, "cobas", "routing", "frontend", "app_solution.py"))
    candidates.append(os.path.join(base, "frontend", "app_solution.py"))

    for p in candidates:
        if os.path.exists(p):
            return p

    raise FileNotFoundError(
        "No pude localizar el Streamlit app_solution.py. "
        "Pásalo con --ui-app o incluye el archivo como 'data' en PyInstaller."
    )


# ----------------------------
# Red / puerto
# ----------------------------
def is_port_free(port: int, host: str = "0.0.0.0") -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        result = s.connect_ex((host, port))
        return result != 0


def find_free_port(start_port: int = 8501, max_tries: int = 20) -> int:
    port = start_port
    for _ in range(max_tries):
        if is_port_free(port):
            return port
        port += 1
    raise OSError(f"No free port found starting at {start_port}")


# ----------------------------
# Lanzar Streamlit
# ----------------------------
def run_streamlit_ui(app_path: str, data_dir: str, port: int | None, open_browser: bool):
    """
    Lanza Streamlit apuntando al app_path, inyectando la ruta de datos vía env.
    Usa 'python -m streamlit' para funcionar dentro de PyInstaller.
    """
    env = os.environ.copy()
    # Pasamos la carpeta de datos al frontend (ver nota en README/app)
    env["COBAS_DATA_DIR"] = data_dir

    final_port = port or find_free_port(8501)
    args = [
        sys.executable, "-m", "streamlit", "run", app_path,
        "--server.address=0.0.0.0",
        f"--server.port={final_port}",
        "--browser.gatherUsageStats=false",
        "--server.headless=true",  # evita prompts
    ]

    logger.info(f"Lanzando Streamlit: {app_path} en puerto {final_port}")
    # Popen para no bloquear este proceso (si quieres bloquear, usa run())
    proc = subprocess.Popen(args, env=env)

    # Da tiempo a arrancar y abre navegador si procede
    if open_browser:
        # Espera breve antes de abrir
        time.sleep(1.2)
        try:
            webbrowser.open_new(f"http://localhost:{final_port}")
        except Exception as e:
            logger.warning(f"No se pudo abrir el navegador automáticamente: {e}")

    return proc, final_port


# ----------------------------
# Main
# ----------------------------
def main():
    parser = argparse.ArgumentParser(description="Cobas Routing Algorithm Initialization…")
    parser.add_argument(
        "--input",
        type=str,
        required=False,
        help="Ruta del Excel de entrada. Si no se pasa, se toma el único .xlsx en ./data",
    )

    # UI flags
    ui_group = parser.add_mutually_exclusive_group()
    ui_group.add_argument("--ui", dest="ui", action="store_true", help="Lanza la interfaz de Streamlit al terminar.")
    ui_group.add_argument("--no-ui", dest="ui", action="store_false", help="No lanzar la interfaz.")
    parser.set_defaults(ui=True)

    parser.add_argument("--ui-port", type=int, default=None, help="Puerto para Streamlit (por defecto, busca libre desde 8501).")
    parser.add_argument("--ui-app", type=str, default=None, help="Ruta al app de Streamlit (app_solution.py).")
    parser.add_argument("--ui-open", dest="ui_open", action="store_true", help="Abrir navegador automáticamente.")
    parser.add_argument("--no-ui-open", dest="ui_open", action="store_false", help="No abrir navegador.")
    parser.set_defaults(ui_open=True)

    args = parser.parse_args()

    base_path = get_base_path()
    data_dir = get_data_dir(base_path)
    os.makedirs(data_dir, exist_ok=True)

    # 1) Seleccionar Excel de entrada
    if args.input:
        excel_path = args.input
    else:
        excel_path = find_single_excel(data_dir)

    logger.info(f"Executing routing for file: {excel_path}")

    # 2) Crear y ejecutar modelo
    model_data = DataFactory.create_from_excel_file(request_data_path=excel_path)
    sim = HeuristicSimulator(data=model_data, debug=False)
    sim.run()
    sim.build_solution()

    # 3) Guardar salida en ./data
    input_filename = os.path.basename(excel_path)
    output_filename = f"response_algorithm_{input_filename}"
    output_path = os.path.join(data_dir, output_filename)

    logger.info(f"Exporting routing response to: {output_path}")
    response = ResponseFactory.create(model_data)
    response.export_to_excel(output_file=output_path)

    logger.info("Routing completed successfully!")

    # 4) (Opcional) Lanzar Streamlit UI
    if args.ui:
        try:
            app_path = resolve_streamlit_app_path(args.ui_app)
        except FileNotFoundError as e:
            logger.error(str(e))
            logger.error("Ejemplo: --ui-app C:\\ruta\\a\\app_solution.py  (o añádelo como data en PyInstaller)")
            sys.exit(2)

        proc, final_port = run_streamlit_ui(
            app_path=app_path,
            data_dir=data_dir,
            port=args.ui_port,
            open_browser=args.ui_open,
        )
        logger.info(f"Streamlit levantado en http://localhost:{final_port}")
        # Mantener el proceso principal vivo mientras Streamlit corre
        try:
            proc.wait()
        except KeyboardInterrupt:
            logger.info("Cerrando Streamlit…")
            proc.terminate()


if __name__ == "__main__":
    main()
