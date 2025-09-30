#!/usr/bin/env python3
"""
Automatic Email Reply System
Monitors an email account and automatically sends replies to incoming emails.
"""

import imaplib
import smtplib
import email
import time
import json
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('email_auto_reply.log'),
        logging.StreamHandler()
    ]
)

class AutoEmailReply:
    def __init__(self, config_file='email_config.json'):
        """Initialize the auto-reply system with configuration."""
        self.config = self.load_config(config_file)
        self.processed_emails = set()  # Track processed email UIDs
        self.reply_message = "Thank you for your email! Have a great day! 😊"
        
    def load_config(self, config_file):
        """Load email configuration from JSON file."""
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
            
            # Validate required fields
            required_fields = ['email', 'password', 'imap_server', 'smtp_server', 'imap_port', 'smtp_port']
            for field in required_fields:
                if field not in config:
                    raise ValueError(f"Missing required field: {field}")
            
            return config
        except FileNotFoundError:
            logging.error(f"Configuration file {config_file} not found. Please create it first.")
            raise
        except json.JSONDecodeError:
            logging.error(f"Invalid JSON in configuration file {config_file}")
            raise
    
    def connect_imap(self):
        """Connect to IMAP server for reading emails."""
        try:
            mail = imaplib.IMAP4_SSL(self.config['imap_server'], self.config['imap_port'])
            mail.login(self.config['email'], self.config['password'])
            return mail
        except Exception as e:
            logging.error(f"Failed to connect to IMAP server: {e}")
            raise
    
    def connect_smtp(self):
        """Connect to SMTP server for sending emails."""
        try:
            server = smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port'])
            server.starttls()
            server.login(self.config['email'], self.config['password'])
            return server
        except Exception as e:
            logging.error(f"Failed to connect to SMTP server: {e}")
            raise
    
    def get_unread_emails(self, mail):
        """Get unread emails from inbox."""
        try:
            mail.select('inbox')
            status, messages = mail.search(None, 'UNSEEN')
            
            if status != 'OK':
                logging.error("Failed to search for emails")
                return []
            
            email_ids = messages[0].split()
            return email_ids
        except Exception as e:
            logging.error(f"Error getting unread emails: {e}")
            return []
    
    def parse_email(self, mail, email_id):
        """Parse email and extract sender information."""
        try:
            status, msg_data = mail.fetch(email_id, '(RFC822)')
            if status != 'OK':
                return None
            
            email_body = msg_data[0][1]
            email_message = email.message_from_bytes(email_body)
            
            sender = email_message['From']
            subject = email_message['Subject'] or "No Subject"
            
            return {
                'sender': sender,
                'subject': subject,
                'email_id': email_id.decode()
            }
        except Exception as e:
            logging.error(f"Error parsing email {email_id}: {e}")
            return None
    
    def send_reply(self, recipient, original_subject):
        """Send automatic reply email."""
        try:
            # Create reply message
            msg = MIMEMultipart()
            msg['From'] = self.config['email']
            msg['To'] = recipient
            msg['Subject'] = f"Re: {original_subject}"
            
            # Add reply body
            body = self.reply_message
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            with self.connect_smtp() as server:
                text = msg.as_string()
                server.sendmail(self.config['email'], recipient, text)
            
            logging.info(f"Auto-reply sent to {recipient}")
            return True
            
        except Exception as e:
            logging.error(f"Failed to send reply to {recipient}: {e}")
            return False
    
    def extract_email_address(self, sender_field):
        """Extract clean email address from sender field."""
        try:
            # Handle formats like "Name <email@domain.com>" or just "email@domain.com"
            if '<' in sender_field and '>' in sender_field:
                start = sender_field.find('<') + 1
                end = sender_field.find('>')
                return sender_field[start:end].strip()
            else:
                return sender_field.strip()
        except:
            return sender_field
    
    def should_reply(self, sender_email):
        """Determine if we should send an auto-reply to this sender."""
        # Don't reply to our own emails
        if sender_email.lower() == self.config['email'].lower():
            return False
        
        # Don't reply to common automated email addresses
        no_reply_patterns = [
            'noreply', 'no-reply', 'donotreply', 'do-not-reply',
            'mailer-daemon', 'postmaster', 'bounce', 'notification'
        ]
        
        sender_lower = sender_email.lower()
        for pattern in no_reply_patterns:
            if pattern in sender_lower:
                return False
        
        return True
    
    def monitor_emails(self):
        """Main monitoring loop."""
        logging.info("Starting email auto-reply monitoring...")
        
        while True:
            try:
                # Connect to email server
                with self.connect_imap() as mail:
                    # Get unread emails
                    email_ids = self.get_unread_emails(mail)
                    
                    for email_id in email_ids:
                        # Skip if already processed
                        email_id_str = email_id.decode()
                        if email_id_str in self.processed_emails:
                            continue
                        
                        # Parse email
                        email_info = self.parse_email(mail, email_id)
                        if not email_info:
                            continue
                        
                        # Extract sender email
                        sender_email = self.extract_email_address(email_info['sender'])
                        
                        # Check if we should reply
                        if self.should_reply(sender_email):
                            # Send auto-reply
                            if self.send_reply(sender_email, email_info['subject']):
                                logging.info(f"Processed email from {sender_email}")
                            else:
                                logging.error(f"Failed to send reply to {sender_email}")
                        else:
                            logging.info(f"Skipping auto-reply to {sender_email}")
                        
                        # Mark as processed
                        self.processed_emails.add(email_id_str)
                
                # Wait before checking again
                logging.info(f"Waiting {self.config.get('check_interval', 30)} seconds before next check...")
                time.sleep(self.config.get('check_interval', 30))
                
            except KeyboardInterrupt:
                logging.info("Auto-reply system stopped by user")
                break
            except Exception as e:
                logging.error(f"Error in monitoring loop: {e}")
                logging.info("Waiting 60 seconds before retrying...")
                time.sleep(60)

def main():
    """Main function to run the auto-reply system."""
    try:
        auto_reply = AutoEmailReply()
        auto_reply.monitor_emails()
    except Exception as e:
        logging.error(f"Failed to start auto-reply system: {e}")
        print(f"Error: {e}")
        print("Please check your configuration file and try again.")

if __name__ == "__main__":
    main()