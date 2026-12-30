# Python package for preprocessing Swiss Infection Disease Data from BAG

## Features

- Python package to download and prepare latest Swiss FOPH infectious disease data.
- Data taken from the Swiss FOPH [API](https://www.idd.bag.admin.ch/en/portal-data).
- Downloads ~40 data frames for ~40 infections diseases.
- Reorganizes them as 3 data frames with weekly, monthly and yearly data.
- Computes simple trends via moving medians and means.
- Prepared data meant to be used by *display-only* downstream apps.

## Dev
```bash
pip install -e .
pip install pytest
python -m pytest tests/test_prepare_swidis_data.py -v
```

## Build wheel
```bash
pip install build
python -m build
```

## Install wheel from GitHub
```bash
# This is dummy link, take real link from GitHub 
pip install https://github.com/sergezaugg/13_swidis_data_service/releases/download/vX.X.X/swidis_dataprep-X.X.X-py3-none-any.whl
```

## Usage
- Define parameters in a [YAML file](tests/par_default.yaml)
- See the [minimal usage script](tests/readme_usage.py)

## Dependencies
- pandas
- PyYAML
- requests

## License
[MIT © 2026 Serge Zaugg](LICENSE)


