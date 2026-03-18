# Check
```
docker buildx ls
```

# Build image
````
docker buildx build -t cobas-routing -f build_docker/Dockerfile .
````

# Execute
```
docker run -v $(pwd)/data/:/app/data cobas-routing:latest
docker run -v $(pwd)/data/:/app/data cobas-routing:latest --input "input_data_3PX13_2SWA.xlsx"
docker run -v $(pwd)/data/:/app/data cobas-routing:latest both
docker run -v $(pwd)/data/:/app/data cobas-routing:latest routing
docker run -v $(pwd)/data/:/app/data cobas-routing:latest streamlit
docker run -v $(pwd)/data/:/app/data --rm -p 8501:8501 cobas-routing:latest streamlit 
docker run -v $(pwd)/data/:/app/data --rm -p 8501:8501 cobas-routing:latest both 
``