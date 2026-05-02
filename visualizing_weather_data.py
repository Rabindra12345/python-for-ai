import requests
from datetime import datetime, timedelta
import json
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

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

print(df)

fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(df['date'], df['max_temp'], marker='o', linewidth=2,
        color='tomato',      label='Max Temp (°C)')
ax.plot(df['date'], df['min_temp'], marker='o', linewidth=2,
        color='steelblue',   label='Min Temp (°C)')

ax.fill_between(df['date'], df['min_temp'], df['max_temp'],
                alpha=0.15, color='orange', label='Temp Range')

for _, row in df.iterrows():
    ax.annotate(f"{row['max_temp']}°",
                xy=(row['date'], row['max_temp']),
                xytext=(0, 8), textcoords='offset points',
                ha='center', fontsize=9, color='tomato', fontweight='bold')
    ax.annotate(f"{row['min_temp']}°",
                xy=(row['date'], row['min_temp']),
                xytext=(0, -14), textcoords='offset points',
                ha='center', fontsize=9, color='steelblue', fontweight='bold')

ax.set_xlabel('Date', fontsize=12)
ax.set_ylabel('Temperature (°C)', fontsize=12)
ax.set_title('Kathmandu Weather for Coming 7 days', fontsize=15, fontweight='bold', pad=15)
ax.legend(fontsize=10)
ax.grid(True, linestyle='--', alpha=0.5)

ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))
plt.xticks(rotation=45)

ax.set_ylim(5, 30)
plt.tight_layout()

plt.savefig('weather_chart.png', dpi=150, bbox_inches='tight')
plt.show()
print("Chart saved as weather_chart.png")