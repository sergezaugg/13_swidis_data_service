# --------------------
# Author : Serge Zaugg
# Description : Main streamlit entry point
# --------------------

import os
from pathlib import Path

from swidis_dataprep import run_job


DURL = os.getenv("DURL", "https://api.idd.bag.admin.ch/api/v1")
# env var where to write prep data
DATA_PATH = Path(os.getenv("DATA_PATH", "/data"))




if __name__ == "__main__":
    
    prep_data_li = run_job(DATA_PATH, DURL)




    # with open(output_dir / "metadata.json", "w", encoding="utf-8") as f:
    # json.dump(meta, f, indent=4, ensure_ascii=False)

    # df_weeks_all_concat.to_parquet(output_dir / "df_weeks_all.parquet", index=False)
    # df_months_all_concat.to_parquet(output_dir / "df_months_all.parquet", index=False)
    # df_years_all_concat.to_parquet(output_dir / "df_years_all.parquet", index=False)
    # df_months_recent.to_parquet(output_dir / "df_months_recent.parquet", index=False)
    # df_weeks_recent.to_parquet(output_dir / "df_months_weeks.parquet", index=False)