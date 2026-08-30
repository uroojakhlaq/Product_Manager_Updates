"""
Curated, high-signal feed catalog exclusively for Product Management & AI Builders.
Zero general news wires, zero funding/lawsuit feeds.
"""

from typing import List, Dict

SOURCES: List[Dict[str, str]] = [
    # ==========================================
    # 1. Top PM Craft, Leadership & Growth Thinkers
    # ==========================================
    {
        "name": "Lenny's Newsletter",
        "url": "https://www.lennysnewsletter.com/feed",
        "pillar": "PM Craft & Growth",
        "type": "rss"
    },
    {
        "name": "SVPG (Marty Cagan)",
        "url": "https://www.svpg.com/articles/feed/",
        "pillar": "Product Leadership",
        "type": "rss"
    },
    {
        "name": "Elena's Growth Scoop",
        "url": "https://elenaverna.substack.com/feed",
        "pillar": "PLG & Growth Strategy",
        "type": "rss"
    },
    {
        "name": "Product Growth (Aakash Gupta)",
        "url": "https://www.news.aakashg.com/feed",
        "pillar": "PM Case Studies & Frameworks",
        "type": "rss"
    },
    {
        "name": "Mind The Product",
        "url": "https://www.mindtheproduct.com/feed/",
        "pillar": "PM Craft & Discovery",
        "type": "rss"
    },
    {
        "name": "The Beautiful Mess (John Cutler)",
        "url": "https://cutlefish.substack.com/feed",
        "pillar": "Product Operations & Teams",
        "type": "rss"
    },
    {
        "name": "Bring the Donuts (Ken Norton)",
        "url": "https://www.bringthedonuts.com/feed.xml",
        "pillar": "PM Leadership & Culture",
        "type": "rss"
    },
    {
        "name": "Andrew Chen Blog",
        "url": "https://andrewchen.com/feed/",
        "pillar": "Network Effects & Growth",
        "type": "rss"
    },
    {
        "name": "Reddit r/ProductManagement",
        "url": "https://www.reddit.com/r/ProductManagement/top/.rss?t=week",
        "pillar": "Practitioner Debates & War Stories",
        "type": "reddit_rss"
    },

    # ==========================================
    # 2. Agentic AI, AI PM & AI UX
    # ==========================================
    {
        "name": "Latent Space (Swyx & Alessio)",
        "url": "https://www.latent.space/feed",
        "pillar": "AI Engineering & Architecture",
        "type": "rss"
    },
    {
        "name": "AI Product Academy (Dr. Marily Nika)",
        "url": "https://marily.substack.com/feed",
        "pillar": "AI PM Playbooks",
        "type": "rss"
    },
    {
        "name": "The Agentic PM (Marcin Floryan)",
        "url": "https://marcin.substack.com/feed",
        "pillar": "Agentic Workflows & Tooling",
        "type": "rss"
    },
    {
        "name": "Interconnects (Nathan Lambert)",
        "url": "https://interconnects.ai/feed",
        "pillar": "Frontier AI & Model Reasoning",
        "type": "rss"
    },
    {
        "name": "Every (Dan Shipper)",
        "url": "https://every.to/feed",
        "pillar": "AI Product Experiments & UX",
        "type": "rss"
    },
    {
        "name": "Peter Yang (Creator Economy / AI PM)",
        "url": "https://creatoreconomy.so/feed",
        "pillar": "AI UX & Product Teardowns",
        "type": "rss"
    },
    {
        "name": "Simon Willison's Weblog",
        "url": "https://simonwillison.net/atom/entries/",
        "pillar": "Practical LLM Implementations",
        "type": "rss"
    },
    {
        "name": "Chip Huyen's Blog",
        "url": "https://huyenchip.com/feed.xml",
        "pillar": "Production AI & Evals",
        "type": "rss"
    },
    {
        "name": "LangChain Blog",
        "url": "https://blog.langchain.dev/rss/",
        "pillar": "Multi-Agent Architectures & Evals",
        "type": "rss"
    },
    {
        "name": "UX Collective (Product & AI Design)",
        "url": "https://uxdesign.cc/feed",
        "pillar": "AI UX & Interaction Design",
        "type": "rss"
    },
    {
        "name": "One Useful Thing (Ethan Mollick)",
        "url": "https://www.oneusefulthing.org/feed",
        "pillar": "Real-World AI Application",
        "type": "rss"
    },

    # ==========================================
    # 3. Big Tech Product, Design & Architecture Teardowns
    # ==========================================
    {
        "name": "Netflix Tech Blog",
        "url": "https://netflixtechblog.com/feed",
        "pillar": "Scaling, Experimentation & A/B Testing",
        "type": "rss"
    },
    {
        "name": "Stripe Engineering",
        "url": "https://stripe.com/blog/feed.rss",
        "pillar": "API Design & Dev Experience",
        "type": "rss"
    },
    {
        "name": "Airbnb Tech Blog",
        "url": "https://medium.com/feed/airbnb-engineering",
        "pillar": "Marketplace & Design Systems",
        "type": "rss"
    },
    {
        "name": "Spotify Engineering",
        "url": "https://engineering.atspotify.com/feed/",
        "pillar": "Agile Delivery & Recommendation PM",
        "type": "rss"
    },
    {
        "name": "Linear Blog / Method",
        "url": "https://linear.app/blog/rss.xml",
        "pillar": "Product Craft & Execution Speed",
        "type": "rss"
    },
    {
        "name": "Engineering at Meta",
        "url": "https://engineering.fb.com/feed/",
        "pillar": "Infra & Open Source AI",
        "type": "rss"
    },
    {
        "name": "OpenAI News",
        "url": "https://openai.com/news/rss.xml",
        "pillar": "Frontier AI Releases",
        "type": "rss"
    }
]
