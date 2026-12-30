# --------------------
# Author : Serge Zaugg
# Description : Data-analytic Functions (no plots and streamlit here)
# git fetch origin
# git merge origin/main -m "merge main into dev"
# --------------------

import io
from datetime import datetime

from importlib.resources import files

import numpy as np
import pandas as pd
import requests
import yaml

# ------------------------------
# basic data preparation

def i_do_nothin():
    print("i just check if vulture is working")


def download_all_data(API_BASE_URL):
    """Download all mandatory reported (oblig) disease datasets from the BAG API.
    If the download fails, falls back to a locally stored historical dataset.
    Returns:
        tuple: A tuple containing:
            - data_di (dict): Dictionary of pandas DataFrames, keyed by dataset filename.
            - data_version: API data version
            - n_files (int): Number of datasets available
            - ts (str): Download timestamp
            - data_source (str): whether API data or fallback data was used.
    """
    try:
        full_query_string = f"{API_BASE_URL}/data/version"
        r = requests.get(full_query_string, allow_redirects=True)
        data_version = r.json()["name"]

        full_query_string = f"{API_BASE_URL}/export/latest/files"
        r = requests.get(full_query_string, allow_redirects=True)
        data_file_list = r.json()

        data_file_list = [a for a in data_file_list if "oblig" in a]

        n_files = len(data_file_list)

        data_di = {}
        for li_index in range(len(data_file_list)):
            print(li_index)
            data_set_name = data_file_list[li_index]
            print(data_set_name)
            full_query_string = (
                f"{API_BASE_URL}/export/latest/" + data_set_name + "/csv"
            )
            r = requests.get(full_query_string, allow_redirects=True)
            raw_text = r.text
            df = pd.read_csv(io.StringIO(raw_text, newline="\n"), sep=",")
            print(df.shape)
            data_di[data_set_name] = df

        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        data_source = "✓ Successfully downloaded"

    except:
        data_di = []
        data_version = []
        n_files = []
        ts = []
        data_source = "⚠️ Data download failed"

    return data_di, data_version, n_files, ts, data_source


def convert_iso_date_to_datetime(s):
    """helper used in data_pre_select"""
    s = str(s)
    if "-M" in s:  # Monthly: 2013-M05
        return pd.to_datetime(s.replace("-M", "-") + "-01")
    elif "-W" in s:  # Weekly: 2013-W13
        return pd.to_datetime(f"{s[:4]}-W{s[-2:]}-1", format="%G-W%V-%u")
    elif s.isdigit() and len(s) == 4:  # Yearly: 2005
        return pd.Timestamp(f"{s}-01-01")
    else:
        return pd.NaT


def data_pre_select(df):
    """Pre-process disease datasets by selecting and cleaning relevant data.
    Subgroup information is removed here
    Args:
        df (dict): Dictionary of pandas DataFrames, keyed by dataset name.
    Returns:
        dict: Dictionary of pre-processed pandas DataFrames
    """
    for k in df.keys():
        if "agegroup" not in df[k].columns:
            df[k]["agegroup"] = "all"
        if "sex" not in df[k].columns:
            df[k]["sex"] = "all"
        if "type" not in df[k].columns:
            df[k]["type"] = "all"
        # keep only cases (no precomputed summaries)
        df[k] = df[k][df[k]["valueCategory"] == "cases"]
        # keep only relevant variables
        cols_to_drop = [
            "georegion_type",
            "agegroup_type",
            "valueYearCumSum",
            "valueMean3y",
            "trend",
            "prct",
            "inc14d",
            "incValueMean3m",
            "testResult",
            "testResult_type",
            "deltaValue",
            "deltaIncValue",
            "incValuePrctChange",
            "valueMean5y",
            "dataComplete",
        ]
        df[k] = df[k].drop(columns=cols_to_drop, errors="ignore")
        # drop rows if outcom is NA
        df[k] = df[k].dropna(subset=["value", "incValue"], how="all")
        # spec for years which are int already
        if df[k]["temporal"].dtype == "int64":
            df[k]["temporal"] = df[k]["temporal"].astype(str)
            df[k]["temporal"] = df[k]["temporal"].str[:4]
        # convert nasty csv-style-strings to date
        df[k]["date"] = df[k]["temporal"].apply(convert_iso_date_to_datetime)
    return df


def data_select_chfl(df):
    """Select data rows for Switzerland and Liechtenstein (CHFL).
    Args: df (dict): Dictionary of pandas DataFrames, keyed by dataset name.
    Returns: dict: Dictionary of filtered pandas DataFrames
    """
    for k in df.keys():
        df[k] = df[k][df[k]["georegion"] == "CHFL"]
        if len(df[k]) == 0:
            df[k] = df[k][df[k]["georegion"] == "CH"]  # # because of YELLOWFEVER_oblig
    return df


def data_select_years(x):
    """Select data rows with yearly data per-row.
    Args: df (dict): Dictionary of pandas DataFrames, keyed by dataset name.
    Returns: dict: Dictionary of filtered pandas DataFrames
    """
    df_year = {}
    for k in x.keys():
        df = x[k]
        df = df[df["temporal_type"] == "year"]
        if df.shape[0] > 0:
            df_year[k] = df
    return df_year


def data_select_months(x):
    """Select data rows with monthly data per-row.
    Args: df (dict): Dictionary of pandas DataFrames, keyed by dataset name.
    Returns: dict: Dictionary of filtered pandas DataFrames
    """
    df_month = {}
    for k in x.keys():
        df = x[k]
        df = df[df["temporal_type"] == "month"]
        if df.shape[0] > 0:
            df_month[k] = df
    return df_month


def data_select_weeks(x):
    """Select data rows with weekly data per-row.
    Args: df (dict): Dictionary of pandas DataFrames, keyed by dataset name.
    Returns: dict: Dictionary of filtered pandas DataFrames
    """
    df_iso_week = {}
    for k in x.keys():
        df = x[k]
        df = df[df["temporal_type"] == "iso_week"]
        if df.shape[0] > 0:
            df_iso_week[k] = df
    return df_iso_week


def data_select_only_all_groups(x):
    """
    Keeps rows where sex, agegroup and type are "all".
    Args: x (dict): Dictionary of pandas DataFrames, keyed by dataset name.
    Returns: dict: Dictionary of filtered pandas DataFrames
    """
    for k in x.keys():
        x[k] = x[k][x[k]["sex"] == "all"]
        x[k] = x[k][x[k]["agegroup"] == "all"]
        x[k] = x[k][x[k]["type"] == "all"]
    return x


def stack_dict_of_dfs(di, ref_date, df_abbr):
    """Stack disease datasets from a dict into a single DataFrame and add several derived variables.
    Args:
        di (dict): Dictionary of pandas DataFrames, keyed by disease name.
        ref_date (datetime): Reference date used to calculate elapsed days.
        df_abbr (df): df with "disease" (disease names) and "dis_abbrev" (short disease names)
    Returns:
        pd.DataFrame: Combined DataFrame with additional columns:
            - disease: Disease name derived from the dataset key.
            - dis_abbrev: Short disease name from disease_abbrev.txt.
            - year (int): Calendar year.
            - month (int): Calendar month.
            - week (int): ISO calendar week.
            - days_elapsed (int): Days elapsed since the reference date.
    """
    df = pd.concat([d.assign(disease=k) for k, d in di.items()], ignore_index=True)
    df["disease"] = df["disease"].str.removesuffix("_oblig")
    # merge-in desease short names
    df = df.merge(df_abbr, "left", on="disease")
    # add iso-week, month and year indicator
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["week"] = df["date"].dt.isocalendar().week
    # add days elapsed sice today (ref date)
    df["days_elapsed"] = (ref_date - df["date"]).dt.days
    # enforce sorting
    df = df.sort_values(
        [
            "disease",
            "temporal_type",
            "georegion",
            "agegroup",
            "sex",
            "date",
            "year",
            "week",
        ]
    )
    return df


# ------------------------------
# advanced data preparation

def extrapolate_trend_edges(s, n_edge=6):
    """Replace trend edges using linear extrapolation"""
    s = s.copy()
    y = s.to_numpy(dtype=float).copy()
    n = len(y)
    k = min(n_edge, n // 2)
    if k < 2:
        return s
    x = np.arange(n)
    # Fit lines to the interior, excluding edge regions
    slope_left, intercept_left = np.polyfit(x[k : 2 * k], y[k : 2 * k], 1)
    slope_right, intercept_right = np.polyfit(
        x[n - 2 * k : n - k], y[n - 2 * k : n - k], 1
    )
    # Extrapolate into the edge regions
    y[:k] = slope_left * x[:k] + intercept_left
    y[-k:] = slope_right * x[-k:] + intercept_right
    return pd.Series(y, index=s.index, name=s.name)


def get_ma_based_trend(df, outcome, wsiz_med, wsiz_mea, n_extrap):
    """moving-average/median-based estimation of mid-term trend"""
    # new df
    df = df[["disease", "date", outcome]]
    df = df.sort_values(["disease", "date"])
    var_name_ma = outcome + "_ma"
    var_name_res = outcome + "_residuals"
    # two-step moving trend (Robust median–mean smoother)
    df[var_name_ma] = df.groupby("disease")[outcome].transform(
        lambda s: s.rolling(
            wsiz_med, center=True, min_periods=int(wsiz_med / 2)
        ).median()
    )
    df[var_name_ma] = df.groupby("disease")[var_name_ma].transform(
        lambda s: s.rolling(wsiz_mea, center=True, min_periods=int(wsiz_mea / 2)).mean()
    )
    # NEW - extrapolate edges
    if n_extrap > 1:
        df[var_name_ma] = df.groupby("disease")[var_name_ma].transform(
            lambda s: extrapolate_trend_edges(s, n_edge=n_extrap)
        )
    # get residuals
    df[var_name_res] = df[outcome] - df[var_name_ma]
    df = df.drop(columns=[outcome])
    return df


# ------------------------------
# final "do-it-all" wrapper 

def prepare_swidis_data(
        path_params, 
        url_data_api = "https://api.idd.bag.admin.ch/api/v1"
        ):

    try:
    
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ref_date = pd.Timestamp.today().normalize()

        # load static ressources
        resources = files("swidis_dataprep.resources")
        # Disease abbreviations
        with resources.joinpath("disease_abbrev.txt").open(
            "r", encoding="utf-8"
        ) as f:
            df_dis_abbr = pd.read_csv(f, sep=",")

        with open(path_params, "r", encoding="utf-8") as f:
            par = yaml.safe_load(f)


        # --------------------------------------
        # prepare data
        # --------------------------------------

        # download and perp once
        di_data, data_version, n_files, ts_downl, dl_status = download_all_data(
            API_BASE_URL=url_data_api
        )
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

        # --------------------------------------
        # write prepared data
        # --------------------------------------

        outp = {
            "status": "success",
            "params": par,
            "downl": {
                "snapshot_timestamp": timestamp,
                "data_version": data_version,
                "n_files": n_files,
                "ts_downl": ts_downl,
                "dl_status": dl_status,
                "url_data_api": url_data_api,
            },
            "data": {
                "df_weeks_all_concat": df_weeks_all_concat,
                "df_months_all_concat": df_months_all_concat,
                "df_years_all_concat": df_years_all_concat,
                "df_months_recent": df_months_recent,
                "df_weeks_recent": df_weeks_recent,
            },
        }

        return(outp)

    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "downl": {
                "snapshot_timestamp": None,
                "data_version": None,
                "n_files": None,
                "ts_downl": None,
                "dl_status": None,
            },
        }





