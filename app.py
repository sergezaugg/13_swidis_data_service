# --------------------
# Author : Serge Zaugg
# Description : Main streamlit entry point
# Run locally : streamlit run app.py
# --------------------

import pandas as pd
from pathlib import Path
from datetime import datetime
import json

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




# # how much days back to show on landing page
# recent_days_monthly = 365 * 2
# recent_days_weekly = 30 * 6

# # params for trend computation monthly
# wsiz_med_m = 12
# wsiz_mea_m = 7
# n_extrap_m = 5

# # params for trend computation weekly
# wsiz_med_w = 7
# wsiz_mea_w = 5
# n_extrap_w = 3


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






df_dis_abbr = pd.read_csv("resources/disease_abbrev.txt", sep=",")

# ------------------------------
# basic data preparation
ref_date = pd.Timestamp.today().normalize()


# download and perp once
di_data, data_version, n_files, ts_downl, dl_status = (download_all_data())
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

# ------------------------------
# advanced data preparation

# get monthly trend via Robust median–mean smoother
dfa = get_ma_based_trend(
    df=df_months_all_concat,
    outcome="value",
    wsiz_med=wsiz_med_m,
    wsiz_mea=wsiz_mea_m,
    n_extrap=n_extrap_m,
)
dfb = get_ma_based_trend(
    df=df_months_all_concat,
    outcome="incValue",
    wsiz_med=wsiz_med_m,
    wsiz_mea=wsiz_mea_m,
    n_extrap=n_extrap_m,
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
    wsiz_med=wsiz_med_w,
    wsiz_mea=wsiz_mea_w,
    n_extrap=n_extrap_w,
)
dfb = get_ma_based_trend(
    df=df_weeks_all_concat,
    outcome="incValue",
    wsiz_med=wsiz_med_w,
    wsiz_mea=wsiz_mea_w,
    n_extrap=n_extrap_w,
)
# merge smoother values into main df
df_w_ma_wide = dfa.merge(dfb, how="inner", on=["disease", "date"])
df_weeks_all_concat = df_weeks_all_concat.merge(
    df_w_ma_wide, how="inner", on=["disease", "date"]
)

# filter past few years relative to today
df_months_recent = df_months_all_concat.loc[
    df_months_all_concat["days_elapsed"] <= recent_days_monthly
]
df_weeks_recent = df_weeks_all_concat.loc[
    df_weeks_all_concat["days_elapsed"] <= recent_days_weekly
]





# Output directory
output_dir = Path("data")
output_dir.mkdir(parents=True, exist_ok=True)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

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

with open(output_dir / f"metadata_{timestamp}.json", "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=4, ensure_ascii=False)

df_weeks_all_concat.to_parquet(output_dir / f"df_weeks_all_{timestamp}.parquet",index=False)
df_months_all_concat.to_parquet(output_dir / f"df_months_all_{timestamp}.parquet",index=False)
df_years_all_concat.to_parquet(output_dir / f"df_years_all_{timestamp}.parquet",index=False)
df_months_recent.to_parquet(output_dir / f"df_months_recent_{timestamp}.parquet",index=False)
df_weeks_recent.to_parquet(output_dir / f"df_months_recent_{timestamp}.parquet",index=False)





# df_weeks_b = pd.read_parquet("data/df_weeks_all.parquet")
# df_months_b = pd.read_parquet("data/df_months_all.parquet")
# df_years_b = pd.read_parquet("data/df_years_all.parquet")

