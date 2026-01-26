import streamlit as st
import pandas as pd
from inshorts import getNews

# Set page config
st.set_page_config(
    page_title="Inshorts News",
    page_icon="📰",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .news-card {
        padding: 20px;
        border-radius: 10px;
        background-color: #f0f2f6;
        margin-bottom: 20px;
    }
    .news-title {
        font-size: 20px;
        font-weight: bold;
        margin-bottom: 10px;
        color: #1f2937;
    }
    .news-meta {
        font-size: 14px;
        color: #6b7280;
        margin-bottom: 10px;
    }
    .news-content {
        font-size: 16px;
        line-height: 1.6;
        color: #374151;
    }
    .stButton button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
st.sidebar.title("Inshorts News 📰")
st.sidebar.markdown("---")

categories = {
    "All News": "all",
    "National": "national",
    "Business": "business",
    "Sports": "sports",
    "World": "world",
    "Politics": "politics",
    "Technology": "technology",
    "Startup": "startup",
    "Entertainment": "entertainment",
    "Miscellaneous": "miscellaneous",
    "Hatke": "hatke",
    "Science": "science",
    "Automobile": "automobile"
}

selected_category_name = st.sidebar.radio(
    "Select Category",
    list(categories.keys())
)

selected_category = categories[selected_category_name]

# Main Content
st.title(f"{selected_category_name}")

if 'news_cache' not in st.session_state:
    st.session_state.news_cache = {}

def load_news(category):
    with st.spinner('Fetching latest news...'):
        return getNews(category)

if st.sidebar.button("Refresh News"):
    st.cache_data.clear()

news_data = load_news(selected_category)

if news_data['success']:
    for item in news_data['data']:
        with st.container():
            col1, col2 = st.columns([1, 2])

            with col1:
                st.image(item['imageUrl'], use_container_width=True)

            with col2:
                st.markdown(f"<div class='news-title'>{item['title']}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='news-meta'>By {item['author']} | {item['date']} at {item['time']}</div>", unsafe_allow_html=True)
                st.markdown(f"<div class='news-content'>{item['content']}</div>", unsafe_allow_html=True)
                st.markdown(f"[Read More]({item['readMoreUrl']})", unsafe_allow_html=True)

            st.markdown("---")
else:
    st.error(f"Failed to fetch news: {news_data.get('error', 'Unknown error')}")

# Footer
st.markdown("---")
st.markdown("Created with ❤️ using Streamlit and Inshorts API")
