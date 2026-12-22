#--------------------             
# Author : Serge Zaugg
# Description : config file for global app's parameters 
#--------------------

# set API_BASE_URL=https://api.idd.bag.admin.ch/api/v1
# set API_BASE_URL=https://cacapipibloublouasfvsfsfsdfsdfv
#  echo %API_BASE_URL%
# streamlit run app.py
# docker run -e API_BASE_URL="https://api.idd.bag.admin.ch/api/v1" ...

import os

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "https://api.idd.bag.admin.ch/api/v1"
)


















# # prod - paths to access items via FOPH API
# API_BASE_URL = "https://api.idd.bag.admin.ch/api/v1"

# devel - assess behaviour with non-existing paths
# API_BASE_URL = "https://cacapipibloublouasfvsfsfsdfsdfv" # temp





