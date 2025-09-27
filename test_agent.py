#!/usr/bin/env python3
"""
Test script to run the agent functionality without strict validation.
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from dotenv import load_dotenv
load_dotenv()

def test_email_functionality():
    """Test email sending functionality."""
    print("📧 Testing Email Functionality...")
    
    try:
        from src.email_service import EmailService
        from src.config import Config
        
        # Create config manually to bypass validation
        config = Config.__new__(Config)
        config.email_address = os.getenv('EMAIL_ADDRESS')
        config.email_password = os.getenv('EMAIL_PASSWORD')
        config.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        config.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        config.imap_server = os.getenv('IMAP_SERVER', 'imap.gmail.com')
        config.imap_port = int(os.getenv('IMAP_PORT', '993'))
        
        email_service = EmailService(config)
        
        # Test sending email
        test_email = config.email_address
        success = email_service.send_email(
            to_email=test_email,
            subject="Test Email from Weather Agent",
            body="This is a test email to verify the email functionality is working correctly."
        )
        
        if success:
            print("✅ Email sent successfully!")
            return True
        else:
            print("❌ Failed to send email")
            return False
            
    except Exception as e:
        print(f"❌ Email test failed: {e}")
        return False

def test_weather_functionality():
    """Test weather functionality."""
    print("\n🌤️ Testing Weather Functionality...")
    
    try:
        from src.weather_service import WeatherService
        from src.config import Config
        
        # Create config manually
        config = Config.__new__(Config)
        config.openweather_api_key = os.getenv('OPENWEATHER_API_KEY')
        
        weather_service = WeatherService(config)
        
        # Test weather retrieval
        weather_data = weather_service.get_current_weather("London")
        
        if weather_data:
            print(f"✅ Weather data retrieved for London:")
            print(f"   Temperature: {weather_data['temperature']}°C")
            print(f"   Condition: {weather_data['description']}")
            return True
        else:
            print("❌ Failed to retrieve weather data")
            return False
            
    except Exception as e:
        print(f"❌ Weather test failed: {e}")
        return False

def main():
    print("🧪 Testing Email and Weather Agent Functionality")
    print("=" * 50)
    
    email_ok = test_email_functionality()
    weather_ok = test_weather_functionality()
    
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS")
    print("=" * 50)
    
    if email_ok and weather_ok:
        print("🎉 All tests passed! The agent is ready to use.")
        print("\nYou can now run:")
        print("• python main.py --monitor (start email monitoring)")
        print("• python main.py --send-weather --to your@email.com --location 'Paris'")
    elif email_ok:
        print("✅ Email functionality working!")
        print("❌ Weather API needs fixing")
        print("\nYou can still use email features, but weather features won't work.")
    elif weather_ok:
        print("✅ Weather functionality working!")
        print("❌ Email needs fixing")
        print("\nYou can still use weather features, but email features won't work.")
    else:
        print("❌ Both email and weather need fixing")
        print("\nPlease check your credentials and try again.")

if __name__ == "__main__":
    main()
