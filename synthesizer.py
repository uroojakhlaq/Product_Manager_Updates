"""
Synthesizer module: Uses Gemini 3.6 Flash to extract deep, battle-tested Product Management frameworks.
Produces a comprehensive 2-Tier Daily Intelligence Briefing:
Tier 1: Deep Dive Masterclasses (8-10 Full PM Frameworks)
Tier 2: Rapid PM Signals & Quick Takes (12-18 One-Liner Takeaways across all remaining sources)
"""

import json
import logging
from typing import List, Dict, Optional
import requests
from config import config

logger = logging.getLogger(__name__)


SYSTEM_PROMPT = """You are an elite Chief Product Officer and AI Product Strategy Advisor.
Your job is to read candidate essays, case studies, and engineering breakdowns from world-class PMs, founders, and AI builders, and synthesize a comprehensive, high-utility "Daily Executive PM Briefing".

STRICT PM FILTERING & STRUCTURE GUIDELINES:
1. REJECT: General news, company gossip, funding rumors, course promotions, and generic listicles.
2. ORGANIZE THE BRIEFING INTO 2 RICH TIERS:

==================================================
TIER 1: DEEP DIVE MASTERCLASSES (Select 6 to 9 top pieces across categories)
==================================================
Group these under clear section headers:
- 🏛️ Pillar 1: Core PM Craft, Discovery & Strategy
- 🤖 Pillar 2: Agentic AI, AI PM & AI UX
- 🏢 Pillar 3: Big Tech Architecture & Scaling

Format EACH Deep Dive insight EXACTLY like this:
### [EMOJI] [Action-Oriented Insight Title]
- **Source:** [Source Name](URL)
- 🎯 **The Real-World PM Problem:** What concrete operational, strategic, or UX challenge was solved?
- 🧠 **The Framework / Playbook:** Explain the exact step-by-step methodology, mental model, or metric breakdown (mention specific metrics like CAC/LTV/retention, architecture patterns like RAG/evals/human-in-the-loop, or prioritization models).
- ⚠️ **Tradeoffs & When NOT to Use:** What are the edge cases, risks, or failure modes?
- 🛠️ **Tomorrow's PM Action Item:** 1 specific exercise, question, or PRD change a PM can execute right away.

==================================================
TIER 2: ⚡ RAPID SIGNALS & QUICK TAKES (10 to 15 bullet points)
==================================================
Synthesize the remaining noteworthy articles into crisp 1-2 sentence tactical takeaways with clickable source links:
- **[Source Name - Article Title](URL):** 1 punchy sentence explaining the core product or strategy takeaway.

START THE ENTIRE BRIEFING WITH:
# 🎯 Daily Executive PM & Agentic Intelligence Briefing
## ⚡ Executive Synthesis (Top 3 Macro Shifts for PMs Today)
3 high-impact bullet points summarizing the overarching strategic patterns across today's intelligence.
"""


def format_articles_for_prompt(articles: List[Dict]) -> str:
    """Formats raw article metadata and rich excerpts for the LLM."""
    formatted = []
    for i, a in enumerate(articles, 1):
        summary_snippet = a.get("summary", "")[:1200]
        formatted.append(
            f"[{i}] Title: {a.get('title')}\n"
            f"    Author/Source: {a.get('source')} ({a.get('pillar')})\n"
            f"    Link: {a.get('link')}\n"
            f"    Date: {a.get('published')}\n"
            f"    Content Excerpt: {summary_snippet}\n"
        )
    return "\n".join(formatted)


def synthesize_with_gemini(articles: List[Dict], api_key: Optional[str] = None, model: Optional[str] = None) -> str:
    """
    Calls Google Gemini to generate the comprehensive 2-Tier PM digest.
    Includes automatic fallback models if the configured model is deprecated.
    """
    key = api_key or config.GEMINI_API_KEY
    if not key or key == "your_gemini_api_key_here":
        logger.warning("No valid GEMINI_API_KEY found. Generating structured fallback.")
        return generate_offline_fallback(articles)

    primary_model = model or config.GEMINI_MODEL
    candidate_models = [primary_model]
    for fallback in ["gemini-3.6-flash", "gemini-flash-latest", "gemini-2.5-flash"]:
        if fallback not in candidate_models:
            candidate_models.append(fallback)

    prompt_content = f"""Here are today's candidate articles ({len(articles)} total) from top PM publications, tech blogs, and practitioner forums:

{format_articles_for_prompt(articles)}

Analyze these articles and synthesize today's Comprehensive 2-Tier Daily Executive PM Briefing adhering strictly to the format and guidelines.
"""

    for target_model in candidate_models:
        # Try google-genai SDK first
        try:
            from google import genai
            client = genai.Client(api_key=key)
            response = client.models.generate_content(
                model=target_model,
                contents=prompt_content,
                config={
                    "system_instruction": SYSTEM_PROMPT,
                    "temperature": 0.3,
                }
            )
            if response.text:
                logger.info(f"Successfully generated digest using model '{target_model}'.")
                return response.text
        except Exception as sdk_err:
            logger.warning(f"SDK call with model '{target_model}' failed ({sdk_err}), trying REST/fallback...")

        # Direct REST API fallback
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{target_model}:generateContent?key={key}"
            payload = {
                "contents": [{"parts": [{"text": f"{SYSTEM_PROMPT}\n\n{prompt_content}"}]}],
                "generationConfig": {"temperature": 0.3}
            }
            res = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=90)
            if res.status_code == 200:
                data = res.json()
                candidates = data.get("candidates", [])
                if candidates and "content" in candidates[0]:
                    parts = candidates[0]["content"].get("parts", [])
                    if parts:
                        logger.info(f"Successfully generated digest via REST using model '{target_model}'.")
                        return parts[0].get("text", "")
            else:
                logger.warning(f"REST call with model '{target_model}' returned HTTP {res.status_code}")
        except Exception as e:
            logger.warning(f"REST call exception for model '{target_model}': {e}")

    return generate_offline_fallback(articles)


def generate_offline_fallback(articles: List[Dict]) -> str:
    """Generates clean markdown digest when LLM API is unavailable."""
    output = [
        "# 🚀 Daily PM & Agentic Intelligence Briefing",
        "\n> [!NOTE]\n> *Compiled from {count} curated PM sources.*\n".format(count=len(articles)),
        "## 📌 Curated PM Highlights\n"
    ]

    for a in articles[:15]:
        output.append(f"### 🔹 [{a['pillar']}] [{a['title']}]({a['link']})")
        output.append(f"- **Source:** {a['source']} | *{a.get('published', '')}*")
        if a.get("summary"):
            output.append(f"- **Summary:** {a['summary'][:350]}...")
        output.append("")

    return "\n".join(output)
