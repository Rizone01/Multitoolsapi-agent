"""
Configuration management for the Email and Weather Automation Agent.
Handles environment variables and configuration validation.
"""

import os
import logging
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for managing environment variables and settings."""
    
    def __init__(self):
        self._validate_config()
    
    def _validate_config(self):
        """Validate that all required configuration is present."""
        required_vars = [
            'EMAIL_ADDRESS',
            'EMAIL_PASSWORD', 
            'OPENWEATHER_API_KEY'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not getattr(self, var, None):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
    
    @property
    def email_address(self) -> str:
        return os.getenv('EMAIL_ADDRESS', '')
    
    @property
    def email_password(self) -> str:
        return os.getenv('EMAIL_PASSWORD', '')
    
    @property
    def smtp_server(self) -> str:
        return os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    
    @property
    def smtp_port(self) -> int:
        return int(os.getenv('SMTP_PORT', '587'))
    
    @property
    def imap_server(self) -> str:
        return os.getenv('IMAP_SERVER', 'imap.gmail.com')
    
    @property
    def imap_port(self) -> int:
        return int(os.getenv('IMAP_PORT', '993'))
    
    @property
    def openweather_api_key(self) -> str:
        return os.getenv('OPENWEATHER_API_KEY', '')
    
    @property
    def log_level(self) -> str:
        return os.getenv('LOG_LEVEL', 'INFO')
    
    @property
    def log_file(self) -> str:
        return os.getenv('LOG_FILE', 'logs/agent.log')
    
    @property
    def check_interval_seconds(self) -> int:
        return int(os.getenv('CHECK_INTERVAL_SECONDS', '30'))
    
    @property
    def weather_keywords(self) -> list:
        keywords = os.getenv('WEATHER_KEYWORDS', 'weather,forecast,temperature')
        return [keyword.strip().lower() for keyword in keywords.split(',')]
    
    @property
    def auto_reply_enabled(self) -> bool:
        return os.getenv('AUTO_REPLY_ENABLED', 'true').lower() == 'true'
    
    @property
    def gmail_credentials_file(self) -> Optional[str]:
        return os.getenv('GMAIL_CREDENTIALS_FILE')
    
    @property
    def gmail_token_file(self) -> Optional[str]:
        return os.getenv('GMAIL_TOKEN_FILE')

def setup_logging(config: Config):
    """Set up logging configuration."""
    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(config.log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, config.log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(config.log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)
