"""
Synthesizer module: Uses Gemini 3.6 Flash to extract deep, battle-tested Product Management frameworks.
Produces a comprehensive 2-Tier Daily Intelligence Briefing:
Tier 1: Deep Dive Masterclasses (8-10 Full PM Frameworks)
Tier 2: Rapid PM Signals & Quick Takes (12-18 One-Liner Takeaways across all remaining sources)
"""

import json
import logging
import re
from typing import List, Dict, Optional, Tuple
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


_EXCLUDED_MODEL_KEYWORDS = (
    "embedding",
    "aqa",
    "imagen",
    "veo",
    "lyria",
    "tts",
    "native-audio",
    "live",
    "robotics",
    "computer-use",
    "deep-research",
    "customtools",
)

_STATIC_FREE_FALLBACKS = [
    "gemini-flash-latest",
    "gemini-pro-latest",
    "gemini-2.5-flash",
    "gemini-flash-lite-latest",
]


def _normalize_model_name(name: str) -> str:
    """Strips the 'models/' resource prefix if present."""
    return name.removeprefix("models/").strip()


def _parse_version_tuple(model_name: str) -> Tuple[int, ...]:
    """Extracts normalized numeric version components from a model name."""
    match = re.search(r"(?:gemini|gemma)-(\d+(?:\.\d+)*)", model_name)
    if not match:
        return ()
    parts = [int(part) for part in match.group(1).split(".")]
    if len(parts) == 1:
        parts.append(0)
    return tuple(parts)


def _model_tier_score(lower_name: str) -> int:
    """Ranks model capability tier within the same generation."""
    if "ultra" in lower_name:
        return 5
    if "pro" in lower_name:
        return 4
    if "lite" in lower_name or "nano" in lower_name:
        return 1
    if "flash" in lower_name:
        return 2
    # General / flagship variants without flash/lite/pro/ultra (e.g. gemini-4, hydrogen, etc.)
    return 3


def _fetch_available_models(api_key: str) -> List[Dict]:
    """Queries the Gemini API (SDK first, then REST) for available models."""
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        models = []
        for m in client.models.list():
            name = getattr(m, "name", "") or ""
            methods = getattr(m, "supported_actions", None) or []
            if name:
                models.append({"name": name, "methods": list(methods)})
        if models:
            return models
    except Exception as sdk_err:
        logger.warning(f"SDK model discovery failed ({sdk_err}), trying REST...")

    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}&pageSize=100"
        res = requests.get(url, timeout=30)
        if res.status_code == 200:
            data = res.json()
            return [
                {
                    "name": m.get("name", ""),
                    "methods": m.get("supportedGenerationMethods", []),
                }
                for m in data.get("models", [])
                if m.get("name")
            ]
        logger.warning(f"REST model discovery returned HTTP {res.status_code}")
    except Exception as rest_err:
        logger.warning(f"REST model discovery failed: {rest_err}")

    return []


def _rank_available_models(models: List[Dict]) -> List[str]:
    """Filters and ranks available text-generation Gemini/Gemma models, newest & best first."""
    candidates = []
    for entry in models:
        name = _normalize_model_name(entry.get("name", ""))
        lower = name.lower()
        methods = {str(m).lower() for m in entry.get("methods", [])}

        if lower.startswith("gemini-"):
            family_score = 2
        elif lower.startswith("gemma-"):
            family_score = 1
        else:
            continue

        if "generatecontent" not in methods:
            continue
        if any(kw in lower for kw in _EXCLUDED_MODEL_KEYWORDS):
            continue

        is_latest_alias = lower.endswith("-latest")
        is_stable = not any(tag in lower for tag in ("preview", "exp", "experimental"))
        version = _parse_version_tuple(lower)
        effective_version = version if version else ((3, 0) if is_latest_alias else (0, 0))
        tier_score = _model_tier_score(lower)

        # Prefer Gemini over Gemma, highest version, strongest tier (pro/flagship/flash), then stable releases.
        sort_key = (
            family_score,
            effective_version,
            tier_score,
            1 if is_stable else 0,
            1 if is_latest_alias else 0,
            lower,
        )
        candidates.append((sort_key, name))

    candidates.sort(key=lambda item: item[0], reverse=True)

    seen = set()
    ranked = []
    for _, name in candidates:
        if name not in seen:
            seen.add(name)
            ranked.append(name)
    return ranked


def discover_latest_free_models(api_key: str) -> List[str]:
    """Discovers available Gemini/Gemma models dynamically, with static fallbacks."""
    discovered = _rank_available_models(_fetch_available_models(api_key))
    for fallback in _STATIC_FREE_FALLBACKS:
        if fallback not in discovered:
            discovered.append(fallback)
    return discovered


def _generate_with_model(target_model: str, key: str, prompt_content: str) -> Optional[str]:
    """Attempts generation with a single model via SDK, then REST."""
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
                if parts and parts[0].get("text"):
                    logger.info(f"Successfully generated digest via REST using model '{target_model}'.")
                    return parts[0]["text"]
        else:
            logger.warning(f"REST call with model '{target_model}' returned HTTP {res.status_code}")
    except Exception as e:
        logger.warning(f"REST call exception for model '{target_model}': {e}")

    return None


def synthesize_with_gemini(articles: List[Dict], api_key: Optional[str] = None, model: Optional[str] = None) -> str:
    """
    Calls Google Gemini to generate the comprehensive 2-Tier PM digest.
    Automatically discovers and falls back to the latest available free Gemini model
    if the configured model is unavailable or deprecated.
    """
    key = api_key or config.GEMINI_API_KEY
    if not key or key == "your_gemini_api_key_here":
        logger.warning("No valid GEMINI_API_KEY found. Generating structured fallback.")
        return generate_offline_fallback(articles)

    primary_model = _normalize_model_name(model or config.GEMINI_MODEL)

    prompt_content = f"""Here are today's candidate articles ({len(articles)} total) from top PM publications, tech blogs, and practitioner forums:

{format_articles_for_prompt(articles)}

Analyze these articles and synthesize today's Comprehensive 2-Tier Daily Executive PM Briefing adhering strictly to the format and guidelines.
"""

    if primary_model:
        result = _generate_with_model(primary_model, key, prompt_content)
        if result:
            return result
        logger.warning(f"Configured model '{primary_model}' unavailable. Discovering latest free Gemini models...")

    for target_model in discover_latest_free_models(key):
        if target_model == primary_model:
            continue
        result = _generate_with_model(target_model, key, prompt_content)
        if result:
            return result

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
