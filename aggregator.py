"""
Aggregator module: Fetches, cleans, and pre-filters articles exclusively for actionable PM utility.
Includes noise rejection heuristics and history tracking.
"""

import os
import json
import time
import datetime
import calendar
import logging
from typing import List, Dict, Optional, Set
from concurrent.futures import ThreadPoolExecutor, as_completed
import feedparser
import requests
from bs4 import BeautifulSoup

from sources import SOURCES
from config import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

SEEN_CACHE_FILE = "seen_articles.json"


def load_seen_urls() -> Set[str]:
    """Loads previously processed article URLs from cache."""
    if os.path.exists(SEEN_CACHE_FILE):
        try:
            with open(SEEN_CACHE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return set(data.get("seen_urls", []))
        except Exception:
            return set()
    return set()


def save_seen_urls(urls: Set[str]):
    """Saves seen URLs to cache (keeps last 500)."""
    try:
        url_list = list(urls)[-500:]
        with open(SEEN_CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump({"seen_urls": url_list, "updated_at": datetime.datetime.now().isoformat()}, f, indent=2)
    except Exception as e:
        logger.warning(f"Could not save seen URLs cache: {e}")


HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
}

# ==========================================
# PRE-FILTERING GATEKEEPER: Zero-Tolerance Noise Keywords
# ==========================================
import re

# Precise regex patterns to avoid false positives on legitimate PM words
NOISE_PATTERNS = [
    # Lawsuits and legal battles
    r"\b(sues|sued|suing|lawsuit|lawsuits|alleging|copyright infringement|patent dispute)\b",
    
    # Pure financial deals & VC debt
    r"\b(raises \$|raised \$|secures \$|seed round|series [a-d]|debt facility|ipo filing|quarterly earnings)\b",
    
    # Course promos & discounts
    r"\b(discount code|coupon code|upgrade for \$|buy my course|enroll in the cohort)\b",
]

COMPILED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in NOISE_PATTERNS]


def clean_html(raw_html: str) -> str:
    """Strips HTML tags and compresses whitespace."""
    if not raw_html:
        return ""
    try:
        soup = BeautifulSoup(raw_html, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg", "button"]):
            tag.decompose()
        text = soup.get_text(separator=" ")
        return " ".join(text.split())
    except Exception:
        return raw_html[:1500]


def is_noise_article(title: str, summary: str) -> bool:
    """Pre-filtering Gatekeeper: Returns True if article matches noise regex."""
    content = f"{title} {summary[:400]}"
    for pattern in COMPILED_PATTERNS:
        if pattern.search(content):
            return True
    return False


def parse_published_date(entry) -> Optional[datetime.datetime]:
    """Extracts published date as a timezone-aware UTC datetime."""
    for attr in ("published_parsed", "updated_parsed", "created_parsed"):
        parsed_time = getattr(entry, attr, None)
        if parsed_time:
            try:
                timestamp = calendar.timegm(parsed_time)
                return datetime.datetime.fromtimestamp(timestamp, tz=datetime.timezone.utc)
            except Exception:
                pass
    return None


def fetch_single_feed(source: Dict[str, str], seen_urls: Set[str], hours_back: int) -> List[Dict]:
    """Fetches, parses, and filters a single source feed."""
    name = source["name"]
    url = source["url"]
    pillar = source.get("pillar", "PM Craft")
    feed_type = source.get("type", "rss")
    
    # Flexible cutoff: At least 7 days back to ensure we don't miss weekly essays (Lenny, SVPG)
    effective_hours = max(hours_back, 168)  # 7 days buffer
    cutoff_time = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=effective_hours)
    articles = []

    try:
        req_headers = dict(HEADERS)
        if feed_type == "reddit_rss":
            req_headers["User-Agent"] = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (PM-Intelligence-Bot/2.0)"

        response = requests.get(url, headers=req_headers, timeout=12)
        if response.status_code != 200:
            return []

        feed = feedparser.parse(response.content)
        if not feed.entries:
            return []

        for entry in feed.entries[:config.MAX_ARTICLES_PER_FEED]:
            title = entry.get("title", "").strip()
            link = entry.get("link", "").strip()

            if not title or not link:
                continue

            # Extract rich summary/body (up to 2000 chars for deeper PM context)
            raw_summary = ""
            if "content" in entry and entry.content:
                raw_summary = entry.content[0].get("value", "")
            if not raw_summary:
                raw_summary = entry.get("summary", "") or entry.get("description", "")
            
            clean_summary = clean_html(raw_summary)

            # PRE-FILTER GATEKEEPER: Discard noise before anything else
            if is_noise_article(title, clean_summary):
                logger.info(f"🚫 [PRE-FILTER DISCARDED]: '{title}' (Noise/Lawsuit/Finance)")
                continue

            if len(clean_summary) > 2000:
                clean_summary = clean_summary[:2000] + "..."

            pub_dt = parse_published_date(entry)
            
            # Check cutoff
            if pub_dt and pub_dt < cutoff_time:
                continue

            articles.append({
                "title": title,
                "link": link,
                "source": name,
                "pillar": pillar,
                "summary": clean_summary,
                "published": pub_dt.strftime("%Y-%m-%d %H:%M UTC") if pub_dt else "Recent",
                "published_dt": pub_dt or datetime.datetime.now(datetime.timezone.utc)
            })

    except Exception as e:
        logger.debug(f"Error fetching {name}: {e}")

    return articles


def fetch_all_sources(hours_back: Optional[int] = None, max_workers: int = 8, ignore_cache: bool = False) -> List[Dict]:
    """
    Fetches all configured high-signal sources concurrently.
    Deduplicates and returns recent, noise-free PM articles.
    """
    if hours_back is None:
        hours_back = config.FETCH_HOURS_BACK

    seen_urls = set() if ignore_cache else load_seen_urls()
    logger.info(f"Starting ingestion from {len(SOURCES)} curated PM sources...")
    
    all_articles: List[Dict] = []
    current_session_links = set()

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_source = {
            executor.submit(fetch_single_feed, src, seen_urls, hours_back): src for src in SOURCES
        }

        for future in as_completed(future_to_source):
            try:
                articles = future.result()
                for art in articles:
                    link = art["link"]
                    if link not in current_session_links:
                        current_session_links.add(link)
                        all_articles.append(art)
            except Exception as e:
                logger.error(f"Error processing feed: {e}")

    # Sort newest first
    all_articles.sort(key=lambda x: x["published_dt"], reverse=True)
    logger.info(f"Ingested {len(all_articles)} high-signal, noise-filtered PM articles.")
    return all_articles


if __name__ == "__main__":
    results = fetch_all_sources(hours_back=48, ignore_cache=True)
    print(f"\n--- Ingested {len(results)} Curated Articles ---")
    for a in results[:10]:
        print(f"[{a['pillar']}] {a['source']}: {a['title']}")
