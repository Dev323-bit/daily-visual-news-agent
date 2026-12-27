import html
import streamlit as st
from fetch_news import FEEDS, fetch_articles
from summarize import generate_captions

# 1. Page config
st.set_page_config(
    page_title="Daily Visual News",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# 2. Modern Aesthetic CSS + Hover Animations + Responsive Grid
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Deep midnight ambient background */
.stApp {
    background:
        radial-gradient(circle at 15% 10%, rgba(56, 139, 253, 0.14), transparent 35%),
        radial-gradient(circle at 85% 5%, rgba(163, 113, 247, 0.14), transparent 35%),
        #090d16;
    color: #f0f6fc;
}

/* Tighten top padding & center content */
.block-container {
    padding-top: 1.6rem;
    padding-bottom: 3rem;
    max-width: 1220px;
}

/* Hide default Streamlit chrome for a cleaner app look */
#MainMenu, footer, header {
    visibility: hidden;
}

/* Hero Banner */
.hero-wrap {
    padding: 1.2rem 1.4rem;
    margin-bottom: 1.2rem;
    border-radius: 20px;
    background: rgba(22, 27, 38, 0.65);
    border: 1px solid rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
}

.live-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #7ee787;
    background: rgba(63, 185, 80, 0.12);
    border: 1px solid rgba(63, 185, 80, 0.3);
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    margin-bottom: 0.45rem;
}

.live-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #3fb950;
    box-shadow: 0 0 8px #3fb950;
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.5; transform: scale(0.85); }
}

.hero-title {
    margin: 0;
    font-size: clamp(1.55rem, 3vw, 2.15rem);
    font-weight: 800;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #ffffff 0%, #9ecbff 55%, #d2a8ff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero-sub {
    margin: 0.2rem 0 0 0;
    font-size: 0.92rem;
    color: #9aa4b2;
}

.stats-chip {
    font-size: 0.8rem;
    font-weight: 600;
    color: #c9d1d9;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    padding: 0.45rem 0.9rem;
    border-radius: 12px;
}

/* Style Streamlit Refresh Button */
.stButton > button {
    border-radius: 12px;
    border: 1px solid rgba(88, 166, 255, 0.35);
    background: linear-gradient(135deg, rgba(31, 111, 235, 0.28), rgba(110, 64, 201, 0.28));
    color: #ffffff;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    border-color: #58a6ff;
    background: linear-gradient(135deg, rgba(31, 111, 235, 0.55), rgba(110, 64, 201, 0.55));
    transform: translateY(-2px);
    box-shadow: 0 8px 20px rgba(31, 111, 235, 0.25);
}

/* Responsive Pinterest / Instagram Grid */
.feed-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1.35rem;
    margin-top: 1.1rem;
}

@media (max-width: 980px) {
    .feed-grid {
        grid-template-columns: repeat(2, 1fr);
        gap: 1.1rem;
    }
}

@media (max-width: 620px) {
    .feed-grid {
        grid-template-columns: 1fr;
        gap: 1rem;
    }
    .hero-wrap {
        padding: 1rem;
    }
}

/* Fade-in animation */
@keyframes cardEnter {
    from { opacity: 0; transform: translateY(14px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* Modern Glass Card */
.news-card {
    background: rgba(20, 25, 36, 0.85);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 18px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    text-decoration: none !important;
    color: inherit !important;
    box-shadow: 0 6px 22px rgba(0, 0, 0, 0.35);
    transition:
        transform 0.28s cubic-bezier(0.22, 1, 0.36, 1),
        border-color 0.28s ease,
        box-shadow 0.28s ease,
        background 0.28s ease;
    animation: cardEnter 0.45s ease both;
}

.news-card:hover {
    transform: translateY(-7px);
    border-color: rgba(121, 184, 255, 0.55);
    background: rgba(25, 32, 46, 0.96);
    box-shadow:
        0 18px 36px rgba(0, 0, 0, 0.5),
        0 0 0 1px rgba(88, 166, 255, 0.2);
}

/* Thumbnail wrapper clips zoomed image cleanly */
.thumb-wrap {
    position: relative;
    width: 100%;
    height: 215px;
    overflow: hidden;
    background: #161b26;
}

.news-thumb {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}

.news-card:hover .news-thumb {
    transform: scale(1.07);
}

/* Subtle bottom gradient overlay on image */
.thumb-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(
        to bottom,
        rgba(9, 13, 22, 0.12) 0%,
        rgba(9, 13, 22, 0) 45%,
        rgba(20, 25, 36, 0.72) 100%
    );
    pointer-events: none;
}

/* Fallback banner when an image is missing or fails to load */
.news-thumb-fallback {
    width: 100%;
    height: 100%;
    background: linear-gradient(135deg, #1f6feb 0%, #6e40c9 60%, #b346b8 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.15rem;
    font-weight: 800;
    color: rgba(255, 255, 255, 0.95);
    letter-spacing: 0.04em;
    transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}

.news-card:hover .news-thumb-fallback {
    transform: scale(1.05);
}

/* Floating glass topic badge inside thumbnail */
.topic-badge {
    position: absolute;
    top: 12px;
    left: 12px;
    z-index: 2;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    padding: 0.28rem 0.72rem;
    border-radius: 999px;
    color: #f0f6fc;
    background: rgba(13, 17, 23, 0.62);
    border: 1px solid rgba(255, 255, 255, 0.2);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
}

/* Card content body */
.news-body {
    padding: 1rem 1.1rem 1.1rem 1.1rem;
    display: flex;
    flex-direction: column;
    gap: 0.5rem;
    flex-grow: 1;
}

.news-caption {
    font-size: 1.02rem;
    font-weight: 700;
    line-height: 1.4;
    color: #f5f8fc;
    margin: 0;
}

.news-headline {
    font-size: 0.8rem;
    color: #8b949e;
    line-height: 1.4;
    margin: 0;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

.read-more {
    margin-top: auto;
    padding-top: 0.65rem;
    font-size: 0.82rem;
    font-weight: 700;
    color: #79c0ff;
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    transition: color 0.2s ease;
}

.read-more .arrow {
    display: inline-block;
    transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1);
}

.news-card:hover .read-more {
    color: #a5d6ff;
}

.news-card:hover .read-more .arrow {
    transform: translateX(5px);
}
</style>
""",
    unsafe_allow_html=True,
)


# 3. Cached loader (30 min) so filtering & scrolling don't waste Gemini calls
@st.cache_data(ttl=1800, show_spinner=False)
def load_feed(selected_topics: tuple[str, ...], per_topic: int) -> list[dict]:
    articles = fetch_articles(selected_topics=list(selected_topics), limit_per_topic=per_topic)
    enriched = []
    batch_size = 10
    for i in range(0, len(articles), batch_size):
        chunk = articles[i : i + batch_size]
        enriched.extend(generate_captions(chunk))
    return enriched


# --- Hero Header ---
st.markdown(
    """
<div class="hero-wrap">
<div>
<div class="live-badge"><span class="live-dot"></span>Live AI Visual Feed</div>
<h1 class="hero-title">Daily Visual News</h1>
<p class="hero-sub">Scroll visual stories with punchy AI 1-liners. Tap any card to read the original article.</p>
</div>
<div class="stats-chip">28 Topics · Phone Ready</div>
</div>
""",
    unsafe_allow_html=True,
)

# --- Controls Bar ---
all_topics = list(FEEDS.keys())
default_topics = ["AI", "Technology", "World", "India", "Cricket", "Science"]

c1, c2, c3 = st.columns([4.2, 1.4, 1.1])
with c1:
    chosen_topics = st.multiselect(
        "Topics",
        options=all_topics,
        default=default_topics,
        placeholder="Choose topics (up to 28)...",
    )
with c2:
    per_topic = st.slider("Per topic", min_value=1, max_value=6, value=3)
with c3:
    st.write("")
    st.write("")
    if st.button("↻ Refresh Feed", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

search_query = st.text_input(
    "Filter stories",
    placeholder="Search loaded stories (e.g. ISRO, IPL, Gemini, phone)...",
    label_visibility="collapsed",
)

if not chosen_topics:
    st.info("Pick at least one topic above to load your feed.")
    st.stop()

# --- Fetch + Summarize ---
with st.spinner("Curating your visual feed and writing AI captions..."):
    items = load_feed(tuple(sorted(chosen_topics)), per_topic)

# Instant client-side search filter (uses zero API calls)
if search_query.strip():
    q = search_query.strip().lower()
    items = [
        it for it in items
        if q in it.get("title", "").lower()
        or q in it.get("caption", "").lower()
        or q in it.get("topic", "").lower()
    ]

st.caption(f"Showing **{len(items)}** stories across **{len(chosen_topics)}** topics")

if not items:
    st.warning("No stories matched your search. Clear the search box or pick more topics.")
    st.stop()

# --- Render Modern Responsive Cards ---
cards_html = ['<div class="feed-grid">']
for idx, item in enumerate(items):
    topic = html.escape(item.get("topic", "News"))
    caption = html.escape(item.get("caption", item.get("title", "")))
    title = html.escape(item.get("title", ""))
    link = html.escape(item.get("link", "#"))
    image = item.get("image", "")
    delay = min(idx * 0.04, 0.45)

    # Hide duplicate grey subtitle if AI fell back to the exact same headline
    headline_html = (
        f'<p class="news-headline">{title}</p>'
        if title.strip().lower() != caption.strip().lower()
        else ""
    )

    if image:
        safe_img = html.escape(image)
        media_html = (
            f'<img class="news-thumb" src="{safe_img}" alt="{topic}" '
            f'loading="lazy" referrerpolicy="no-referrer" '
            f'onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\';" />'
            f'<div class="news-thumb-fallback" style="display:none;">{topic}</div>'
        )
    else:
        media_html = f'<div class="news-thumb-fallback">{topic}</div>'

    cards_html.append(
        f'<a class="news-card" style="animation-delay:{delay:.2f}s;" '
        f'href="{link}" target="_blank" rel="noopener noreferrer">'
        f'<div class="thumb-wrap">'
        f'{media_html}'
        f'<div class="thumb-overlay"></div>'
        f'<span class="topic-badge">{topic}</span>'
        f'</div>'
        f'<div class="news-body">'
        f'<p class="news-caption">{caption}</p>'
        f'{headline_html}'
        f'<span class="read-more">Read full article <span class="arrow">→</span></span>'
        f'</div>'
        f'</a>'
    )
cards_html.append("</div>")

st.markdown("".join(cards_html), unsafe_allow_html=True)
