#!/usr/bin/env python3
"""
Comprehensive credential and API checker for Email and Weather Agent.
Checks all required and optional credentials and provides detailed status.
"""

import os
import sys
import requests
import smtplib
import imaplib
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

class CredentialChecker:
    def __init__(self):
        self.results = {}
        self.required_credentials = []
        self.optional_credentials = []
        
    def check_openweather_api(self):
        """Check OpenWeatherMap API configuration and connectivity."""
        print("🌤️ Checking OpenWeatherMap API...")
        
        api_key = os.getenv('OPENWEATHER_API_KEY')
        
        if not api_key:
            self.results['openweather_api'] = {
                'status': 'missing',
                'message': 'API key not found in .env file',
                'required': True,
                'action': 'Get free API key from https://openweathermap.org/api'
            }
            return False
        
        if api_key == 'your_openweather_api_key':
            self.results['openweather_api'] = {
                'status': 'placeholder',
                'message': 'Using placeholder value - needs real API key',
                'required': True,
                'action': 'Replace with actual API key from OpenWeatherMap'
            }
            return False
        
        # Test API connectivity
        try:
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': 'London',
                'appid': api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.results['openweather_api'] = {
                    'status': 'working',
                    'message': f'API working! Test: {data["main"]["temp"]}°C in London',
                    'required': True,
                    'action': 'Ready to use'
                }
                return True
            elif response.status_code == 401:
                self.results['openweather_api'] = {
                    'status': 'invalid',
                    'message': 'Invalid API key',
                    'required': True,
                    'action': 'Check your API key at https://openweathermap.org/api'
                }
                return False
            else:
                self.results['openweather_api'] = {
                    'status': 'error',
                    'message': f'API error: {response.status_code}',
                    'required': True,
                    'action': 'Check OpenWeatherMap service status'
                }
                return False
                
        except requests.exceptions.RequestException as e:
            self.results['openweather_api'] = {
                'status': 'network_error',
                'message': f'Network error: {str(e)[:50]}...',
                'required': True,
                'action': 'Check internet connection and try again'
            }
            return False
    
    def check_email_config(self):
        """Check email configuration."""
        print("📧 Checking Email Configuration...")
        
        email = os.getenv('EMAIL_ADDRESS')
        password = os.getenv('EMAIL_PASSWORD')
        smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        
        if not email:
            self.results['email_address'] = {
                'status': 'missing',
                'message': 'Email address not configured',
                'required': True,
                'action': 'Add EMAIL_ADDRESS to .env file'
            }
            return False
        
        if email == 'your_email@gmail.com':
            self.results['email_address'] = {
                'status': 'placeholder',
                'message': 'Using placeholder email - needs real address',
                'required': True,
                'action': 'Replace with your actual email address'
            }
            return False
        
        if not password:
            self.results['email_password'] = {
                'status': 'missing',
                'message': 'Email password not configured',
                'required': True,
                'action': 'Add EMAIL_PASSWORD to .env file'
            }
            return False
        
        if password == 'your_app_password':
            self.results['email_password'] = {
                'status': 'placeholder',
                'message': 'Using placeholder password - needs app password',
                'required': True,
                'action': 'Generate Gmail App Password and replace in .env'
            }
            return False
        
        # Test SMTP connection
        try:
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(email, password)
            server.quit()
            
            self.results['email_smtp'] = {
                'status': 'working',
                'message': f'SMTP connection successful to {smtp_server}',
                'required': True,
                'action': 'Ready to send emails'
            }
            return True
            
        except smtplib.SMTPAuthenticationError:
            self.results['email_smtp'] = {
                'status': 'auth_error',
                'message': 'Email authentication failed',
                'required': True,
                'action': 'Check email/password. For Gmail, use App Password'
            }
            return False
        except Exception as e:
            self.results['email_smtp'] = {
                'status': 'connection_error',
                'message': f'SMTP connection failed: {str(e)[:50]}...',
                'required': True,
                'action': 'Check SMTP settings and internet connection'
            }
            return False
    
    def check_imap_config(self):
        """Check IMAP configuration for receiving emails."""
        print("📥 Checking IMAP Configuration...")
        
        email = os.getenv('EMAIL_ADDRESS')
        password = os.getenv('EMAIL_PASSWORD')
        imap_server = os.getenv('IMAP_SERVER', 'imap.gmail.com')
        imap_port = int(os.getenv('IMAP_PORT', '993'))
        
        if not email or not password or email == 'your_email@gmail.com' or password == 'your_app_password':
            self.results['email_imap'] = {
                'status': 'skipped',
                'message': 'Skipped - email not properly configured',
                'required': True,
                'action': 'Configure email credentials first'
            }
            return False
        
        try:
            server = imaplib.IMAP4_SSL(imap_server, imap_port)
            server.login(email, password)
            server.select('INBOX')
            server.logout()
            
            self.results['email_imap'] = {
                'status': 'working',
                'message': f'IMAP connection successful to {imap_server}',
                'required': True,
                'action': 'Ready to receive emails'
            }
            return True
            
        except Exception as e:
            self.results['email_imap'] = {
                'status': 'connection_error',
                'message': f'IMAP connection failed: {str(e)[:50]}...',
                'required': True,
                'action': 'Check IMAP settings and credentials'
            }
            return False
    
    def check_optional_configs(self):
        """Check optional configurations."""
        print("⚙️ Checking Optional Configurations...")
        
        # Check log directory
        log_file = os.getenv('LOG_FILE', 'logs/agent.log')
        log_dir = Path(log_file).parent
        
        if log_dir.exists():
            self.results['log_directory'] = {
                'status': 'ready',
                'message': f'Log directory exists: {log_dir}',
                'required': False,
                'action': 'Ready'
            }
        else:
            self.results['log_directory'] = {
                'status': 'missing',
                'message': 'Log directory does not exist',
                'required': False,
                'action': 'Will be created automatically'
            }
        
        # Check weather keywords
        keywords = os.getenv('WEATHER_KEYWORDS', 'weather,forecast,temperature')
        if keywords:
            self.results['weather_keywords'] = {
                'status': 'configured',
                'message': f'Keywords: {keywords}',
                'required': False,
                'action': 'Ready'
            }
        
        # Check check interval
        interval = os.getenv('CHECK_INTERVAL_SECONDS', '30')
        self.results['check_interval'] = {
            'status': 'configured',
            'message': f'Check interval: {interval} seconds',
            'required': False,
            'action': 'Ready'
        }
    
    def generate_report(self):
        """Generate comprehensive status report."""
        print("\n" + "="*60)
        print("📊 CREDENTIAL AND API STATUS REPORT")
        print("="*60)
        
        required_working = 0
        required_total = 0
        
        for name, result in self.results.items():
            status = result['status']
            required = result['required']
            
            if required:
                required_total += 1
                if status in ['working', 'ready']:
                    required_working += 1
            
            # Status icons
            if status == 'working':
                icon = "✅"
            elif status == 'ready':
                icon = "✅"
            elif status == 'missing':
                icon = "❌"
            elif status == 'placeholder':
                icon = "⚠️"
            elif status == 'invalid':
                icon = "❌"
            elif status == 'error':
                icon = "❌"
            elif status == 'connection_error':
                icon = "❌"
            elif status == 'auth_error':
                icon = "❌"
            elif status == 'network_error':
                icon = "❌"
            elif status == 'skipped':
                icon = "⏭️"
            elif status == 'configured':
                icon = "✅"
            else:
                icon = "❓"
            
            required_text = "REQUIRED" if required else "OPTIONAL"
            
            print(f"\n{icon} {name.upper().replace('_', ' ')} ({required_text})")
            print(f"   Status: {status}")
            print(f"   Message: {result['message']}")
            print(f"   Action: {result['action']}")
        
        print("\n" + "="*60)
        print("📋 SUMMARY")
        print("="*60)
        
        if required_working == required_total:
            print("🎉 ALL REQUIRED CREDENTIALS ARE WORKING!")
            print("\nYou can now run the agent:")
            print("• python main.py --monitor (start email monitoring)")
            print("• python main.py --get-weather --location 'Paris' (test weather)")
            print("• python main.py --send-weather --to your@email.com --location 'London'")
        else:
            print(f"⚠️ {required_working}/{required_total} REQUIRED CREDENTIALS WORKING")
            print("\nMissing or broken credentials:")
            
            for name, result in self.results.items():
                if result['required'] and result['status'] not in ['working', 'ready']:
                    print(f"• {name}: {result['message']}")
            
            print("\nNext steps:")
            print("1. Fix the missing/broken credentials above")
            print("2. Run this check again: python check_credentials.py")
            print("3. Once all required credentials work, you can use the agent")
        
        print("\n" + "="*60)

def main():
    print("🔍 Email and Weather Agent - Credential Checker")
    print("="*60)
    
    checker = CredentialChecker()
    
    # Check all credentials
    checker.check_openweather_api()
    checker.check_email_config()
    checker.check_imap_config()
    checker.check_optional_configs()
    
    # Generate report
    checker.generate_report()

if __name__ == "__main__":
    main()
