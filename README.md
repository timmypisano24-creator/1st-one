# Automatic Email Reply System

This Python application automatically monitors your email inbox and sends a friendly auto-reply message saying "Thank you for your email! Have a great day! 😊" to anyone who emails you.

## Features

- 🔄 Continuous monitoring of your email inbox
- 📧 Automatic replies to new emails
- 🚫 Smart filtering to avoid replying to automated emails
- 📝 Logging of all activities
- ⚙️ Easy configuration through JSON file
- 🔒 Secure email authentication

## Quick Start

### 1. Configure Your Email Settings

Edit the `email_config.json` file with your email credentials:

```json
{
  "email": "your-email@gmail.com",
  "password": "your-app-password",
  "imap_server": "imap.gmail.com",
  "smtp_server": "smtp.gmail.com",
  "imap_port": 993,
  "smtp_port": 587,
  "check_interval": 30
}
```

### 2. Set Up Email Authentication

For Gmail users:
1. Enable 2-factor authentication on your Google account
2. Generate an App Password:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate a password for "Mail"
   - Use this app password in the config file (not your regular password)

For other email providers:
- Update the IMAP/SMTP server settings accordingly
- Outlook: `outlook.office365.com` (IMAP: 993, SMTP: 587)
- Yahoo: `imap.mail.yahoo.com`, `smtp.mail.yahoo.com` (IMAP: 993, SMTP: 587)

### 3. Run the Auto-Reply System

```bash
python3 auto_email_reply.py
```

The system will:
- Start monitoring your inbox every 30 seconds (configurable)
- Log all activities to `email_auto_reply.log`
- Send auto-replies to new emails
- Continue running until you stop it with Ctrl+C

## Configuration Options

| Setting | Description | Default |
|---------|-------------|---------|
| `email` | Your email address | Required |
| `password` | Your email password/app password | Required |
| `imap_server` | IMAP server for reading emails | Required |
| `smtp_server` | SMTP server for sending emails | Required |
| `imap_port` | IMAP port (usually 993 for SSL) | 993 |
| `smtp_port` | SMTP port (usually 587 for TLS) | 587 |
| `check_interval` | Seconds between inbox checks | 30 |

## Smart Filtering

The system automatically avoids sending replies to:
- Your own emails
- No-reply addresses (noreply@, do-not-reply@, etc.)
- System emails (mailer-daemon, postmaster, etc.)
- Bounce notifications

## Customizing the Reply Message

To change the auto-reply message, edit line 30 in `auto_email_reply.py`:

```python
self.reply_message = "Your custom message here!"
```

## Security Notes

- ⚠️ Never commit your `email_config.json` with real credentials to version control
- 🔐 Use app passwords instead of your main email password
- 🛡️ The system only reads new emails and sends replies - it doesn't store or forward email content

## Troubleshooting

### Common Issues

1. **Authentication Failed**
   - Ensure you're using an app password (not your regular password)
   - Check that 2FA is enabled for Gmail

2. **Connection Timeout**
   - Verify your internet connection
   - Check firewall settings
   - Confirm IMAP/SMTP server settings

3. **No Emails Detected**
   - Check that you have unread emails
   - Verify the inbox folder name (some providers use different names)

### Logs

Check `email_auto_reply.log` for detailed information about:
- Connection status
- Emails processed
- Errors and warnings
- System activities

## Running as a Service

To run the auto-reply system continuously:

### Linux/macOS (using screen)
```bash
screen -S email-auto-reply
python3 auto_email_reply.py
# Press Ctrl+A, then D to detach
```

### Windows (using Task Scheduler)
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (e.g., at startup)
4. Set action to start the Python script

## Support

If you encounter issues:
1. Check the log file for error messages
2. Verify your email provider's IMAP/SMTP settings
3. Ensure your credentials are correct
4. Test with a simple email client first

## License

This project is open source and available under the MIT License.