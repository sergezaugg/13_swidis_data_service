# Preprocessing Swiss Infection Disease Data from BAG (under construction)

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
python -m pytest tests/test_full.py -v
```

## Build wheel
```bash
pip install build
python -m build
```

## Install wheel

## Usage

## Dependencies

## Data source

## License
[MIT © 2026 Serge Zaugg](LICENSE)


