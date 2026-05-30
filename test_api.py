import requests

API_KEY = "de1fbba43c2837fb0719a164880e4b24"

url = "http://api.aviationstack.com/v1/flights"

params = {
    "access_key": API_KEY,
    "dep_iata": "BOM",
    "arr_iata": "DEL"
}

response = requests.get(url, params=params)

data = response.json()

print(data)
