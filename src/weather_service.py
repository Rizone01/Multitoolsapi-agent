"""
Weather service for retrieving weather information using OpenWeatherMap API.
Provides current weather data, forecasts, and extreme weather notifications.
"""

import requests
import logging
from typing import Dict, Optional, List
from datetime import datetime, timedelta

from .config import Config

logger = logging.getLogger(__name__)

class WeatherService:
    """Service for retrieving weather information from OpenWeatherMap API."""
    
    def __init__(self, config: Config):
        self.config = config
        self.base_url = "http://api.openweathermap.org/data/2.5"
        self.api_key = config.openweather_api_key
        
        # Extreme weather conditions
        self.extreme_conditions = {
            'thunderstorm': ['thunderstorm with light rain', 'thunderstorm with rain', 
                           'thunderstorm with heavy rain', 'light thunderstorm', 
                           'thunderstorm', 'heavy thunderstorm', 'ragged thunderstorm', 
                           'thunderstorm with light drizzle', 'thunderstorm with drizzle', 
                           'thunderstorm with heavy drizzle'],
            'heavy_rain': ['heavy intensity rain', 'very heavy rain', 'extreme rain', 
                          'heavy intensity drizzle', 'heavy shower rain and drizzle',
                          'heavy shower rain', 'ragged shower rain'],
            'snow': ['light snow', 'snow', 'heavy snow', 'sleet', 'light shower sleet',
                    'shower sleet', 'light rain and snow', 'rain and snow',
                    'light shower snow', 'shower snow', 'heavy shower snow'],
            'extreme_heat': ['clear sky', 'few clouds'],  # Combined with high temperature
            'extreme_cold': ['clear sky', 'few clouds']   # Combined with low temperature
        }
    
    def get_current_weather(self, location: str) -> Optional[Dict]:
        """Get current weather for a given location."""
        try:
            # First, get coordinates for the location
            coords = self._get_coordinates(location)
            if not coords:
                return None
            
            lat, lon = coords
            
            # Make API request for current weather
            url = f"{self.base_url}/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'  # Use Celsius
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Process and format the weather data
            weather_info = self._process_current_weather(data, location)
            
            logger.info(f"Successfully retrieved weather for {location}")
            return weather_info
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed for weather data: {e}")
            return None
        except Exception as e:
            logger.error(f"Error retrieving weather for {location}: {e}")
            return None
    
    def get_weather_forecast(self, location: str, days: int = 5) -> Optional[Dict]:
        """Get weather forecast for a given location."""
        try:
            coords = self._get_coordinates(location)
            if not coords:
                return None
            
            lat, lon = coords
            
            url = f"{self.base_url}/forecast"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            forecast_info = self._process_forecast_data(data, location, days)
            
            logger.info(f"Successfully retrieved {days}-day forecast for {location}")
            return forecast_info
            
        except requests.exceptions.RequestException as e:
            logger.error(f"API request failed for forecast data: {e}")
            return None
        except Exception as e:
            logger.error(f"Error retrieving forecast for {location}: {e}")
            return None
    
    def check_extreme_weather(self, location: str) -> Dict:
        """Check for extreme weather conditions in a location."""
        weather_data = self.get_current_weather(location)
        
        if not weather_data:
            return {'has_extreme_weather': False, 'conditions': [], 'message': 'Unable to retrieve weather data'}
        
        extreme_conditions = []
        current_condition = weather_data['description'].lower()
        temperature = weather_data['temperature']
        
        # Check for extreme weather conditions
        for condition_type, conditions in self.extreme_conditions.items():
            if condition_type in ['extreme_heat', 'extreme_cold']:
                if (condition_type == 'extreme_heat' and temperature > 35) or \
                   (condition_type == 'extreme_cold' and temperature < -10):
                    if current_condition in conditions:
                        extreme_conditions.append(condition_type)
            else:
                if current_condition in conditions:
                    extreme_conditions.append(condition_type)
        
        # Generate warning message
        warning_message = self._generate_extreme_weather_warning(extreme_conditions, temperature)
        
        return {
            'has_extreme_weather': len(extreme_conditions) > 0,
            'conditions': extreme_conditions,
            'message': warning_message,
            'temperature': temperature,
            'location': location
        }
    
    def _get_coordinates(self, location: str) -> Optional[tuple]:
        """Get latitude and longitude for a given location."""
        try:
            # First try direct geocoding
            url = f"{self.base_url}/weather"
            params = {
                'q': location,
                'appid': self.api_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return (data['coord']['lat'], data['coord']['lon'])
            else:
                logger.warning(f"Location '{location}' not found")
                return None
                
        except Exception as e:
            logger.error(f"Error getting coordinates for {location}: {e}")
            return None
    
    def _process_current_weather(self, data: Dict, location: str) -> Dict:
        """Process raw weather API response into a clean format."""
        main = data['main']
        weather = data['weather'][0]
        wind = data.get('wind', {})
        clouds = data.get('clouds', {})
        sys = data.get('sys', {})
        
        return {
            'location': location,
            'temperature': round(main['temp'], 1),
            'feels_like': round(main['feels_like'], 1),
            'humidity': main['humidity'],
            'pressure': main['pressure'],
            'description': weather['description'].title(),
            'main_condition': weather['main'],
            'wind_speed': wind.get('speed', 0),
            'wind_direction': wind.get('deg', 0),
            'cloudiness': clouds.get('all', 0),
            'visibility': data.get('visibility', 0) / 1000 if data.get('visibility') else 0,
            'sunrise': self._format_time(sys.get('sunrise')),
            'sunset': self._format_time(sys.get('sunset')),
            'timestamp': datetime.now().isoformat()
        }
    
    def _process_forecast_data(self, data: Dict, location: str, days: int) -> Dict:
        """Process forecast data into a clean format."""
        forecast_list = data['list']
        daily_forecasts = {}
        
        for forecast in forecast_list:
            forecast_time = datetime.fromtimestamp(forecast['dt'])
            date_key = forecast_time.date()
            
            if date_key not in daily_forecasts:
                daily_forecasts[date_key] = {
                    'date': date_key.strftime('%Y-%m-%d'),
                    'day_name': forecast_time.strftime('%A'),
                    'temperatures': [],
                    'conditions': [],
                    'humidity': [],
                    'wind_speed': []
                }
            
            main = forecast['main']
            weather = forecast['weather'][0]
            wind = forecast.get('wind', {})
            
            daily_forecasts[date_key]['temperatures'].append(main['temp'])
            daily_forecasts[date_key]['conditions'].append(weather['description'])
            daily_forecasts[date_key]['humidity'].append(main['humidity'])
            daily_forecasts[date_key]['wind_speed'].append(wind.get('speed', 0))
        
        # Calculate daily averages and get most common condition
        processed_forecasts = []
        for i, (date_key, day_data) in enumerate(list(daily_forecasts.items())[:days]):
            temps = day_data['temperatures']
            conditions = day_data['conditions']
            
            processed_forecasts.append({
                'date': day_data['date'],
                'day_name': day_data['day_name'],
                'min_temp': round(min(temps), 1),
                'max_temp': round(max(temps), 1),
                'avg_temp': round(sum(temps) / len(temps), 1),
                'description': max(set(conditions), key=conditions.count).title(),
                'humidity': round(sum(day_data['humidity']) / len(day_data['humidity']), 1),
                'wind_speed': round(sum(day_data['wind_speed']) / len(day_data['wind_speed']), 1)
            })
        
        return {
            'location': location,
            'forecast_days': days,
            'forecasts': processed_forecasts,
            'generated_at': datetime.now().isoformat()
        }
    
    def _format_time(self, timestamp: Optional[int]) -> str:
        """Format Unix timestamp to readable time."""
        if timestamp:
            return datetime.fromtimestamp(timestamp).strftime('%H:%M')
        return "N/A"
    
    def _generate_extreme_weather_warning(self, conditions: List[str], temperature: float) -> str:
        """Generate a warning message for extreme weather conditions."""
        if not conditions:
            return "No extreme weather conditions detected."
        
        warnings = []
        
        for condition in conditions:
            if condition == 'thunderstorm':
                warnings.append("⚠️ THUNDERSTORM WARNING: Severe thunderstorms detected!")
            elif condition == 'heavy_rain':
                warnings.append("🌧️ HEAVY RAIN WARNING: Heavy rainfall expected!")
            elif condition == 'snow':
                warnings.append("❄️ SNOW WARNING: Snow conditions detected!")
            elif condition == 'extreme_heat':
                warnings.append(f"🌡️ EXTREME HEAT WARNING: Temperature is {temperature}°C!")
            elif condition == 'extreme_cold':
                warnings.append(f"🥶 EXTREME COLD WARNING: Temperature is {temperature}°C!")
        
        return "\n".join(warnings)
    
    def format_weather_message(self, weather_data: Dict, include_extreme_warning: bool = True) -> str:
        """Format weather data into a user-friendly message."""
        if not weather_data:
            return "Sorry, I couldn't retrieve weather information at this time."
        
        location = weather_data['location']
        temp = weather_data['temperature']
        feels_like = weather_data['feels_like']
        description = weather_data['description']
        humidity = weather_data['humidity']
        wind_speed = weather_data['wind_speed']
        
        message = f"""🌤️ **Weather in {location}**
        
**Current Conditions:**
• Temperature: {temp}°C (feels like {feels_like}°C)
• Condition: {description}
• Humidity: {humidity}%
• Wind Speed: {wind_speed} m/s

"""
        
        if include_extreme_warning:
            extreme_check = self.check_extreme_weather(location)
            if extreme_check['has_extreme_weather']:
                message += f"\n{extreme_check['message']}\n"
        
        return message
    
    def format_forecast_message(self, forecast_data: Dict) -> str:
        """Format forecast data into a user-friendly message."""
        if not forecast_data:
            return "Sorry, I couldn't retrieve forecast information at this time."
        
        location = forecast_data['location']
        forecasts = forecast_data['forecasts']
        
        message = f"📅 **{forecast_data['forecast_days']}-Day Forecast for {location}**\n\n"
        
        for forecast in forecasts:
            message += f"""**{forecast['day_name']} ({forecast['date']})**
• {forecast['min_temp']}°C - {forecast['max_temp']}°C
• {forecast['description']}
• Humidity: {forecast['humidity']}%
• Wind: {forecast['wind_speed']} m/s

"""
        
        return message
