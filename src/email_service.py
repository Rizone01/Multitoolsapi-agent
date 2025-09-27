"""
Email service for sending and receiving emails using SMTP and IMAP.
Supports both basic email operations and Gmail API integration.
"""

import smtplib
import imaplib
import email
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
from typing import List, Dict, Optional, Tuple
from datetime import datetime
import re

from .config import Config

logger = logging.getLogger(__name__)

class EmailService:
    """Service for handling email operations."""
    
    def __init__(self, config: Config):
        self.config = config
        self.smtp_server = None
        self.imap_server = None
    
    def connect_smtp(self) -> bool:
        """Connect to SMTP server for sending emails."""
        try:
            self.smtp_server = smtplib.SMTP(self.config.smtp_server, self.config.smtp_port)
            self.smtp_server.starttls()
            self.smtp_server.login(self.config.email_address, self.config.email_password)
            logger.info("Successfully connected to SMTP server")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to SMTP server: {e}")
            return False
    
    def connect_imap(self) -> bool:
        """Connect to IMAP server for receiving emails."""
        try:
            self.imap_server = imaplib.IMAP4_SSL(self.config.imap_server, self.config.imap_port)
            self.imap_server.login(self.config.email_address, self.config.email_password)
            logger.info("Successfully connected to IMAP server")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to IMAP server: {e}")
            return False
    
    def send_email(self, to_email: str, subject: str, body: str, is_html: bool = False) -> bool:
        """Send an email to the specified recipient."""
        try:
            if not self.smtp_server:
                if not self.connect_smtp():
                    return False
            
            msg = MIMEMultipart()
            msg['From'] = self.config.email_address
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add body to email
            if is_html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            text = msg.as_string()
            self.smtp_server.sendmail(self.config.email_address, to_email, text)
            
            logger.info(f"Email sent successfully to {to_email} with subject: {subject}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
    
    def get_unread_emails(self, folder: str = 'INBOX') -> List[Dict]:
        """Retrieve unread emails from the specified folder."""
        emails = []
        
        try:
            if not self.imap_server:
                if not self.connect_imap():
                    return emails
            
            self.imap_server.select(folder)
            status, messages = self.imap_server.search(None, 'UNSEEN')
            
            if status != 'OK':
                logger.error("Failed to search for unread emails")
                return emails
            
            email_ids = messages[0].split()
            
            for email_id in email_ids:
                try:
                    status, msg_data = self.imap_server.fetch(email_id, '(RFC822)')
                    
                    if status != 'OK':
                        continue
                    
                    email_message = email.message_from_bytes(msg_data[0][1])
                    
                    # Decode headers
                    subject = self._decode_header(email_message['Subject'])
                    sender = self._decode_header(email_message['From'])
                    
                    # Get email body
                    body = self._extract_email_body(email_message)
                    
                    email_info = {
                        'id': email_id.decode(),
                        'subject': subject,
                        'sender': sender,
                        'body': body,
                        'date': email_message['Date'],
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    emails.append(email_info)
                    
                except Exception as e:
                    logger.error(f"Error processing email {email_id}: {e}")
                    continue
            
            logger.info(f"Retrieved {len(emails)} unread emails")
            return emails
            
        except Exception as e:
            logger.error(f"Failed to retrieve emails: {e}")
            return emails
    
    def mark_email_as_read(self, email_id: str, folder: str = 'INBOX') -> bool:
        """Mark an email as read."""
        try:
            if not self.imap_server:
                if not self.connect_imap():
                    return False
            
            self.imap_server.select(folder)
            self.imap_server.store(email_id, '+FLAGS', '\\Seen')
            logger.info(f"Marked email {email_id} as read")
            return True
            
        except Exception as e:
            logger.error(f"Failed to mark email as read: {e}")
            return False
    
    def search_emails(self, search_criteria: str, folder: str = 'INBOX') -> List[Dict]:
        """Search for emails matching the given criteria."""
        emails = []
        
        try:
            if not self.imap_server:
                if not self.connect_imap():
                    return emails
            
            self.imap_server.select(folder)
            status, messages = self.imap_server.search(None, search_criteria)
            
            if status != 'OK':
                logger.error("Failed to search emails")
                return emails
            
            email_ids = messages[0].split()
            
            for email_id in email_ids:
                try:
                    status, msg_data = self.imap_server.fetch(email_id, '(RFC822)')
                    
                    if status != 'OK':
                        continue
                    
                    email_message = email.message_from_bytes(msg_data[0][1])
                    
                    subject = self._decode_header(email_message['Subject'])
                    sender = self._decode_header(email_message['From'])
                    body = self._extract_email_body(email_message)
                    
                    email_info = {
                        'id': email_id.decode(),
                        'subject': subject,
                        'sender': sender,
                        'body': body,
                        'date': email_message['Date'],
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    emails.append(email_info)
                    
                except Exception as e:
                    logger.error(f"Error processing email {email_id}: {e}")
                    continue
            
            return emails
            
        except Exception as e:
            logger.error(f"Failed to search emails: {e}")
            return emails
    
    def check_for_weather_keywords(self, email_body: str) -> bool:
        """Check if email body contains weather-related keywords."""
        body_lower = email_body.lower()
        return any(keyword in body_lower for keyword in self.config.weather_keywords)
    
    def extract_location_from_email(self, email_body: str) -> Optional[str]:
        """Extract location from email body using regex patterns."""
        # Common patterns for location mentions
        patterns = [
            r'weather in (\w+(?:\s+\w+)*)',
            r'forecast for (\w+(?:\s+\w+)*)',
            r'temperature in (\w+(?:\s+\w+)*)',
            r'(\w+(?:\s+\w+)*) weather',
            r'(\w+(?:\s+\w+)*) forecast'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, email_body.lower())
            if match:
                location = match.group(1).strip()
                # Filter out common non-location words
                if location not in ['the', 'my', 'our', 'this', 'that', 'here', 'there']:
                    return location.title()
        
        return None
    
    def _decode_header(self, header_value: str) -> str:
        """Decode email header values."""
        if not header_value:
            return ""
        
        decoded_parts = decode_header(header_value)
        decoded_string = ""
        
        for part, encoding in decoded_parts:
            if isinstance(part, bytes):
                if encoding:
                    decoded_string += part.decode(encoding)
                else:
                    decoded_string += part.decode('utf-8', errors='ignore')
            else:
                decoded_string += part
        
        return decoded_string
    
    def _extract_email_body(self, email_message) -> str:
        """Extract email body from email message."""
        body = ""
        
        if email_message.is_multipart():
            for part in email_message.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition"))
                
                if content_type == "text/plain" and "attachment" not in content_disposition:
                    try:
                        body += part.get_payload(decode=True).decode()
                    except:
                        body += str(part.get_payload())
                elif content_type == "text/html" and "attachment" not in content_disposition and not body:
                    try:
                        body += part.get_payload(decode=True).decode()
                    except:
                        body += str(part.get_payload())
        else:
            try:
                body = email_message.get_payload(decode=True).decode()
            except:
                body = str(email_message.get_payload())
        
        return body
    
    def close_connections(self):
        """Close SMTP and IMAP connections."""
        try:
            if self.smtp_server:
                self.smtp_server.quit()
                self.smtp_server = None
                logger.info("SMTP connection closed")
        except Exception as e:
            logger.error(f"Error closing SMTP connection: {e}")
        
        try:
            if self.imap_server:
                self.imap_server.close()
                self.imap_server.logout()
                self.imap_server = None
                logger.info("IMAP connection closed")
        except Exception as e:
            logger.error(f"Error closing IMAP connection: {e}")
    
    def __del__(self):
        """Cleanup connections when object is destroyed."""
        self.close_connections()
