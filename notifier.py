"""
Notifier module: Dispatches digests to Telegram, Email (HTML/Text), and local Markdown files.
"""

import os
import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from typing import List, Dict
import requests
from config import config

logger = logging.getLogger(__name__)


def save_to_file(digest_text: str, output_dir: str = "digests") -> str:
    """Saves the digest markdown file locally."""
    os.makedirs(output_dir, exist_ok=True)
    filename = f"digest_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.md"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(digest_text)
    logger.info(f"Digest successfully saved locally to {filepath}")
    return filepath


def send_telegram_message(text: str) -> bool:
    """Sends digest to a Telegram chat via Bot API."""
    bot_token = config.TELEGRAM_BOT_TOKEN
    chat_id = config.TELEGRAM_CHAT_ID

    if not bot_token or not chat_id:
        logger.warning("Telegram Bot Token or Chat ID not configured. Skipping Telegram notification.")
        return False

    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    # Telegram max message length is 4096 chars. Split safely.
    chunks = []
    if len(text) <= 3900:
        chunks = [text]
    else:
        # Split by section headers or double newlines
        paragraphs = text.split("\n\n")
        current_chunk = ""
        for p in paragraphs:
            if len(current_chunk) + len(p) + 2 < 3800:
                current_chunk += ("\n\n" + p if current_chunk else p)
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                # If a single paragraph is enormous, hard split it
                if len(p) > 3800:
                    for i in range(0, len(p), 3800):
                        chunks.append(p[i:i+3800])
                    current_chunk = ""
                else:
                    current_chunk = p
        if current_chunk:
            chunks.append(current_chunk)

    success = True
    for chunk in chunks:
        try:
            # Try Markdown first
            res = requests.post(url, json={
                "chat_id": chat_id,
                "text": chunk,
                "parse_mode": "Markdown",
                "disable_web_page_preview": True
            }, timeout=15)
            
            # If markdown parse fails (e.g. unescaped characters), fallback to plain text
            if res.status_code != 200:
                res = requests.post(url, json={
                    "chat_id": chat_id,
                    "text": chunk,
                    "disable_web_page_preview": True
                }, timeout=15)
                
            if res.status_code != 200:
                logger.error(f"Telegram send error: HTTP {res.status_code} - {res.text}")
                success = False
        except Exception as e:
            logger.error(f"Exception sending to Telegram: {e}")
            success = False

    if success:
        logger.info("Successfully dispatched digest to Telegram.")
    return success


def markdown_to_simple_html(md_text: str) -> str:
    """Converts key markdown elements to styled HTML for email."""
    html_lines = []
    in_list = False

    for line in md_text.split("\n"):
        stripped = line.strip()
        if stripped.startswith("# "):
            html_lines.append(f"<h1 style='color: #1a202c; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px;'>{stripped[2:]}</h1>")
        elif stripped.startswith("## "):
            html_lines.append(f"<h2 style='color: #2b6cb0; margin-top: 24px;'>{stripped[3:]}</h2>")
        elif stripped.startswith("### "):
            html_lines.append(f"<h3 style='color: #2d3748; background: #f7fafc; padding: 8px 12px; border-left: 4px solid #3182ce; border-radius: 4px; margin-top: 20px;'>{stripped[4:]}</h3>")
        elif stripped.startswith("- ") or stripped.startswith("* "):
            content = stripped[2:]
            # Replace bold markers
            while "**" in content:
                content = content.replace("**", "<strong>", 1).replace("**", "</strong>", 1)
            html_lines.append(f"<li style='margin-bottom: 6px; line-height: 1.5; color: #4a5568;'>{content}</li>")
        elif stripped.startswith("> "):
            html_lines.append(f"<blockquote style='background: #ebf8ff; border-left: 4px solid #4299e1; padding: 10px 14px; margin: 12px 0; color: #2c5282; font-style: italic;'>{stripped[2:]}</blockquote>")
        elif stripped == "":
            html_lines.append("<br/>")
        else:
            content = stripped
            while "**" in content:
                content = content.replace("**", "<strong>", 1).replace("**", "</strong>", 1)
            html_lines.append(f"<p style='color: #4a5568; line-height: 1.5;'>{content}</p>")

    body_content = "\n".join(html_lines)
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
    </head>
    <body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; max-width: 680px; margin: 0 auto; padding: 24px 16px; background-color: #ffffff;">
        {body_content}
        <hr style="border: 0; border-top: 1px solid #e2e8f0; margin-top: 32px;"/>
        <p style="font-size: 12px; color: #a0aec0; text-align: center;">Generated automatically by your PM Daily Insights Agent</p>
    </body>
    </html>
    """


def send_email_digest(digest_text: str) -> bool:
    """Sends digest as a formatted email via SMTP (e.g. Gmail)."""
    if not config.SMTP_USER or not config.SMTP_PASSWORD or not config.EMAIL_TO:
        logger.warning("Email credentials (SMTP_USER, SMTP_PASSWORD, EMAIL_TO) not configured. Skipping email.")
        return False

    subject = f"🎯 Daily PM & Agentic Intelligence Briefing - {datetime.now().strftime('%b %d, %Y')}"
    
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = config.SMTP_USER
    msg["To"] = config.EMAIL_TO

    # Attach plain text and HTML
    part1 = MIMEText(digest_text, "plain", "utf-8")
    part2 = MIMEText(markdown_to_simple_html(digest_text), "html", "utf-8")
    msg.attach(part1)
    msg.attach(part2)

    try:
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT, timeout=20) as server:
            server.starttls()
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.sendmail(config.SMTP_USER, [config.EMAIL_TO], msg.as_string())
        logger.info(f"Successfully dispatched digest email to {config.EMAIL_TO}")
        return True
    except Exception as e:
        logger.error(f"Failed to send email via SMTP: {e}")
        return False


def dispatch_notifications(digest_text: str, channels: List[str]) -> Dict[str, bool]:
    """Dispatches the digest to all requested channels."""
    results = {}
    
    # Always save local markdown backup
    filepath = save_to_file(digest_text, config.OUTPUT_DIR)
    results["file"] = True

    if "telegram" in channels:
        results["telegram"] = send_telegram_message(digest_text)

    if "email" in channels:
        results["email"] = send_email_digest(digest_text)

    return results
