import requests
import csv
import math
import os
from gtts import gTTS
import uuid
from flask import current_app

# --- Mock Data ---
PRICE_DATA = {
    "Rice": {"curr": 2400, "min": 1800, "max": 2500},
    "Cotton": {"curr": 5100, "min": 5000, "max": 8000},
    "Chilli": {"curr": 9000, "min": 6000, "max": 12000},
    "Maize": {"curr": 2100, "min": 1500, "max": 2300},
    "Turmeric": {"curr": 7000, "min": 5000, "max": 9000}
}

WEATHER_API_KEY = "53ca4008f95c4ad4816165015252002"

# --- Services ---

class WeatherService:
    @staticmethod
    def get_weather(lat, lon):
        weather_data = {}
        
        try:
            # --- 1. Core Forecast API (Agri-Enhanced) ---
            # Added: soil_moisture_1_to_3cm, shortwave_radiation, apparent_temperature, surface_pressure, visibility
            # Elevation is auto-handled by Open-Meteo if not supplied, but we can request it in the response usually.
            url_forecast = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&hourly=temperature_2m,relativehumidity_2m,weathercode,precipitation_probability,windspeed_10m,soil_moisture_0_to_1cm,soil_moisture_1_to_3cm,et0_fao_evapotranspiration,shortwave_radiation,apparent_temperature,surface_pressure,visibility&daily=weathercode,temperature_2m_max,temperature_2m_min,sunrise,sunset,uv_index_max,precipitation_sum&timezone=auto"
            res_forecast = requests.get(url_forecast, timeout=5)
            
            if res_forecast.status_code == 200:
                data = res_forecast.json()
                weather_data = WeatherService._process_forecast_data(data)
                weather_data['elevation'] = data.get('elevation', 0) # API returns grid elevation
            
            # --- 2. Advanced Air Quality API ---
            # Added: pm2_5, nitrogen_dioxide, ozone
            url_aqi = f"https://air-quality-api.open-meteo.com/v1/air-quality?latitude={lat}&longitude={lon}&current=us_aqi,pm2_5,nitrogen_dioxide,ozone"
            res_aqi = requests.get(url_aqi, timeout=3)
            
            if res_aqi.status_code == 200:
                aqi_data = res_aqi.json().get('current', {})
                weather_data['air_quality'] = {
                    "aqi": aqi_data.get('us_aqi', 'N/A'),
                    "pm2_5": aqi_data.get('pm2_5', 0),
                    "no2": aqi_data.get('nitrogen_dioxide', 0),
                    "ozone": aqi_data.get('ozone', 0)
                }

            # --- 3. Flood API (GloFAS) ---
            # Checks river discharge
            url_flood = f"https://flood-api.open-meteo.com/v1/flood?latitude={lat}&longitude={lon}&daily=river_discharge"
            res_flood = requests.get(url_flood, timeout=3)
            
            if res_flood.status_code == 200:
                flood_data = res_flood.json().get('daily', {})
                # Get max discharge expected today
                discharge = flood_data.get('river_discharge', [0])[0] if flood_data.get('river_discharge') else 0
                weather_data['flood'] = {
                    "discharge": discharge,
                    "risk": "High" if discharge > 100 else "Low" # Simplified Mock Risk Logic
                }

            # --- 4. Geocoding (City Name) ---
            url_geo = f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=json"
            res_geo = requests.get(url_geo, headers={'User-Agent': 'FarmEasyApp/1.0'}, timeout=3)
            if res_geo.status_code == 200:
                address = res_geo.json().get('address', {})
                city = address.get('city') or address.get('town') or address.get('village') or "Unknown Location"
                weather_data['name'] = city
            else:
                 weather_data['name'] = "Field #1"

            return weather_data

        except Exception as e:
            print(f"Weather API Error: {e}")
            
        # Fallback
        return {
            "name": "Offline Field",
            "current": {"temp": 28, "condition": "Sunny", "humidity": 60, "wind": 10, "icon": "fa-solid fa-sun", "description": "Clear", "soil_moisture": 0.3},
            "hourly": [{"time": "10:00", "temp": 29, "icon": "fa-solid fa-sun", "precip_prob": 0} for _ in range(12)],
            "daily": [{"date": "2023-10-10", "max": 32, "min": 24, "icon": "fa-solid fa-sun", "condition": "Sunny"} for _ in range(7)],
            "advisories": [{"type": "info", "title": "System Offline", "msg": "Using offline mode."}],
            "air_quality": {"aqi": 45, "pm2_5": 12, "no2": 5, "ozone": 30},
            "flood": {"discharge": 12, "risk": "Low"},
            "agri": {"radiation": 500, "et0": 4.5, "soil_moisture_deep": 0.35}
        }

    @staticmethod
    def _process_forecast_data(data):
        curr = data.get('current_weather', {})
        hourly = data.get('hourly', {})
        daily = data.get('daily', {})
        
        wmo_code = curr.get('weathercode', 0)
        condition, icon = WeatherService.get_wmo_details(wmo_code)
        
        curr_humid = hourly['relativehumidity_2m'][0] if hourly.get('relativehumidity_2m') else "N/A"
        curr_wind = curr.get('windspeed')
        
        # Enhanced Agri Metrics & Details
        sm_shallow = hourly['soil_moisture_0_to_1cm'][0] if hourly.get('soil_moisture_0_to_1cm') else 0
        sm_deep = hourly['soil_moisture_1_to_3cm'][0] if hourly.get('soil_moisture_1_to_3cm') else 0
        et0 = hourly['et0_fao_evapotranspiration'][0] if hourly.get('et0_fao_evapotranspiration') else 0
        rad = hourly['shortwave_radiation'][0] if hourly.get('shortwave_radiation') else 0
        
        # Details Grid Data
        feels_like = hourly['apparent_temperature'][0] if hourly.get('apparent_temperature') else curr.get('temperature')
        pressure = hourly['surface_pressure'][0] if hourly.get('surface_pressure') else 1013
        visibility = hourly['visibility'][0] if hourly.get('visibility') else 10000

        current_obj = {
            "temp": curr.get('temperature'),
            "condition": condition,
            "description": condition,
            "icon": icon,
            "humidity": curr_humid,
            "wind": curr_wind,
            "is_day": curr.get('is_day', 1),
            "soil_moisture": sm_shallow, 
            "soil_moisture_deep": sm_deep,
            "et0": et0,
            "radiation": rad,
            "feels_like": feels_like,
            "pressure": pressure,
            "visibility": visibility / 1000 if visibility > 1000 else visibility # Convert m to km if large
        }

        # Hourly
        hourly_list = []
        for i in range(12):
            code = hourly['weathercode'][i]
            cond, ico = WeatherService.get_wmo_details(code)
            hourly_list.append({
                "time": hourly['time'][i].split('T')[1],
                "temp": hourly['temperature_2m'][i],
                "precip_prob": hourly['precipitation_probability'][i],
                "icon": ico
            })

        # Daily
        daily_list = []
        for i in range(7):
            code = daily['weathercode'][i]
            cond, ico = WeatherService.get_wmo_details(code)
            daily_list.append({
                "date": daily['time'][i],
                "max": daily['temperature_2m_max'][i],
                "min": daily['temperature_2m_min'][i],
                "uv": daily['uv_index_max'][i],
                "sunrise": daily['sunrise'][i].split('T')[1],
                "sunset": daily['sunset'][i].split('T')[1],
                "icon": ico,
                "condition": cond
            })

        # Advisories
        advisories = []
        if daily_list[0]['condition'] in ["Rain", "Heavy Rain", "Thunderstorm"] or hourly_list[0]['precip_prob'] > 60:
            advisories.append({"type": "danger", "title": "Rain Alert", "msg": "Heavy rain. Check drainage."})
        if curr_wind > 15:
            advisories.append({"type": "warning", "title": "High Wind", "msg": "Avoid spraying pesticides."})
        if sm_shallow < 0.15:
            advisories.append({"type": "info", "title": "Dry Soil (Surface)", "msg": "Shallow root crops need water."})
        if rad > 800:
             advisories.append({"type": "warning", "title": "High Radiation", "msg": "Extreme sun exposure expected."})

        return {
            "current": current_obj,
            "hourly": hourly_list,
            "daily": daily_list,
            "advisories": advisories
        }

    @staticmethod
    def get_wmo_details(code):
        # WMO Weather interpretation codes (WW)
        # Using FontAwesome classes instead of PNGs
        if code == 0: return "Clear Sky", "fa-solid fa-sun"
        if code in [1, 2, 3]: return "Partly Cloudy", "fa-solid fa-cloud-sun"
        if code in [45, 48]: return "Fog", "fa-solid fa-smog"
        if code in [51, 53, 55]: return "Drizzle", "fa-solid fa-cloud-rain"
        if code in [61, 63, 65]: return "Rain", "fa-solid fa-cloud-showers-heavy"
        if code in [80, 81, 82]: return "Heavy Rain", "fa-solid fa-cloud-showers-water"
        if code in [95, 96, 99]: return "Thunderstorm", "fa-solid fa-bolt"
        return "Overcast", "fa-solid fa-cloud"

class DemandService:
    @staticmethod
    def calculate_demand_score(crop_name):
        if crop_name not in PRICE_DATA:
            return 0
        
        data = PRICE_DATA[crop_name]
        current = data['curr']
        min_p = data['min']
        max_p = data['max']
        
        if max_p == min_p:
            return 50 # Avoid division by zero
            
        score = ((current - min_p) / (max_p - min_p)) * 100
        return round(score, 2)
    
    @staticmethod
    def get_top_crops_by_demand():
        scored_crops = []
        for crop in PRICE_DATA:
            score = DemandService.calculate_demand_score(crop)
            scored_crops.append({"name": crop, "score": score, "price": PRICE_DATA[crop]['curr']})
        
        # Sort descending by score
        scored_crops.sort(key=lambda x: x['score'], reverse=True)
        return scored_crops

class AIService:
    _soil_data_cache = None

    @staticmethod
    def get_soil_data(lat, lon):
        # Find nearest point in CSV (simple implementation using Euclidian distance)
        # Assuming soil.csv is small

        # Initialize cache if needed
        if AIService._soil_data_cache is None:
            try:
                with open('data/soil.csv', 'r') as f:
                    reader = csv.DictReader(f)
                    data = []
                    for row in reader:
                        # Pre-convert lat/lon to float for faster distance calc
                        row['lat'] = float(row['lat'])
                        row['lon'] = float(row['lon'])
                        data.append(row)
                    AIService._soil_data_cache = data
            except FileNotFoundError:
                AIService._soil_data_cache = []
                return {"type": "Unknown", "ph": 7}

        closest_data = None
        min_dist = float('inf')
        
        # Iterate over cached data
        for row in AIService._soil_data_cache:
            d_lat = row['lat']
            d_lon = row['lon']
            dist = math.sqrt((d_lat - float(lat))**2 + (d_lon - float(lon))**2)

            if dist < min_dist:
                min_dist = dist
                closest_data = row

        if closest_data is None:
             return {"type": "Unknown", "ph": 7}

        return closest_data

    @staticmethod
    def get_recommendation_text(soil_data, best_crop, lang='en'):
        ph = soil_data.get('ph', 'N/A')
        if lang == 'te':
            return f"నేల pH {ph} మరియు ప్రస్తుత మార్కెట్ ధర ఆధారంగా, {best_crop} ఉత్తమ ఎంపిక."
        return f"Considering the soil pH of {ph} and current market demand, {best_crop} is the optimal choice."

class AudioService:
    @staticmethod
    def generate_audio(text, lang='en'):
        # Filename based on hash of text to cache? Or simple UUID for now.
        filename = f"{uuid.uuid4()}.mp3"
        path = os.path.join(current_app.root_path, 'static', 'audio', filename)
        
        try:
            tts = gTTS(text=text, lang=lang)
            tts.save(path)
            return filename
        except Exception as e:
            print(f"TTS Error: {e}")
            return None
