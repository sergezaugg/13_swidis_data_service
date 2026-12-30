# --------------------
# Author : Serge Zaugg
# Description : Minimal usage example
# --------------------

# import the main function
from swidis_dataprep import prepare_swidis_data

# define path to params
PAR_PATH = "tests/par_default.yaml"
# define url to API
DURL = "https://api.idd.bag.admin.ch/api/v1"

# download and prepare latest data 
prep_data = prepare_swidis_data(path_params = PAR_PATH, url_data_api = DURL)

# results provided as a dict
prep_data.keys()
prep_data['params']
prep_data['downl']
prep_data['data'].keys()



