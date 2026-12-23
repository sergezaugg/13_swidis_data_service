# Docker data preparation service for swidis Apps

### Build image
```
docker build -t swidis-data-service:v0.0.0 .         
```

### Basic Usage
```
# create a dedicated docker volume
docker volume create swidis_data  

# simple trick to change ownership of existing Docker volume
docker run --rm -v swidis_data:/temp_path alpine chown -R 1000:1000 /temp_path

# Specify update interval in seconds with -e INTERVAL
docker run -d --name c1 -e INTERVAL=7200 -v swidis_data:/data swidis-data-service:v0.0.0     
docker logs -f c1 
```


### Change defaults
```
# FOPH API URL can be passes explicitely with -e DURL
docker run -d --name c2 -e DURL=https://api.idd.bag.admin.ch/api/v1 -v swidis_data:/data swidis-data-service:v0.0.0  
docker logs -f c2 

# Data dir inside container can be set with -e DATA_PATH (default is "/data")
docker run -d --name c3 -e DATA_PATH=/data_b -v swidis_data:/data_b swidis-data-service:v0.0.0  
docker logs -f c3 
```


# Misc - Dev
```
# cmd 
set DURL=https://api.idd.bag.admin.ch/api/v1
echo %DURL%

set DATA_PATH=data23
echo %DATA_PATH%

# direct script run 
python -m src.run_preprocessing

```

### License
[MIT © 2026 Serge Zaugg](LICENSE)

