# --------------------
# Author : Serge Zaugg
# Description : minimal tests for workflows (need internet access for api!)
# pytest -v tests/test_prepare_swidis_data.py
# --------------------

import os
from pathlib import Path

import pandas as pd

from swidis_dataprep import prepare_swidis_data


DURL_DEFAULT = "https://api.idd.bag.admin.ch/api/v1"


def test_prepare_swidis_data_success():

    PAR_PATH = Path("tests/par_default.yaml")
    DURL = DURL_DEFAULT

    result = prepare_swidis_data(path_params=PAR_PATH, url_data_api=DURL)

    # Status
    assert result["status"] == "success"

    # Main dictionary structure
    assert {"params", "downl", "data"}.issubset(result.keys())

    # Download metadata
    assert result["downl"]["data_version"] is not None
    assert result["downl"]["n_files"] > 0

    # Data objects
    expected_dfs = [
        "df_weeks_all_concat",
        "df_months_all_concat",
        "df_years_all_concat",
        "df_months_recent",
        "df_weeks_recent",
    ]

    for key in expected_dfs:
        assert key in result["data"]
        assert isinstance(result["data"][key], pd.DataFrame)


def test_prepare_swidis_data_invalid_path():

    PAR_PATH = Path("tests/psdfbsdfbsdfbnsdfb.yaml")
    DURL = DURL_DEFAULT

    result = prepare_swidis_data(path_params=PAR_PATH, url_data_api=DURL)

    assert result["status"] == "error"
    assert "error" in result
    assert result["data"] if "data" in result else True


