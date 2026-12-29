# --------------------
# Author : Serge Zaugg
# Description : sandbox
# pytest -v tests/test_prepare_swidis_data.py
# --------------------

import os
from pathlib import Path
import json

from swidis_dataprep import prepare_swidis_data

#----------------------
# direct usage 
# PAR_PATH = Path(os.getenv("PAR_PATH", "tests/par_default.yaml"))
# DURL = os.getenv("DURL", "https://api.idd.bag.admin.ch/api/v1")

PAR_PATH = Path(os.getenv("PAR_PATH", "tests/psdfbsdfbsdfbnsdfb.yaml"))
DURL = os.getenv("DURL", "https://api.ssssssssssasfbswtrbnswtrn")


prep_data_li = prepare_swidis_data(path_params = PAR_PATH, url_data_api = DURL)

prep_data_li.keys()
prep_data_li['params']
prep_data_li['downl']
prep_data_li['data'].keys()

#----------------------
# simulate docker process writing to volume 
DATA_PATH = Path(os.getenv("DATA_PATH", "/data"))

# Output directory
output_dir = DATA_PATH / "temp"
output_dir.mkdir(parents=True, exist_ok=True)

with open(output_dir / "params.json", "w", encoding="utf-8") as f:
    json.dump(prep_data_li['params'], f, indent=4, ensure_ascii=False)

with open(output_dir / "downl.json", "w", encoding="utf-8") as f:
    json.dump(prep_data_li['downl'], f, indent=4, ensure_ascii=False)

# Save as Parquet files
for name, df in prep_data_li['data'].items():
    print(name)
    print(df.shape)
    df.to_parquet(output_dir / f"{name}.parquet", index=False)






