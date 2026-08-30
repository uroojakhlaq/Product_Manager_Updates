"""
Configuration manager for the PM Daily Insights Agent.
Loads environment variables and sets defaults.
"""

import os
from typing import List
from dotenv import load_dotenv

# Load .env file if present
load_dotenv()


class Config:
    # LLM Settings
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "").strip()
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-3.6-flash").strip()

    # Time window for articles (7 days ensures weekly publications like Lenny and SVPG are included)
    FETCH_HOURS_BACK: int = int(os.getenv("FETCH_HOURS_BACK", "168"))
    MAX_ARTICLES_PER_FEED: int = int(os.getenv("MAX_ARTICLES_PER_FEED", "10"))
    MAX_ARTICLES_FOR_SYNTHESIS: int = int(os.getenv("MAX_ARTICLES_FOR_SYNTHESIS", "60"))

    # Telegram Notification Settings
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    TELEGRAM_CHAT_ID: str = os.getenv("TELEGRAM_CHAT_ID", "").strip()

    # Email Notification Settings (Gmail SMTP / Standard SMTP)
    SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com").strip()
    SMTP_PORT: int = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER: str = os.getenv("SMTP_USER", "").strip()
    SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "").strip()
    EMAIL_TO: str = os.getenv("EMAIL_TO", "").strip()

    # Active notification channels: e.g. "telegram,email,file" or "file"
    NOTIFICATION_CHANNELS: List[str] = [
        c.strip().lower()
        for c in os.getenv("NOTIFICATION_CHANNELS", "file").split(",")
        if c.strip()
    ]

    # Output directory for markdown digests
    OUTPUT_DIR: str = os.getenv("OUTPUT_DIR", "digests")


config = Config()
