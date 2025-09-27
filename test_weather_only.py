#!/usr/bin/env python3
"""
Test script for weather functionality only (no email required).
Use this to test your OpenWeatherMap API key.
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_weather_api():
    """Test OpenWeatherMap API connection."""
    api_key = os.getenv('OPENWEATHER_API_KEY')
    
    if not api_key:
        print("❌ OPENWEATHER_API_KEY not found in .env file")
        print("Please add your OpenWeatherMap API key to the .env file:")
        print("OPENWEATHER_API_KEY=your_api_key_here")
        return False
    
    print(f"🔑 Testing API key: {api_key[:8]}...")
    
    # Test API call
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        'q': 'New York',
        'appid': api_key,
        'units': 'metric'
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ OpenWeatherMap API is working!")
            print(f"📍 Test location: New York")
            print(f"🌡️ Temperature: {data['main']['temp']}°C")
            print(f"🌤️ Condition: {data['weather'][0]['description']}")
            return True
        elif response.status_code == 401:
            print("❌ Invalid API key")
            print("Please check your OpenWeatherMap API key")
            return False
        else:
            print(f"❌ API error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network error: {e}")
        return False

def test_email_config():
    """Test email configuration."""
    email = os.getenv('EMAIL_ADDRESS')
    password = os.getenv('EMAIL_PASSWORD')
    
    if not email:
        print("⚠️ EMAIL_ADDRESS not configured")
        return False
    
    if not password:
        print("⚠️ EMAIL_PASSWORD not configured")
        print("For Gmail users:")
        print("1. Enable 2-Factor Authentication")
        print("2. Generate an App Password")
        print("3. Use the App Password, not your regular password")
        return False
    
    print(f"✅ Email configured: {email}")
    return True

def main():
    print("🧪 Testing Email and Weather Agent Configuration")
    print("=" * 50)
    
    # Test weather API
    weather_ok = test_weather_api()
    print()
    
    # Test email config
    email_ok = test_email_config()
    print()
    
    # Summary
    if weather_ok and email_ok:
        print("🎉 All tests passed! You're ready to run the agent.")
        print("\nNext steps:")
        print("1. Start monitoring: python main.py --monitor")
        print("2. Send test email: python main.py --send-weather --to your_email@example.com --location 'London'")
    elif weather_ok:
        print("⚠️ Weather API is working, but email needs configuration.")
        print("You can still test weather functionality:")
        print("python main.py --get-weather --location 'Paris'")
    else:
        print("❌ Configuration issues detected.")
        print("Please fix the issues above and run this test again.")

if __name__ == "__main__":
    main()
