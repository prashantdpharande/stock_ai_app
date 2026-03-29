# 📈 StockSage AI
### AI-Driven Stock Price Prediction & Portfolio Analyzer

> XGBoost · Ollama LLM · Upstox API · Streamlit

---

## 🚀 Features

| Feature | Details |
|---|---|
| **Stock Prediction** | XGBoost model trained on-the-fly with 50+ technical indicators |
| **Multi-Step Forecast** | 1–10 day price forecasts with 90% confidence intervals |
| **Portfolio Analysis** | Live Upstox holdings, P&L, allocation, risk metrics |
| **News Sentiment** | RSS-based NLP sentiment from Yahoo Finance, ET, MoneyControl |
| **AI Agent** | Local Ollama LLM for analysis, commentary, Q&A |
| **Privacy-First** | No external AI API calls — all LLM inference is local |

---

## 📁 Project Structure

```
stock_ai_app/
├── app.py                        # Main Streamlit entry point
├── requirements.txt              # Python dependencies
├── .streamlit/
│   └── config.toml               # Streamlit dark theme config
├── pages/
│   ├── prediction.py             # Stock prediction page
│   ├── portfolio.py              # Portfolio analysis page
│   ├── sentiment.py              # News sentiment page
│   └── settings.py               # Settings & config page
├── models/
│   └── xgb_predictor.py          # XGBoost model + feature engineering
├── utils/
│   ├── upstox_client.py          # Upstox API v2/v3 client
│   ├── ollama_agent.py           # Ollama LLM agentic framework
│   ├── news_sentiment.py         # RSS news fetch + NLP scoring
│   └── charts.py                 # Plotly chart utilities
└── components/
    ├── sidebar.py                 # Navigation sidebar
    ├── header.py                  # App header
    └── styles.css                 # Global dark terminal CSS
```

---

## ⚙️ Installation

### Prerequisites
- Python 3.10+
- pip

### 1. Clone / extract the project
```bash
cd stock_ai_app
```

### 2. Create virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate        # Linux/macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Ollama (for AI analysis)
```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh     # Linux/macOS
# Windows: download from https://ollama.com/download

# Pull a language model (pick one)
ollama pull llama3.2      # 2GB — fast, good quality
ollama pull mistral       # 4GB — balanced
ollama pull llama3.1      # 8GB — best quality

# Ollama starts automatically. Verify:
curl http://localhost:11434/api/tags
```

### 5. Run the application
```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501**

---

## 🔑 Upstox API Setup

### Getting Your Access Token

1. Register at [Upstox Developer Portal](https://upstox.com/developer)
2. Create a new application
3. Set redirect URL to `http://localhost` (for local testing)
4. Complete the OAuth 2.0 flow:

```python
# Step 1: Get authorization URL
auth_url = (
    "https://api.upstox.com/v2/login/authorization/dialog"
    f"?response_type=code&client_id={YOUR_API_KEY}"
    f"&redirect_uri=http://localhost"
)
# Open this URL in browser and authorize

# Step 2: Exchange code for token
import requests
resp = requests.post("https://api.upstox.com/v2/login/authorization/token", data={
    "code": "<code_from_redirect>",
    "client_id": "<your_api_key>",
    "client_secret": "<your_api_secret>",
    "redirect_uri": "http://localhost",
    "grant_type": "authorization_code",
})
access_token = resp.json()["access_token"]
```

5. Paste the `access_token` in the StockSage sidebar
6. Note: Tokens expire daily and must be refreshed

### Demo Mode
No token? The app runs in **demo mode** with synthetic but realistic data for all stocks.

---

## 🧠 Model Architecture

### Feature Engineering (50+ indicators)

**Trend**
- SMA 5/10/20/50, EMA 5/10/20/50
- MACD, MACD Signal, MACD Histogram

**Momentum**
- RSI (14), Stochastic K/D (14, 21)
- Rate of Change (5, 10, 20 periods)

**Volatility**
- Bollinger Bands (width, position)
- ATR (14), Historical Volatility (10, 20)

**Volume**
- Volume ratio, OBV, VWAP, VWAP distance

**Price Action**
- High-Low ratio, body/shadow ratios
- Price vs. SMA distance (5/10/20/50)
- Lag returns (1/2/3/5/10 days)

**Seasonal**
- Day of week, day of month, month

### XGBoost Configuration
```python
XGBRegressor(
    n_estimators=300,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    reg_alpha=0.1,
    reg_lambda=1.0,
    early_stopping_rounds=30,
)
```

### Training Strategy
- **Split**: 80% train / 20% validation (time-series order preserved)
- **Target**: Next N-day closing price (regression)
- **Metrics**: R², MAPE
- **Confidence**: Derived from validation MAPE

---

## 🤖 Ollama LLM Agent

The agentic framework (`utils/ollama_agent.py`) provides:

| Method | Purpose |
|---|---|
| `analyze_prediction()` | Commentary on XGBoost forecast |
| `analyze_portfolio()` | Portfolio health & rebalancing advice |
| `analyze_sentiment()` | News sentiment interpretation |
| `answer_question()` | Free-form Q&A with market context |
| `stream_response()` | Token streaming for real-time output |

When Ollama is unavailable, the agent gracefully falls back to setup instructions.

---

## 📰 News Sentiment

Sources (RSS feeds):
- Yahoo Finance (symbol-specific)
- Economic Times Markets
- MoneyControl Business
- Business Standard Markets

Scoring: Domain-specific financial lexicon with intensifier and negation handling.  
Output: Score ∈ [−1, +1] | Label: Positive / Neutral / Negative

---

## 🔒 Privacy & Security

- Access tokens stored in Streamlit session state (in-memory only, never on disk)
- LLM inference runs locally via Ollama (no data sent to OpenAI/Anthropic/etc.)
- No telemetry or analytics collected
- All network calls go directly to Upstox and RSS providers

---

## ⚠️ Disclaimer

This software is provided for **educational and informational purposes only**.  
Stock price predictions are probabilistic estimates and **should not** be used as the sole
basis for investment decisions. The authors are not responsible for any financial losses.  
Always consult a **SEBI-registered investment advisor** before making investment decisions.

---

## 🛠️ Troubleshooting

| Issue | Solution |
|---|---|
| `ModuleNotFoundError: xgboost` | `pip install xgboost` |
| Ollama connection refused | `ollama serve` or check URL in settings |
| Upstox 401 Unauthorized | Token expired — refresh via OAuth |
| Empty candlestick chart | Symbol not found — check NSE symbol spelling |
| Slow prediction | Reduce history days or use 'Daily' interval |

---

*Built with ❤️ using open-source tools.*
