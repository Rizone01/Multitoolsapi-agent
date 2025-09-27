#!/usr/bin/env python3
"""
Example usage of the Email and Weather Automation Agent.
Demonstrates various features and integration patterns.
"""

import sys
import time
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from src.config import Config, setup_logging
from src.email_weather_agent import EmailWeatherAgent
from src.weather_service import WeatherService
from src.email_service import EmailService

def example_basic_weather():
    """Example: Get basic weather information."""
    print("🌤️ Example 1: Basic Weather Information")
    print("-" * 40)
    
    try:
        config = Config()
        weather_service = WeatherService(config)
        
        location = "New York"
        weather_data = weather_service.get_current_weather(location)
        
        if weather_data:
            message = weather_service.format_weather_message(weather_data)
            print(message)
        else:
            print(f"❌ Could not retrieve weather for {location}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def example_forecast():
    """Example: Get weather forecast."""
    print("\n📅 Example 2: Weather Forecast")
    print("-" * 40)
    
    try:
        config = Config()
        weather_service = WeatherService(config)
        
        location = "London, UK"
        forecast_data = weather_service.get_weather_forecast(location, days=3)
        
        if forecast_data:
            message = weather_service.format_forecast_message(forecast_data)
            print(message)
        else:
            print(f"❌ Could not retrieve forecast for {location}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def example_extreme_weather():
    """Example: Check for extreme weather conditions."""
    print("\n🚨 Example 3: Extreme Weather Check")
    print("-" * 40)
    
    try:
        config = Config()
        weather_service = WeatherService(config)
        
        location = "Tokyo"
        extreme_check = weather_service.check_extreme_weather(location)
        
        if extreme_check['has_extreme_weather']:
            print(f"⚠️ Extreme weather detected in {location}:")
            print(extreme_check['message'])
        else:
            print(f"✅ No extreme weather conditions in {location}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def example_email_processing():
    """Example: Process email content for weather keywords."""
    print("\n📧 Example 4: Email Processing")
    print("-" * 40)
    
    try:
        config = Config()
        email_service = EmailService(config)
        
        # Sample email bodies
        test_emails = [
            "Hi, what's the weather like in Paris today?",
            "Can you give me the forecast for London, UK?",
            "What's the temperature in New York?",
            "I need to know about the weather conditions in Tokyo",
            "Just checking in, how are you doing?"
        ]
        
        for i, email_body in enumerate(test_emails, 1):
            has_weather = email_service.check_for_weather_keywords(email_body)
            location = email_service.extract_location_from_email(email_body)
            
            print(f"Email {i}: {email_body[:50]}...")
            print(f"  Contains weather keywords: {'✅' if has_weather else '❌'}")
            if location:
                print(f"  Extracted location: {location}")
            print()
            
    except Exception as e:
        print(f"❌ Error: {e}")

def example_manual_weather_email():
    """Example: Send manual weather email (requires valid email config)."""
    print("\n📤 Example 5: Manual Weather Email")
    print("-" * 40)
    
    try:
        config = Config()
        
        # Check if email is configured
        if not config.email_address or not config.email_password:
            print("⚠️ Email not configured. Skipping email example.")
            print("Configure EMAIL_ADDRESS and EMAIL_PASSWORD in .env file")
            return
        
        agent = EmailWeatherAgent(config)
        
        # Example: Send weather email to yourself
        test_email = config.email_address
        location = "San Francisco"
        
        print(f"Sending weather email to {test_email} for {location}...")
        
        success = agent.send_manual_weather_email(
            to_email=test_email,
            location=location,
            include_forecast=True
        )
        
        if success:
            print("✅ Weather email sent successfully!")
        else:
            print("❌ Failed to send weather email")
            
    except Exception as e:
        print(f"❌ Error: {e}")

def example_agent_monitoring():
    """Example: Demonstrate agent monitoring capabilities."""
    print("\n🔄 Example 6: Agent Monitoring Simulation")
    print("-" * 40)
    
    try:
        config = Config()
        agent = EmailWeatherAgent(config)
        
        print("Simulating email monitoring for 10 seconds...")
        print("(In real usage, this would run continuously)")
        print("Press Ctrl+C to stop early")
        
        # Simulate monitoring for a short time
        start_time = time.time()
        while time.time() - start_time < 10:
            try:
                # This would normally process real emails
                print(".", end="", flush=True)
                time.sleep(2)
            except KeyboardInterrupt:
                print("\n⏹️ Monitoring stopped by user")
                break
        
        print("\n✅ Monitoring simulation completed")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def example_error_handling():
    """Example: Demonstrate error handling."""
    print("\n🛡️ Example 7: Error Handling")
    print("-" * 40)
    
    try:
        config = Config()
        weather_service = WeatherService(config)
        
        # Test with invalid location
        invalid_locations = [
            "NonExistentCity12345",
            "InvalidLocationXYZ",
            "12345Invalid"
        ]
        
        for location in invalid_locations:
            print(f"Testing invalid location: {location}")
            weather_data = weather_service.get_current_weather(location)
            
            if weather_data:
                print(f"  ✅ Unexpected success for {location}")
            else:
                print(f"  ✅ Gracefully handled invalid location: {location}")
                
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Run all examples."""
    print("🚀 Email and Weather Agent - Examples")
    print("=" * 50)
    
    # Note: Some examples require valid API keys and email configuration
    print("Note: Some examples require valid API keys and email configuration")
    print("Make sure your .env file is properly configured")
    print()
    
    try:
        # Run examples
        example_basic_weather()
        example_forecast()
        example_extreme_weather()
        example_email_processing()
        example_manual_weather_email()
        example_error_handling()
        
        # Interactive example
        print("\n🔄 Interactive Example")
        print("-" * 40)
        user_input = input("Run monitoring simulation? (y/n): ")
        if user_input.lower() == 'y':
            example_agent_monitoring()
        
        print("\n🎉 All examples completed!")
        
    except KeyboardInterrupt:
        print("\n👋 Examples stopped by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
