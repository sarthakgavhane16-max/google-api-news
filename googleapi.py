import streamlit as st
import feedparser
import pandas as pd
from datetime import datetime, timedelta

# -----------------------------
# APP CONFIG
# -----------------------------
st.set_page_config(page_title="F&O Stocks News", layout="wide")

# List of F&O stocks — extend as needed
FNO_STOCKS = [
    "HDFC Bank", "Reliance Industries", "ICICI Bank", "Infosys",
    "TCS", "Axis Bank", "State Bank of India", "Kotak Mahindra Bank",
    "Bajaj Finance", "ITC", "Larsen & Toubro", "Hindustan Unilever"
]

TIME_RANGES = {
    "Last 1 Week": 7,
    "Last 1 Month": 30,
    "Last 1 Year": 365
}


# -----------------------------
# FUNCTION: FETCH GOOGLE NEWS
# -----------------------------
def fetch_google_news(stock, days_back=7):
    query = f"{stock} stock news"
    feed_url = (
        f"https://news.google.com/rss/search?q={query.replace(' ', '+')}+when:1y&hl=en-IN&gl=IN&ceid=IN:en"
    )

    feed = feedparser.parse(feed_url)
    cutoff_date = datetime.now() - timedelta(days=days_back)
    news_items = []

    for entry in feed.entries:
        # Sometimes 'published_parsed' may be missing
        if not hasattr(entry, "published_parsed"):
            continue

        published = datetime(*entry.published_parsed[:6])
        if published >= cutoff_date:
            news_items.append({
                "Stock": stock,
                "Title": entry.title,
                "Published": published.strftime("%Y-%m-%d"),
                "Link": entry.link
            })

    return news_items


# -----------------------------
# STREAMLIT UI
# -----------------------------
st.title("📈 Google News for F&O Stocks")
st.write("Get Google News headlines for major F&O stocks in India (RSS feed-based).")

# Time range selection
time_option = st.radio("Select Time Range", list(TIME_RANGES.keys()))
days_back = TIME_RANGES[time_option]

# Stock selection
selected_stocks = st.multiselect(
    "Select F&O Stocks",
    FNO_STOCKS,
    default=["HDFC Bank", "Reliance Industries", "ICICI Bank"]
)

# Button to fetch news
if st.button("Fetch News"):
    all_news = []
    progress = st.progress(0)

    for i, stock in enumerate(selected_stocks):
        try:
            news = fetch_google_news(stock, days_back)
            all_news.extend(news)
        except Exception as e:
            st.error(f"Error fetching news for {stock}: {e}")
        progress.progress((i + 1) / len(selected_stocks))

    if all_news:
        df = pd.DataFrame(all_news)
        df = df.sort_values(by="Published", ascending=False)
        st.success(f"Found {len(df)} news articles for {len(selected_stocks)} stocks ({time_option})")
        st.dataframe(df, use_container_width=True)
    else:
        st.warning("No news found for selected criteria.")

st.markdown("---")
st.caption("🔹 Data Source: Google News RSS | Built with Streamlit and Python 🐍")

