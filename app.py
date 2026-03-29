"""
StockSage AI - Main Application Entry Point
AI-Driven Stock Price Prediction & Portfolio Analyzer
"""

import streamlit as st
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

st.set_page_config(
    page_title="StockSage AI",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://github.com/stocksage-ai",
        "About": "StockSage AI — Powered by XGBoost + Ollama LLM + Upstox API",
    },
)

# Inject global CSS
with open(os.path.join(os.path.dirname(__file__), "components", "styles.css")) as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

from components.sidebar import render_sidebar
from components.header import render_header
from pages import prediction, portfolio, sentiment, settings
from config import EnvConfig

# Initialize session state with defaults
if "ollama_url" not in st.session_state:
    st.session_state["ollama_url"] = EnvConfig.OLLAMA_BASE_URL
if "ollama_model" not in st.session_state:
    st.session_state["ollama_model"] = EnvConfig.OLLAMA_MODEL
if "ollama_timeout" not in st.session_state:
    st.session_state["ollama_timeout"] = EnvConfig.OLLAMA_TIMEOUT
if "access_token" not in st.session_state:
    st.session_state["access_token"] = EnvConfig.UPSTOX_ACCESS_TOKEN

render_header()
page = render_sidebar()

if page == "Stock Prediction":
    prediction.render()
elif page == "Portfolio Analysis":
    portfolio.render()
elif page == "News Sentiment":
    sentiment.render()
elif page == "Settings":
    settings.render()
