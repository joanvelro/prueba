# Roche Cobas Routing 

# Project structure
```
roche-cobas-routing/
├── .build
├── docs
├── noteboks
├── scripts
├── src
│   └── cobas
│          └── routing   
│                └── analyzer  
│                └── checker  
│                └── context  
│                └── factory
│                └── model
│                └── plotting
│                └── contants.py
│                └── utils.py
│ 
│  
├── test
│   ├── data                                                  
│   └── test_data.py
│  
├── mkdocs.yml
├── Dockerfile
├── pyproject.toml
├── uv.lock
└── README.md                                 # This file
```


-----------------------------------------------------------

* Prune Memory Docker

```
docker system prune -a --volumes
```

````
docker ps | grep 8501
docker ps
docker stop <id>
sudo lsof -i :8501
````

# Launch with bat

```
C:\CobasRouting\
    run_cobas_windows.bat
    pyproject.toml
    src\
        cobas\
            routing\
                main_bat.py
                factory\
                model\
                frontend\
                    app_solution.py
    data\
        inputfile.xlsx     ← (tu Excel de entrada)
```

Download python
```
python version
```
Install uv

```powershell
winget install --id AstralSoftware.UV -e --source winget
uv --version
uv sync
```
Activate env
```
.\.venv\Scripts\activate
```

Launch manually
```
python src\cobas\routing\main_bat.py --ui
```
(C) Capgemini Engineering Spain - Hybrid Intelligence | 2026