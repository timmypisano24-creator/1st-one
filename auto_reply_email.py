#!/usr/bin/env python3
"""
Automatic Email Reply System
Monitors an email inbox and automatically sends a reply to new emails.
"""

import imaplib
import smtplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time
import json
import os
from datetime import datetime

class AutoEmailReply:
    def __init__(self, config_file='config.json'):
        """Initialize the auto-reply system with configuration."""
        self.load_config(config_file)
        self.replied_emails = set()
        self.load_replied_emails()
        
    def load_config(self, config_file):
        """Load email configuration from JSON file."""
        if not os.path.exists(config_file):
            print(f"Config file '{config_file}' not found. Creating template...")
            self.create_config_template(config_file)
            print(f"Please edit '{config_file}' with your email credentials.")
            exit(1)
            
        with open(config_file, 'r') as f:
            config = json.load(f)
            
        self.email_address = config['email_address']
        self.password = config['password']
        self.imap_server = config['imap_server']
        self.imap_port = config.get('imap_port', 993)
        self.smtp_server = config['smtp_server']
        self.smtp_port = config.get('smtp_port', 587)
        self.reply_message = config.get('reply_message', 'Have a great day!')
        self.check_interval = config.get('check_interval_seconds', 60)
        
    def create_config_template(self, config_file):
        """Create a template configuration file."""
        template = {
            "email_address": "your_email@gmail.com",
            "password": "your_app_password",
            "imap_server": "imap.gmail.com",
            "imap_port": 993,
            "smtp_server": "smtp.gmail.com",
            "smtp_port": 587,
            "reply_message": "Have a great day!",
            "check_interval_seconds": 60,
            "notes": {
                "gmail": "Use App Password from https://myaccount.google.com/apppasswords",
                "outlook": "imap: outlook.office365.com, smtp: smtp-mail.outlook.com:587",
                "yahoo": "imap: imap.mail.yahoo.com, smtp: smtp.mail.yahoo.com:587"
            }
        }
        with open(config_file, 'w') as f:
            json.dump(template, f, indent=4)
            
    def load_replied_emails(self):
        """Load the list of already replied email IDs."""
        if os.path.exists('replied_emails.txt'):
            with open('replied_emails.txt', 'r') as f:
                self.replied_emails = set(line.strip() for line in f)
                
    def save_replied_email(self, email_id):
        """Save an email ID to the replied list."""
        self.replied_emails.add(email_id)
        with open('replied_emails.txt', 'a') as f:
            f.write(f"{email_id}\n")
            
    def connect_imap(self):
        """Connect to the IMAP server."""
        try:
            mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            mail.login(self.email_address, self.password)
            return mail
        except Exception as e:
            print(f"Error connecting to IMAP server: {e}")
            return None
            
    def send_reply(self, to_address, subject, original_message_id=None):
        """Send an auto-reply email."""
        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = to_address
            msg['Subject'] = f"Re: {subject}" if not subject.startswith('Re:') else subject
            
            if original_message_id:
                msg['In-Reply-To'] = original_message_id
                msg['References'] = original_message_id
            
            body = self.reply_message
            msg.attach(MIMEText(body, 'plain'))
            
            # Connect to SMTP server and send
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_address, self.password)
            server.send_message(msg)
            server.quit()
            
            print(f"✓ Sent auto-reply to: {to_address}")
            return True
            
        except Exception as e:
            print(f"Error sending reply to {to_address}: {e}")
            return False
            
    def process_inbox(self):
        """Check inbox and reply to new emails."""
        mail = self.connect_imap()
        if not mail:
            return
            
        try:
            mail.select('inbox')
            
            # Search for all unread emails
            status, messages = mail.search(None, 'UNSEEN')
            
            if status != 'OK':
                print("No messages found.")
                return
                
            email_ids = messages[0].split()
            
            if not email_ids:
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] No new emails")
                return
                
            print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Found {len(email_ids)} new email(s)")
            
            for email_id in email_ids:
                email_id_str = email_id.decode()
                
                # Skip if already replied
                if email_id_str in self.replied_emails:
                    continue
                    
                # Fetch the email
                status, msg_data = mail.fetch(email_id, '(RFC822)')
                
                if status != 'OK':
                    continue
                    
                # Parse the email
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        
                        # Extract email details
                        from_address = email.utils.parseaddr(msg['From'])[1]
                        subject = msg['Subject'] or '(No Subject)'
                        message_id = msg.get('Message-ID')
                        
                        # Don't reply to yourself
                        if from_address.lower() == self.email_address.lower():
                            print(f"Skipping own email from: {from_address}")
                            self.save_replied_email(email_id_str)
                            continue
                        
                        print(f"\nProcessing email from: {from_address}")
                        print(f"Subject: {subject}")
                        
                        # Send auto-reply
                        if self.send_reply(from_address, subject, message_id):
                            self.save_replied_email(email_id_str)
                            
        except Exception as e:
            print(f"Error processing inbox: {e}")
            
        finally:
            try:
                mail.close()
                mail.logout()
            except:
                pass
                
    def run(self):
        """Main loop to continuously monitor and reply to emails."""
        print("="*60)
        print("Automatic Email Reply System - Running")
        print("="*60)
        print(f"Email: {self.email_address}")
        print(f"Reply message: \"{self.reply_message}\"")
        print(f"Check interval: {self.check_interval} seconds")
        print(f"Press Ctrl+C to stop")
        print("="*60)
        
        try:
            while True:
                self.process_inbox()
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            print("\n\nStopping auto-reply system...")
            print("Goodbye!")
            

def main():
    """Main entry point."""
    auto_reply = AutoEmailReply('config.json')
    auto_reply.run()


if __name__ == '__main__':
    main()