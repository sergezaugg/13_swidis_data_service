#---------------
# Author: Serge Zaugg
# Descript: Docker wrapper around swidis_dataprep
# cmd
# set INTERVAL=21600
# set INTERVAL=10
# echo %INTERVAL%
# python docker/run_preprocessing.py
#---------------

import os
import time
import logging
from pathlib import Path
from datetime import datetime, timezone
import json

# take from source
from swidis_dataprep import prepare_swidis_data

# Configuration
DATA_DIR = Path("/data")
# env var for re-download intervall
INTERVAL = max(int(os.getenv("INTERVAL", 12 * 60 * 60)), 60*30) # with default and safeguard
# env var json params
PAR_PATH = Path(os.getenv("PAR_PATH", "docker/par_default.yaml"))
# env var to pass Data URL
DURL = os.getenv("DURL", "https://api.idd.bag.admin.ch/api/v1")

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s",)
logger = logging.getLogger(__name__)

def run_job():
    logger.info("Starting FluNet preprocessing")

    # download and pre-process 
    prep_data_li = prepare_swidis_data(path_params = PAR_PATH, url_data_api = DURL)

    # save to disk 
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    DATA_PATH = Path(DATA_DIR, "swidis_data" + timestamp )
    DATA_PATH.mkdir(parents=True, exist_ok=True)

    with open(DATA_PATH / "params.json", "w", encoding="utf-8") as f:
        json.dump(prep_data_li['params'], f, indent=4, ensure_ascii=False)

    with open(DATA_PATH / "downl.json", "w", encoding="utf-8") as f:
        json.dump(prep_data_li['downl'], f, indent=4, ensure_ascii=False)

    # Save as Parquet files
    for name, df in prep_data_li['data'].items():
        print(name)
        print(df.shape)
        df.to_parquet(DATA_PATH / f"{name}.parquet", index=False)

    logger.info("Preprocessing completed successfully")

if __name__ == "__main__":
    while True:
        try:
            run_job()
        except Exception:
            logger.exception("Preprocessing failed")
        logger.info(f"Next execution in {INTERVAL} seconds")
        logger.info(f"Data URL: {DURL}")
        time.sleep(INTERVAL)
        