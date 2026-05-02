import requests
import json
import inspect

latitude = 27.7103 
longitude = 85.3222  

url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current_weather=true"

response = requests.get(url)

if response.status_code == 200:
    data = response.json()
    # print(f"Weather Data: {data}")
    # print(json.dumps(data, indent=2))
    # print(data)
    print(inspect.getsource(json.dumps))
else:
    print(f"Error: {response.status_code}")
    print(response.text)