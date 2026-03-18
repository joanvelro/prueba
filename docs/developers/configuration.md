# Configuration


## Download repository

In order to contribute as developer clone the repository of the {{site_name}} project in
the working directory.

```
git clone https://dev.azure.com/HybridIntelligence-Internal/OptHImus/_git/opthimus-routing-solver
```

--------------------------------------------------------------
## Configure python environment

First, create a new python environment and activate it.


```
cd <project_path>
```


or with venv:
```
<path_to_python_exe_version> -m venv ./.env/
/usr/local/bin/python3.11 -m venv ./.env/
```

or with virtualenv:
```
python -m virtualenv ./.env/ --python=<path_to_python_exe_version>
python -m virtualenv ./.env/ --python=/usr/local/bin/python3.11
```

where _<path_to_python_exe_version>_: 
 ```   windows
C:\Python311\python.exe
```

 ```  linux/ mac
/usr/local/bin/python3.10
/usr/local/bin/python3.11
```


activate it
```cmd 
./.env/Scripts/activate.bat
```

```powershell
./.env/Scripts/Activate.ps1 
```

``` linux
source ./.env/bin/activate
```

```
python -m pip install --upgrade pip
```

## Poetry configuration


Then, install poetry in your python environment through.

```pip install poetry```

For a specific version of poetry

```pip install poetry==1.6```

Finally, install the poetry from the _pyproject.toml_ file or from a _poetry.lock_ file (if exist)

```poetry install```

```
poetry install --no-root --no-interaction --no-ansi
```


Options:

* --without docs : to not install docs group dependencies
* --only docs : only install docs group dependencies
* --with dev: optional dependency group dev included
* --no-root: not install root package (library artifact)
* --no-interaction: no interaction with the installation
* --no-ansi: disable ANSI output


To update the environment to the latest version of the dependencies and to update the poetry.lock
file:

```poetry update```

Visit [Poetry](https://python-poetry.org/docs/cli) to get more info about package management.

Finally, add the environment to the jupyter notebook
```
conda install -c anaconda ipykernel
```
```
python -m ipykernel install --user --name=<env_name>
```


Remove kernel jupyter notebook

```
jupyter kernelspec list
jupyter kernelspec remove opthimus
jupyter kernelspec uninstall opthimus
```



----------------------------------------------------------------------------
## Auto-documentation management: mkdocs Tutorial

* To install MkDocs, run the following command from the command line:
```
pip install mkdocs
pip install mkdocs-material
pip install mkdocstrings
pip install mkdocs-jupyter
pip install mkdocs-markdownextradata-plugin
pip install mkdocs-simple-hooks
pip install mkdocstrings-python

pip install jupyter_contrib_nbextensions

```

* In case error: "notebook.base not found":
```
pip install --upgrade notebook==6.4.12
```

* Creating a new project
```
mkdocs new my-project
cd my-project
```

* Create the configuration file _mkdocs.yml_

* Create the folder _docs_ that will contain the markdown documentation source files 

* Start the server by running:
```
mkdocs serve
```

* Open up http://127.0.0.1:8000/ in your browser, and you'll see the default home page being displayed.

* Finally close the server (ctrl+c) and generate html document:
```
mkdocs build -d <path>
```



-------------------------------------------------------------------------------------------
#### Build Local Docker Container


1) Añadir los 2 ficheros a la carpeta principal del proyecto:
	- azure-pipeline-local.Dockerfile
	- docker-compose.yml
    - __main__.py en src.opthimus.proyecto
   
2) Abrir la terminal de pycharm en el proyecto que queremos ejecutar a traves de docker:

3) Crear contenedor ((solo 1a vez o si ha habido cambios en el fichero azure-pipeline-local.Dockerfile))
```
docker compose build 
```
4) Levantar docker:
```
docker compose up -d
```

5) Ejecutar (CAMBIAR EL FICHERO MAIN ,dentro de src.opthimus.proyecto) El fichero 

```
docker compose exec <docker_name> python -m opthimus.<lib_name> + añadir argumentos de main
```

```
docker compose exec <docker_name> python -m opthimus.<lib_name> -i 'instance.xlsx' --solver 'gurobi' -v true -o 'instance-response.xlsx'
```


ejemplos: 
```
docker compose exec logistic python -m opthimus.logistic -i 'instance.json' --solver 'gurobi' -v true -o 'response.xlsx'
```

```
docker compose exec ct3 python -m __main__.py
```


para parar docker: 
```
docker compose down
```

para debugear
```
import pdb
pdb.set_trace()
introduce "s" to continue
```


-----------------------------------------------------
### Configure python environment for jupyter notebook
```
conda activate <env_name>
python -m pip install ipykernel
python -m ipykernel install --user --name=<env_name> --display-name "Python env_name"

python -m pip install ipywidgets
python -m pip install emoji --upgrade
python -m pip install jupyter_contrib_nbextensions

jupyter contrib nbextension install --user

jupyter nbextension enable init_cell/main
jupyter nbextension enable toc2/main
jupyter nbextension enable table_beautifier/main
jupyter nbextension enable collapsible_headings/main
jupyter nbextension enable freeze/main

python -m pip install jupyter_nbextensions_configurator
jupyter nbextensions_configurator enable --sys-prefix
pip install -U kaleido
```



-----------------------------------------------------
### Configure environment with library as dependencies

```
conda create --name <lib_name> python=3.10
conda activate <lib_name> 
pip install artifacts-keyring
pip install -r requirements.txt --extra-index-url <artifact_url>
pip install <lib_name> --extra-index-url <artifact_url>
pip install --upgrade -r requirements.txt --extra-index-url <artifact_url>
```