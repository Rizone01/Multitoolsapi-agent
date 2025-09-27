#!/usr/bin/env python3
"""
Main entry point for the Email and Weather Automation Agent.
This script provides a command-line interface for the agent.
"""

import sys
import argparse
import logging
from typing import Optional

# Add src directory to Python path
sys.path.insert(0, 'src')

from src.config import Config, setup_logging
from src.email_weather_agent import EmailWeatherAgent

def main():
    """Main function to run the Email and Weather Agent."""
    parser = argparse.ArgumentParser(
        description="Email and Weather Automation Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start monitoring emails for weather requests
  python main.py --monitor

  # Send weather email manually
  python main.py --send-weather --to user@example.com --location "New York"

  # Send weather email with forecast
  python main.py --send-weather --to user@example.com --location "London, UK" --forecast

  # Send extreme weather alert
  python main.py --extreme-alert --to user@example.com --location "Tokyo"

  # Get weather information (print to console)
  python main.py --get-weather --location "Paris"
        """
    )
    
    # Main operation modes
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--monitor', action='store_true',
                      help='Start monitoring emails for weather requests')
    group.add_argument('--send-weather', action='store_true',
                      help='Send weather email to specified recipient')
    group.add_argument('--extreme-alert', action='store_true',
                      help='Send extreme weather alert to specified recipient')
    group.add_argument('--get-weather', action='store_true',
                      help='Get weather information and print to console')
    
    # Common arguments
    parser.add_argument('--to', type=str,
                       help='Email recipient (required for send-weather and extreme-alert)')
    parser.add_argument('--location', type=str, required=True,
                       help='Location to get weather for')
    parser.add_argument('--forecast', action='store_true',
                       help='Include forecast in weather email')
    parser.add_argument('--config', type=str, default='.env',
                       help='Configuration file path (default: .env)')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    args = parser.parse_args()
    
    try:
        # Load configuration
        config = Config()
        
        # Setup logging
        if args.verbose:
            config.log_level = 'DEBUG'
        
        logger = setup_logging(config)
        logger.info("Starting Email and Weather Agent")
        
        # Create agent
        agent = EmailWeatherAgent(config)
        
        # Execute based on command
        if args.monitor:
            logger.info("Starting email monitoring mode")
            agent.start_monitoring()
            
        elif args.send_weather:
            if not args.to:
                logger.error("--to argument is required for --send-weather")
                sys.exit(1)
            
            logger.info(f"Sending weather email to {args.to} for location {args.location}")
            success = agent.send_manual_weather_email(
                to_email=args.to,
                location=args.location,
                include_forecast=args.forecast
            )
            
            if success:
                print(f"✅ Weather email sent successfully to {args.to}")
                sys.exit(0)
            else:
                print(f"❌ Failed to send weather email to {args.to}")
                sys.exit(1)
                
        elif args.extreme_alert:
            if not args.to:
                logger.error("--to argument is required for --extreme-alert")
                sys.exit(1)
            
            logger.info(f"Checking for extreme weather alert to {args.to} for location {args.location}")
            success = agent.send_extreme_weather_alert(
                to_email=args.to,
                location=args.location
            )
            
            if success:
                print(f"✅ Extreme weather alert sent to {args.to}")
                sys.exit(0)
            else:
                print(f"ℹ️ No extreme weather conditions detected for {args.location}")
                sys.exit(0)
                
        elif args.get_weather:
            logger.info(f"Getting weather information for {args.location}")
            weather_data = agent.get_weather_for_location(args.location)
            
            if weather_data:
                message = agent.weather_service.format_weather_message(weather_data)
                print(message)
                
                if args.forecast:
                    forecast_data = agent.get_forecast_for_location(args.location)
                    if forecast_data:
                        forecast_message = agent.weather_service.format_forecast_message(forecast_data)
                        print(f"\n{forecast_message}")
                sys.exit(0)
            else:
                print(f"❌ Could not retrieve weather information for {args.location}")
                sys.exit(1)
    
    except KeyboardInterrupt:
        print("\n👋 Agent stopped by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
