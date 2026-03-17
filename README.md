# 📈 NextArc Finance Dashboard

> Real-time stock analysis & portfolio tracker — built by NextArc

---

## 🚀 Features

- **Single Stock Mode** — Candlestick charts, moving averages (MA7/21/50), volume, key metrics, risk analysis
- **Portfolio Tracker** — Multi-stock portfolio builder with normalised performance chart and allocation donut
- **Risk Metrics** — Annualised volatility, Sharpe ratio, max drawdown, total return
- **CSV Export** — Download raw OHLCV data for any stock
- **Dark theme** — Professional finance dashboard aesthetic

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| `Streamlit` | Dashboard framework |
| `yfinance` | Real-time stock data (Yahoo Finance) |
| `Plotly` | Interactive charts |
| `Pandas / NumPy` | Data processing & risk calculations |

---

## 💻 Run Locally

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/finance-dashboard.git
cd finance-dashboard

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

Visit `http://localhost:8501` in your browser.

---

## ☁️ Deploy to Streamlit Cloud (Free)

1. Push this repo to **GitHub**
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **"New app"**
4. Select your repo → set main file to `app.py`
5. Click **Deploy** — done! 🎉

Your dashboard will be live at:
`https://YOUR_USERNAME-finance-dashboard-app-XXXX.streamlit.app`

---

## 📊 Supported Tickers

- **US Stocks**: `AAPL`, `TSLA`, `MSFT`, `GOOGL`, `AMZN`
- **Nigerian Exchange (NGX)**: `DANGOTE.LG`, `MTNN.LG`, `ZENITH.LG`
- **Crypto**: `BTC-USD`, `ETH-USD`
- **Indices**: `^GSPC` (S&P 500), `^DJI` (Dow Jones)

---

## 📁 Project Structure

```
finance-dashboard/
├── app.py              ← Main Streamlit app
├── requirements.txt    ← Python dependencies
├── utils/
│   ├── data.py         ← Data fetching & risk calculations
│   └── charts.py       ← Plotly chart builders
└── README.md
```

---

*Built with ⚡ NextArc — Igniting Creativity, Inspiring Innovation*
