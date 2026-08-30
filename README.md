# 🎯 PM & Agentic AI Daily Intelligence Agent

An automated, 100% free daily intelligence agent for Product Managers and AI Builders. It continuously monitors high-signal industry sources across **5 pillars**, uses Google Gemini to filter fluff and extract actionable PM frameworks, and delivers a morning executive briefing via **Telegram**, **Email**, and local Markdown files.

---

## 🌟 The 5 Ingestion Pillars

1. **🛠️ Core PM Craft & Strategy:** Lenny's Newsletter, SVPG (Marty Cagan), Elena Verna, Aakash Gupta, Mind The Product, Stratechery, Reddit `r/ProductManagement` & `r/startups`.
2. **🤖 Agentic AI & AI PM:** Latent Space (Swyx), Dr. Marily Nika (AI Product Academy), The Agentic PM, Nathan Lambert (Interconnects), Every, Peter Yang, Simon Willison, Chip Huyen, LangChain Blog, UX Collective.
3. **🏢 Big Tech Engineering & Product:** Netflix, Stripe, Airbnb, Spotify, Meta Engineering, Google AI.
4. **🔬 Frontier AI Labs:** OpenAI, Hugging Face, Cohere, TechCrunch AI.
5. **🌐 Cross-Industry AI Verticals:** MIT Tech Review, Ethan Mollick (One Useful Thing), VentureBeat Enterprise AI.

---

## 🚀 Quickstart (Run Locally in 2 Minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment (Optional for Testing)
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Add your **free** Google Gemini API Key from [Google AI Studio](https://aistudio.google.com/app/apikey).

### 3. Run the Pipeline
```bash
# Run a quick test (fetches recent articles and generates a local digest preview)
python main.py --test

# Run full pipeline with custom hours
python main.py --hours 36 --dry-run
```

---

## 📬 Free Notification Channels Setup

### Option A: Telegram Bot (Recommended for Mobile Push Alerts)
1. Open Telegram and search for `@BotFather`.
2. Send `/newbot` and follow the instructions to get your **Bot Token**.
3. Start a chat with your new bot and send any message (e.g., "hello").
4. Visit `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates` in your browser to find your `"id"` under `chat` (this is your `TELEGRAM_CHAT_ID`).
5. Add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` to your `.env` (or GitHub Secrets).

### Option B: Email via Gmail (100% Free)
1. Go to your [Google Account Security Settings](https://myaccount.google.com/apppasswords).
2. Create an **App Password** (e.g. name it "PM Agent").
3. Set `SMTP_USER=your_email@gmail.com`, `SMTP_PASSWORD=your_16_char_app_password`, and `EMAIL_TO=recipient@gmail.com`.

---

## ☁️ 100% Free Cloud Automation (GitHub Actions)

You do **not** need a paid server. GitHub Actions will run this script automatically every morning for $0.

1. Create a new repository on GitHub (public or private) and push this codebase:
   ```bash
   git init
   git add .
   git commit -m "Initial commit of PM Daily Insights Agent"
   git remote add origin https://github.com/YOUR_USERNAME/pm-daily-agent.git
   git push -u origin main
   ```
2. In your GitHub repository, go to **Settings > Secrets and variables > Actions**.
3. Add the following **Repository Secrets**:
   - `GEMINI_API_KEY`: Your Gemini API Key (from AI Studio)
   - `TELEGRAM_BOT_TOKEN`: (Optional)
   - `TELEGRAM_CHAT_ID`: (Optional)
   - `SMTP_USER`: (Optional)
   - `SMTP_PASSWORD`: (Optional)
   - `EMAIL_TO`: (Optional)
   - `NOTIFICATION_CHANNELS`: `telegram,email,file` (or whichever you enabled)

4. The agent will automatically run every day at **02:00 UTC (07:30 AM IST)**. You can also trigger it manually anytime under the **Actions** tab by clicking **Run workflow**.

---

## ⚙️ Customizing Sources & Output

- **Add New Feeds:** Edit [sources.py](file:///e:/my%20agent/sources.py) to add any Substack, Medium, or RSS URL.
- **Modify Prompt / Framework:** Edit `SYSTEM_PROMPT` in [synthesizer.py](file:///e:/my%20agent/synthesizer.py) to change the briefing format or extraction rubric.
