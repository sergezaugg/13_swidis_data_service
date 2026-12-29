# Docker data preparation service for swidis Apps

- Downloads and provides data periodically via docker volume to several web-apps 

# Build image
```
docker build -f docker/Dockerfile -t swidis-preproc:0.0.0 .       
```

# Usage
```
docker volume create swidis_data         

# use def data download interval and parame 
docker run -d --name c1 -v swidis_data:/data swidis-preproc:0.0.0  
docker logs -f c1 

docker run -d --name c2 -v swidis_data:/data -e INTERVAL=1800 swidis-preproc:0.0.0  
docker logs -f c2 


```

### License
[MIT © 2026 Serge Zaugg](LICENSE)