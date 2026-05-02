import requests
from datetime import datetime, timedelta
import json


#LONGITUDE AND LATITUDE FOR KATHMANDU
latitude = 27.7103 
longitude = 85.3222  

end_date = datetime.today()+ timedelta(days=7)
start_date = datetime.today()

start_date_str = start_date.strftime("%Y-%m-%d")
end_date_str = end_date.strftime("%Y-%m-%d")

url = (
    f"https://api.open-meteo.com/v1/forecast"
    f"?latitude={latitude}"
    f"&longitude={longitude}"
    f"&start_date={start_date_str}"
    f"&end_date={end_date_str}"
    f"&daily=temperature_2m_max,temperature_2m_min"
    f"&timezone=auto"
)

response = requests.get(url)

json_response = response.json()
print(json.dumps(json_response, indent=2))

print(response.json)
