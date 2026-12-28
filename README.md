# 📰 Daily Visual News Agent

A phone-ready, Pinterest/Instagram-style AI news feed built with **Python**, **Streamlit**, and the **Google Gemini API**. It pulls live articles across **28 topics**, extracts article thumbnails, and uses Gemini to generate punchy 1-liner captions explaining why each story matters.

> **Live Demo:** (https://daily-visual-news-agent-nfunoki7shydocmafbasv2.streamlit.app/)

---

## ✨ Features

- **Modern Visual Feed:** Responsive card grid — 3 columns on desktop, 2 on tablet, and a single-column Instagram-style scroll feed on phones.
- **28 Live Topics:** Covers World, India, Tamil Nadu, Politics, AI, AI Research, Technology, Gadgets, Science, Space, Business, Markets, Startups, Cricket, Football, F1, Tennis, Gaming, Entertainment, Music, Travel, Health, Education, and more.
- **Smart Thumbnail Extraction:** Pulls images from RSS metadata (`media_thumbnail`, `media_content`, `enclosures`, embedded `<img>` tags) and falls back to peeking at the article's `og:image` / `twitter:image` preview tag, with a clean gradient fallback card if none exist.
- **Batched AI 1-Liner Captions:** Uses **`gemini-3.5-flash-lite`** via the official `google-genai` SDK to summarize batches of 10 articles in a single API call, returning structured JSON captions.
- **Fast & Resilient Fetching:** Uses `ThreadPoolExecutor` to fetch multiple RSS feeds in parallel with timeouts and per-feed error handling so one slow site never crashes the app.
- **API-Friendly Caching & Instant Search:** Caches results for 30 minutes (`@st.cache_data`) and filters loaded stories instantly by keyword without making extra Gemini API calls.
- **Graceful Fallbacks:** If the AI API hits a rate limit or fails, the app cleanly falls back to the original headline instead of crashing.
- **Direct Original Links:** Tapping any card opens the full original article in a new tab.

---

## 🛠️ Tech Stack

| Layer | Tool |
| --- | --- |
| **Language** | Python 3 |
| **News Fetching** | `feedparser`, `concurrent.futures.ThreadPoolExecutor`, `urllib` |
| **AI Summarization** | Google Gemini API (`google-genai` SDK, `gemini-3.5-flash-lite`) |
| **UI / Frontend** | Streamlit + custom responsive CSS (glassmorphic dark theme + hover animations) |
| **Config & Security** | `python-dotenv` (`.env` kept out of Git via `.gitignore`) |

---

## 📁 Project Structure

```text
daily-visual-news-agent/
├── app.py              # Streamlit UI, responsive card grid, caching, and search
├── fetch_news.py       # 28 RSS feeds, parallel fetching, HTML cleanup, thumbnail extraction
├── summarize.py        # Batched Gemini API caption generator with JSON parsing & fallback
├── requirements.txt    # Python dependencies
├── .gitignore          # Excludes .env, .venv, and cache files
└── README.md           # Project documentation
```

---

## 🚀 How to Run Locally

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/Dev323-bit/daily-visual-news-agent.git](https://github.com/Dev323-bit/daily-visual-news-agent.git)
   cd daily-visual-news-agent
   ```

2. **Create and activate a virtual environment:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - **Mac / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add your free Gemini API key:**
   Get a free key from [Google AI Studio](https://aistudio.google.com/), then create a `.env` file in the project root:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

5. **Run the app:**
   ```bash
   streamlit run app.py
   ```
   Open `http://localhost:8501` in your browser.

---

## 🌐 Deploying to Streamlit Community Cloud

1. Push this repository to GitHub (make sure `.env` is **not** uploaded).
2. Go to [share.streamlit.io](https://share.streamlit.io/), select your repo, and set the main file path to `app.py`.
3. Under **Advanced settings → Secrets**, add:
   ```toml
   GEMINI_API_KEY = "your_api_key_here"
   ```
4. Click **Deploy** to get your live, phone-friendly URL.

---

## 🔒 Privacy & Safety Notes

- API keys are loaded strictly from `.env` (local) or Streamlit Secrets (cloud) and excluded from version control via `.gitignore`.
- All scraped titles, captions, and URLs are escaped with `html.escape()` before rendering into HTML cards.

---

## 🔮 Future Improvements

- Save favorite articles / bookmarks across sessions.
- Add multi-provider LLM fallback (e.g., OpenRouter / Groq) when a single free tier hits rate limits.
- Add a scheduled morning digest via email or Telegram.
