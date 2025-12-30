#!/usr/bin/env python3

import sys
import os
import requests

library_name = sys.argv[1]
library_paths_path = sys.argv[2]

mistral_api_key = os.getenv("MISTRAL_API_KEY")

if not mistral_api_key:
    print("Error: MISTRAL_API_KEY environment variable is not set.")
    sys.exit(1)

if not os.path.exists(library_paths_path):
    print(f"Error: The file {library_paths_path} does not exist.")
    sys.exit(1)

paths = []
with open(library_paths_path, 'r') as file:
    paths = [line.strip() for line in file if line.strip()]

# curl https://api.mistral.ai/v1/libraries -X GET -H "Authorization: Bearer $MISTRAL_API_KEY"
response = requests.get('https://api.mistral.ai/v1/libraries', headers={'Authorization': f'Bearer {mistral_api_key}'})

if response.status_code != 200:
    print(f"Error: Failed to fetch libraries. Status code: {response.status_code}, Response: {response.text}")
    sys.exit(1)

libraries = response.json()['data']
library_id = None
for library in libraries:
    if library['name'] == library_name:
        library_id = library['id']
        break

if not library_id:
    response = requests.post('https://api.mistral.ai/v1/libraries',
                             headers={'Authorization': f'Bearer {mistral_api_key}'},
                             json={'name': library_name})
    if response.status_code != 201:
        print(f"Error: Failed to create library. Status code: {response.status_code}, Response: {response.text}")
        sys.exit(1)
    library_id = response.json()['data']['id']

for path in paths:
    response = requests.post(f'https://api.mistral.ai/v1/libraries/{library_id}/documents',
                             headers={'Authorization': f'Bearer {mistral_api_key}'},
                             files={ 'file': open(path, "rb")}
                             )

    if response.status_code != 201:
        print(f"Error: Failed to add document from {path}. Status code: {response.status_code}, Response: {response.text}")
    else:
        print(f"Successfully added document from {path} to library {library_name}.")

# TODO: Needs to be shared with the org before it's visible
