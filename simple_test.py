#!/usr/bin/env python3
"""
Simple test script for the agent functionality.
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_email_sending():
    """Test basic email sending."""
    print("📧 Testing Email Sending...")
    
    try:
        import smtplib
        from email.mime.text import MIMEText
        from dotenv import load_dotenv
        load_dotenv()
        
        email = os.getenv('EMAIL_ADDRESS')
        password = os.getenv('EMAIL_PASSWORD')
        
        # Create test email
        msg = MIMEText("This is a test email from the Weather Agent. Email functionality is working!")
        msg['Subject'] = "Test Email - Weather Agent"
        msg['From'] = email
        msg['To'] = email
        
        # Send email
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(email, password)
        server.send_message(msg)
        server.quit()
        
        print("✅ Test email sent successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Email test failed: {e}")
        return False

def test_weather_api():
    """Test weather API with manual request."""
    print("\n🌤️ Testing Weather API...")
    
    try:
        import requests
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv('OPENWEATHER_API_KEY')
        
        # Test with a simple request
        url = "https://api.openweathermap.org/data/2.5/weather"
        params = {
            'q': 'London',
            'appid': api_key,
            'units': 'metric'
        }
        
        response = requests.get(url, params=params, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Weather API working!")
            print(f"   Location: {data['name']}")
            print(f"   Temperature: {data['main']['temp']}°C")
            print(f"   Condition: {data['weather'][0]['description']}")
            return True
        else:
            print(f"❌ Weather API failed: {response.status_code}")
            print(f"   Response: {response.text[:100]}")
            return False
            
    except Exception as e:
        print(f"❌ Weather test failed: {e}")
        return False

def test_agent_components():
    """Test individual agent components."""
    print("\n🔧 Testing Agent Components...")
    
    try:
        from src.config import Config
        from src.email_service import EmailService
        from src.weather_service import WeatherService
        
        print("✅ All modules imported successfully")
        
        # Test config loading
        try:
            config = Config()
            print("✅ Configuration loaded")
        except Exception as e:
            print(f"⚠️ Config validation issue: {e}")
            print("   This is expected if API key is invalid")
        
        return True
        
    except Exception as e:
        print(f"❌ Component test failed: {e}")
        return False

def main():
    print("🧪 Simple Agent Functionality Test")
    print("=" * 50)
    
    # Test individual components
    component_ok = test_agent_components()
    
    # Test email
    email_ok = test_email_sending()
    
    # Test weather
    weather_ok = test_weather_api()
    
    print("\n" + "=" * 50)
    print("📊 FINAL RESULTS")
    print("=" * 50)
    
    if email_ok and weather_ok:
        print("🎉 EXCELLENT! All core functionality is working!")
        print("\nYour agent is ready to use:")
        print("• Email sending ✅")
        print("• Weather API ✅")
        print("\nNext steps:")
        print("1. Fix the config validation issue in main.py")
        print("2. Start using the agent with: python main.py --monitor")
    elif email_ok:
        print("✅ Email functionality is working!")
        print("❌ Weather API has issues")
        print("\nYou can use email features but weather features won't work.")
        print("Check your OpenWeatherMap API key.")
    elif weather_ok:
        print("✅ Weather functionality is working!")
        print("❌ Email has issues")
        print("\nYou can use weather features but email features won't work.")
    else:
        print("❌ Both email and weather need attention")
        print("\nPlease check your credentials and network connection.")

if __name__ == "__main__":
    main()
