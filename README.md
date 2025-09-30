# Automatic Email Reply System

This Python script automatically monitors your email inbox and sends an auto-reply message "Have a great day!" to anyone who emails you.

## Features

- ✉️ Monitors your email inbox automatically
- 🤖 Sends automatic replies to new emails
- 📝 Customizable reply message
- 🔄 Tracks replied emails to avoid duplicate replies
- 🔒 Secure authentication using app passwords
- 🌐 Works with Gmail, Outlook, Yahoo, and other email providers

## Prerequisites

- Python 3.6 or higher (uses only standard library modules)
- Email account with IMAP/SMTP access enabled

## Setup Instructions

### Step 1: Install Python
Make sure you have Python 3 installed:
```bash
python3 --version
```

### Step 2: Configure Your Email

1. **Edit the `config.json` file** with your email credentials:

```json
{
    "email_address": "your_email@gmail.com",
    "password": "your_app_password",
    "imap_server": "imap.gmail.com",
    "imap_port": 993,
    "smtp_server": "smtp.gmail.com",
    "smtp_port": 587,
    "reply_message": "Have a great day!",
    "check_interval_seconds": 60
}
```

### Step 3: Get App Password (Important!)

**For Gmail:**
1. Enable 2-Step Verification on your Google Account
2. Go to: https://myaccount.google.com/apppasswords
3. Select "Mail" and your device
4. Copy the generated 16-character password
5. Use this password in `config.json` (NOT your regular Gmail password)

**For Outlook/Hotmail:**
- Use your regular Microsoft account password
- Make sure IMAP is enabled in settings
- Servers: `imap: outlook.office365.com`, `smtp: smtp-mail.outlook.com`

**For Yahoo:**
1. Generate app password at: https://login.yahoo.com/account/security
2. Servers: `imap: imap.mail.yahoo.com`, `smtp: smtp.mail.yahoo.com`

### Step 4: Run the Script

```bash
python3 auto_reply_email.py
```

The script will:
- Check your inbox every 60 seconds (configurable)
- Automatically reply to new emails with "Have a great day!"
- Keep track of emails it has replied to
- Run continuously until you stop it (Ctrl+C)

## Configuration Options

Edit `config.json` to customize:

- **email_address**: Your email address
- **password**: Your app password
- **reply_message**: The message to send (change "Have a great day!" to anything you want)
- **check_interval_seconds**: How often to check for new emails (default: 60 seconds)
- **imap_server/smtp_server**: Email server addresses
- **imap_port/smtp_port**: Server ports

## Example Usage

```bash
# Run the auto-reply system
python3 auto_reply_email.py

# Output:
============================================================
Automatic Email Reply System - Running
============================================================
Email: your_email@gmail.com
Reply message: "Have a great day!"
Check interval: 60 seconds
Press Ctrl+C to stop
============================================================

[2025-09-30 10:30:15] Found 2 new email(s)

Processing email from: friend@example.com
Subject: Hello!
✓ Sent auto-reply to: friend@example.com
```

## Running in Background (Linux/Mac)

To keep the script running continuously:

```bash
# Using nohup
nohup python3 auto_reply_email.py > auto_reply.log 2>&1 &

# Using screen
screen -S autoreply
python3 auto_reply_email.py
# Press Ctrl+A then D to detach

# Using systemd (create a service)
# See: https://www.freedesktop.org/software/systemd/man/systemd.service.html
```

## Files Created

- `config.json` - Your email configuration
- `replied_emails.txt` - Tracks which emails have been replied to (prevents duplicates)
- `auto_reply.log` - Log file (if running in background)

## Troubleshooting

**"Authentication failed"**
- Make sure you're using an app password, not your regular password
- Check that IMAP/SMTP access is enabled in your email settings

**"Connection refused"**
- Verify the IMAP/SMTP server addresses and ports
- Check your firewall/network settings

**Script not detecting emails**
- Check the `check_interval_seconds` setting
- Verify emails are arriving in your inbox (not spam)

**Replies being sent multiple times**
- Don't delete `replied_emails.txt` while the script is running
- Check that the file has proper write permissions

## Security Notes

⚠️ **Important Security Tips:**
- Never share your `config.json` file or commit it to version control
- Use app passwords instead of your main email password
- Keep Python and your system updated
- Run the script in a secure environment

## Stopping the Script

Press `Ctrl+C` to stop the auto-reply system gracefully.

If running in background:
```bash
# Find the process
ps aux | grep auto_reply_email.py

# Kill the process
kill <PID>
```

## Customization Ideas

You can modify the script to:
- Send different replies based on sender or subject
- Include the original sender's name in the reply
- Only reply during business hours
- Add HTML formatting to replies
- Filter which emails to reply to

## License

This is free and unencumbered software released into the public domain.

## Support

For issues or questions, check the script's error messages and the troubleshooting section above.

---

**Happy Auto-Replying! 😊**