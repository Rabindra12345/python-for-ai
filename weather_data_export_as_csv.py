import requests
from datetime import datetime, timedelta
import json
import pandas as pd
import os

#Longitude and lattitude of Kathmandu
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

daily_data = json_response['daily']

df = pd.DataFrame({
    'date':daily_data['time'],
    'max_temp': daily_data['temperature_2m_max'],
    'min_temp':daily_data['temperature_2m_min']
})
print(df)
print("__________________________________________________")
#convert date string to datetime
df['date']= pd.to_datetime(df['date'])
# df=df.sort_values(by='date', ascending=False)
df.sort_values(by='date', ascending=False, inplace=True)

# print(df)


if not os.path.exists('data'):
    os.makedirs('data')
 
df.to_csv('data/paris_weather.csv', index=False)
 
print("Files saved in 'data' folder")