"""
Main entry point for the Daily PM & Agentic Intelligence Agent.
"""

import sys
import argparse
import logging
from config import config
from aggregator import fetch_all_sources
from synthesizer import synthesize_with_gemini
from notifier import dispatch_notifications

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def run_pipeline(hours_back: int = 36, channels: list = None, dry_run: bool = False):
    """Executes the ingestion -> synthesis -> distribution pipeline."""
    if channels is None:
        channels = config.NOTIFICATION_CHANNELS

    logger.info("==================================================")
    logger.info("  🚀 STARTING PM DAILY INTELLIGENCE AGENT")
    logger.info("==================================================")

    # 1. Ingest Articles
    articles = fetch_all_sources(hours_back=hours_back)
    if not articles:
        logger.warning(f"No new articles found in the past {hours_back} hours. Trying with 72-hour window fallback...")
        articles = fetch_all_sources(hours_back=72)
        if not articles:
            logger.info("No articles found even after fallback. Exiting.")
            return

    # Cap articles for synthesis to prevent token limit overflows
    articles_for_synthesis = articles[:config.MAX_ARTICLES_FOR_SYNTHESIS]
    logger.info(f"Passing {len(articles_for_synthesis)} top candidate articles to LLM synthesis...")

    # 2. Synthesize with Gemini
    digest_markdown = synthesize_with_gemini(articles_for_synthesis)

    # 3. Output preview to console
    print("\n" + "=" * 60)
    print("           TODAY'S PM INTELLIGENCE BRIEFING")
    print("=" * 60 + "\n")
    print(digest_markdown)
    print("\n" + "=" * 60 + "\n")

    # 4. Dispatch Notifications
    if dry_run:
        logger.info("Dry-run mode active. Saving markdown file locally without sending external notifications.")
        dispatch_notifications(digest_markdown, channels=["file"])
    else:
        results = dispatch_notifications(digest_markdown, channels=channels)
        logger.info(f"Dispatch summary: {results}")

    logger.info("Daily pipeline completed successfully.")


def main():
    parser = argparse.ArgumentParser(description="PM & Agentic AI Daily Intelligence Agent")
    parser.add_argument("--hours", type=int, default=config.FETCH_HOURS_BACK, help="Hours back to fetch articles (default: 36)")
    parser.add_argument("--channel", type=str, default=None, help="Comma-separated channels: file,telegram,email")
    parser.add_argument("--dry-run", action="store_true", help="Run ingestion and synthesis, save locally, but skip external email/telegram")
    parser.add_argument("--test", action="store_true", help="Test mode with a 72-hour window and local output only")
    
    args = parser.parse_args()

    channels = args.channel.split(",") if args.channel else config.NOTIFICATION_CHANNELS
    hours = 72 if args.test else args.hours
    dry_run = args.dry_run or args.test

    run_pipeline(hours_back=hours, channels=channels, dry_run=dry_run)


if __name__ == "__main__":
    main()
