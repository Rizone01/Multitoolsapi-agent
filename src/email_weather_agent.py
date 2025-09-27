"""
Main Email and Weather Automation Agent.
Integrates email service with weather service to provide automated responses.
"""

import time
import logging
from typing import Dict, List, Optional
from datetime import datetime

from .config import Config, setup_logging
from .email_service import EmailService
from .weather_service import WeatherService

logger = logging.getLogger(__name__)

class EmailWeatherAgent:
    """Main agent that integrates email and weather services."""
    
    def __init__(self, config: Config):
        self.config = config
        self.email_service = EmailService(config)
        self.weather_service = WeatherService(config)
        self.processed_emails = set()  # Track processed emails to avoid duplicates
        
        logger.info("EmailWeatherAgent initialized successfully")
    
    def start_monitoring(self):
        """Start monitoring emails and processing weather requests."""
        logger.info("Starting email monitoring...")
        
        try:
            while True:
                self._process_emails()
                time.sleep(self.config.check_interval_seconds)
                
        except KeyboardInterrupt:
            logger.info("Monitoring stopped by user")
        except Exception as e:
            logger.error(f"Error in monitoring loop: {e}")
        finally:
            self._cleanup()
    
    def _process_emails(self):
        """Process incoming emails for weather requests."""
        try:
            # Get unread emails
            unread_emails = self.email_service.get_unread_emails()
            
            for email_data in unread_emails:
                email_id = email_data['id']
                
                # Skip if already processed
                if email_id in self.processed_emails:
                    continue
                
                # Check if email contains weather keywords
                if self.email_service.check_for_weather_keywords(email_data['body']):
                    logger.info(f"Processing weather request from {email_data['sender']}")
                    
                    # Extract location from email
                    location = self.email_service.extract_location_from_email(email_data['body'])
                    
                    if location:
                        self._handle_weather_request(email_data, location)
                    else:
                        self._handle_no_location_weather_request(email_data)
                    
                    # Mark email as processed
                    self.processed_emails.add(email_id)
                    self.email_service.mark_email_as_read(email_id)
                    
        except Exception as e:
            logger.error(f"Error processing emails: {e}")
    
    def _handle_weather_request(self, email_data: Dict, location: str):
        """Handle weather request with specific location."""
        try:
            # Get weather data
            weather_data = self.weather_service.get_current_weather(location)
            
            if weather_data:
                # Format weather message
                weather_message = self.weather_service.format_weather_message(weather_data)
                
                # Create response subject
                response_subject = f"Re: {email_data['subject']} - Weather for {location}"
                
                # Send response email
                success = self.email_service.send_email(
                    to_email=email_data['sender'],
                    subject=response_subject,
                    body=weather_message
                )
                
                if success:
                    logger.info(f"Weather response sent successfully to {email_data['sender']}")
                else:
                    logger.error(f"Failed to send weather response to {email_data['sender']}")
            else:
                # Send error response
                error_message = f"""Hi,

I received your weather request, but I'm having trouble retrieving weather data for "{location}". 
Please check if the location name is spelled correctly and try again.

You can also try:
- Using the full city name with country (e.g., "London, UK")
- Using postal codes
- Using coordinates

Best regards,
Weather Bot
"""
                
                self.email_service.send_email(
                    to_email=email_data['sender'],
                    subject=f"Re: {email_data['subject']} - Weather Request Issue",
                    body=error_message
                )
                
                logger.warning(f"Could not retrieve weather for location: {location}")
                
        except Exception as e:
            logger.error(f"Error handling weather request: {e}")
    
    def _handle_no_location_weather_request(self, email_data: Dict):
        """Handle weather request without specific location."""
        try:
            # Send help message
            help_message = """Hi,

I received your weather request, but I couldn't identify a specific location. 
Please include a location in your message, such as:

Examples:
- "What's the weather in New York?"
- "Weather forecast for London, UK"
- "Temperature in Tokyo"

You can specify:
- City names (e.g., "Paris", "Tokyo")
- City with country (e.g., "London, UK", "Paris, France")
- Postal codes
- Coordinates

Best regards,
Weather Bot
"""
            
            self.email_service.send_email(
                to_email=email_data['sender'],
                subject=f"Re: {email_data['subject']} - Location Needed",
                body=help_message
            )
            
            logger.info(f"Sent location help message to {email_data['sender']}")
            
        except Exception as e:
            logger.error(f"Error handling no-location weather request: {e}")
    
    def send_manual_weather_email(self, to_email: str, location: str, include_forecast: bool = False) -> bool:
        """Manually send weather information to a specific email address."""
        try:
            weather_data = self.weather_service.get_current_weather(location)
            
            if not weather_data:
                logger.error(f"Could not retrieve weather data for {location}")
                return False
            
            # Format message
            weather_message = self.weather_service.format_weather_message(weather_data)
            
            if include_forecast:
                forecast_data = self.weather_service.get_weather_forecast(location)
                if forecast_data:
                    forecast_message = self.weather_service.format_forecast_message(forecast_data)
                    weather_message += f"\n\n{forecast_message}"
            
            # Send email
            subject = f"Weather Report for {location}"
            success = self.email_service.send_email(
                to_email=to_email,
                subject=subject,
                body=weather_message
            )
            
            if success:
                logger.info(f"Weather email sent successfully to {to_email}")
                return True
            else:
                logger.error(f"Failed to send weather email to {to_email}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending manual weather email: {e}")
            return False
    
    def send_extreme_weather_alert(self, to_email: str, location: str) -> bool:
        """Send extreme weather alert to specified email."""
        try:
            extreme_weather = self.weather_service.check_extreme_weather(location)
            
            if not extreme_weather['has_extreme_weather']:
                logger.info(f"No extreme weather detected for {location}")
                return False
            
            # Create alert message
            alert_message = f"""🚨 **EXTREME WEATHER ALERT** 🚨

{extreme_weather['message']}

**Location:** {location}
**Temperature:** {extreme_weather['temperature']}°C
**Time:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

Please take necessary precautions and stay safe!

This is an automated alert from your Weather Bot.
"""
            
            success = self.email_service.send_email(
                to_email=to_email,
                subject=f"🚨 EXTREME WEATHER ALERT - {location}",
                body=alert_message
            )
            
            if success:
                logger.info(f"Extreme weather alert sent to {to_email}")
                return True
            else:
                logger.error(f"Failed to send extreme weather alert to {to_email}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending extreme weather alert: {e}")
            return False
    
    def get_weather_for_location(self, location: str) -> Optional[Dict]:
        """Get weather data for a location (utility method)."""
        return self.weather_service.get_current_weather(location)
    
    def get_forecast_for_location(self, location: str, days: int = 5) -> Optional[Dict]:
        """Get weather forecast for a location (utility method)."""
        return self.weather_service.get_weather_forecast(location, days)
    
    def check_extreme_weather_for_location(self, location: str) -> Dict:
        """Check for extreme weather conditions (utility method)."""
        return self.weather_service.check_extreme_weather(location)
    
    def _cleanup(self):
        """Clean up resources."""
        try:
            self.email_service.close_connections()
            logger.info("Agent cleanup completed")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def __del__(self):
        """Cleanup when object is destroyed."""
        self._cleanup()
