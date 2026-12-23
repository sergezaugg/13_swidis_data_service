# --------------------
# Author : Serge Zaugg
# Description : Main streamlit entry point

# set DURL=afbadfbasdfbdfb
# set DURL=https://api.idd.bag.admin.ch/api/v1
# echo %DURL%

# set DATA_PATH=data23
# echo %DATA_PATH%

# python -m src.run_preprocessing

# --------------------

import os
import pandas as pd
from pathlib import Path
from datetime import datetime
import json
import time
import logging

from src.utils_dataprep import (
    data_pre_select,
    data_select_chfl,
    data_select_months,
    data_select_only_all_groups,
    data_select_weeks,
    data_select_years,
    download_all_data,
    get_ma_based_trend,
    stack_dict_of_dfs,
)

#--------------------------------------
# prepare session 
# env var bag api
DURL = os.getenv("DURL","https://api.idd.bag.admin.ch/api/v1")
# env var where to write prep data
DATA_PATH = Path(os.getenv("DATA_PATH", "data")) # "/data"
# env var for re-download interval
INTERVAL = max(int(os.getenv("INTERVAL", 12 * 60 * 60)), 60*30) # with default and safeguard

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s",)
logger = logging.getLogger(__name__)


def run_job():
    logger.info("Starting Data preprocessing")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ref_date = pd.Timestamp.today().normalize()

    # Output directory
    output_dir = DATA_PATH / timestamp
    output_dir.mkdir(parents=True, exist_ok=True)

    # load static ressources 
    df_dis_abbr = pd.read_csv("resources/disease_abbrev.txt", sep=",")

    par = {
        # Landing page: recent data window
        "recent_days_monthly": 365 * 2,
        "recent_days_weekly": 30 * 6,
        # Trend computation: monthly
        "wsiz_med_m": 12,
        "wsiz_mea_m": 7,
        "n_extrap_m": 5,
        # Trend computation: weekly
        "wsiz_med_w": 7,
        "wsiz_mea_w": 5,
        "n_extrap_w": 3,
    }





    #--------------------------------------
    # prepare data  
    #--------------------------------------

    # download and perp once
    di_data, data_version, n_files, ts_downl, dl_status = (download_all_data(API_BASE_URL =  DURL))
    di_prep = data_pre_select(di_data)
    # extract pre-digested dfs
    di_prep_chfl = data_select_chfl(di_prep)

    # objects for the pages
    di_weeks = data_select_weeks(di_prep_chfl)
    di_weeks_all = data_select_only_all_groups(di_weeks)
    df_weeks_all_concat = stack_dict_of_dfs(
        di=di_weeks_all, ref_date=ref_date, df_abbr=df_dis_abbr
    )

    di_months = data_select_months(di_prep_chfl)
    di_months_all = data_select_only_all_groups(di_months)
    df_months_all_concat = stack_dict_of_dfs(
        di=di_months_all, ref_date=ref_date, df_abbr=df_dis_abbr
    )

    di_years = data_select_years(di_prep_chfl)
    di_years_all = data_select_only_all_groups(di_years)
    df_years_all_concat = stack_dict_of_dfs(
        di=di_years_all, ref_date=ref_date, df_abbr=df_dis_abbr
    )

    # get monthly trend via Robust median–mean smoother
    dfa = get_ma_based_trend(
        df=df_months_all_concat,
        outcome="value",
        wsiz_med=par["wsiz_med_m"],
        wsiz_mea=par["wsiz_mea_m"],
        n_extrap=par["n_extrap_m"],
    )
    dfb = get_ma_based_trend(
        df=df_months_all_concat,
        outcome="incValue",
        wsiz_med=par["wsiz_med_m"],
        wsiz_mea=par["wsiz_mea_m"],
        n_extrap=par["n_extrap_m"],
    )
    # merge smoother values into main df
    df_m_ma_wide = dfa.merge(dfb, how="inner", on=["disease", "date"])
    df_months_all_concat = df_months_all_concat.merge(
        df_m_ma_wide, how="inner", on=["disease", "date"]
    )

    # get weekly trend via Robust median–mean smoother
    dfa = get_ma_based_trend(
        df=df_weeks_all_concat,
        outcome="value",
        wsiz_med=par["wsiz_med_w"],
        wsiz_mea=par["wsiz_mea_w"],
        n_extrap=par["n_extrap_w"],
    )
    dfb = get_ma_based_trend(
        df=df_weeks_all_concat,
        outcome="incValue",
        wsiz_med=par["wsiz_med_w"],
        wsiz_mea=par["wsiz_mea_w"],
        n_extrap=par["n_extrap_w"],
    )

    # merge smoother values into main df
    df_w_ma_wide = dfa.merge(dfb, how="inner", on=["disease", "date"])
    df_weeks_all_concat = df_weeks_all_concat.merge(
        df_w_ma_wide, how="inner", on=["disease", "date"]
    )

    # filter past few years relative to today
    df_months_recent = df_months_all_concat.loc[
        df_months_all_concat["days_elapsed"] <= par["recent_days_monthly"]
    ]

    df_weeks_recent = df_weeks_all_concat.loc[
        df_weeks_all_concat["days_elapsed"] <= par["recent_days_weekly"]
    ]




    #--------------------------------------
    # write prepared data 
    #--------------------------------------

    meta = {
        "downl": {
            "snapshot_timestamp": timestamp,
            "data_version": data_version,
            "n_files": n_files,
            "ts_downl": ts_downl,
            "dl_status": dl_status,
        },
        "params": par,
    }

    with open(output_dir / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=4, ensure_ascii=False)

    df_weeks_all_concat.to_parquet(output_dir / "df_weeks_all.parquet",index=False)
    df_months_all_concat.to_parquet(output_dir / "df_months_all.parquet",index=False)
    df_years_all_concat.to_parquet(output_dir / "df_years_all.parquet",index=False)
    df_months_recent.to_parquet(output_dir / "df_months_recent.parquet",index=False)
    df_weeks_recent.to_parquet(output_dir / "df_months_weeks.parquet",index=False)

    logger.info("Preprocessing completed successfully")


if __name__ == "__main__":

    while True:
        try:
            run_job()
        except Exception:
            logger.exception("Preprocessing failed")
        logger.info(f"Next execution in {INTERVAL} seconds")
        # logger.info(f"Using parameter set {PAR}")
        logger.info(f"Data URL: {DURL}")
        time.sleep(INTERVAL)
        