import streamlit as st
import pandas as pd
import numpy as np
from utils.data import (
    fetch_stock_data,
    fetch_stock_info,
    compute_moving_averages,
    compute_risk_metrics,
    build_portfolio_summary,
)
from utils.charts import (
    candlestick_chart,
    returns_distribution,
    portfolio_chart,
    sector_donut,
)

# ── PAGE CONFIG ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="NextArc Finance Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CUSTOM CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        background-color: #0F172A;
        color: #E2E8F0;
    }
    .metric-card {
        background: #1E293B;
        border-radius: 12px;
        padding: 18px 22px;
        border: 1px solid #334155;
    }
    .metric-label {
        font-size: 12px;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 26px;
        font-weight: 700;
        color: #E2E8F0;
    }
    .metric-delta-pos { color: #00C896; font-size: 14px; }
    .metric-delta-neg { color: #FF4B4B; font-size: 14px; }
    .brand-header {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        border-bottom: 1px solid #334155;
        padding: 10px 0 6px;
        margin-bottom: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        background: #1E293B;
        border-radius: 8px 8px 0 0;
        color: #94A3B8;
    }
    .stTabs [aria-selected="true"] {
        background: #334155;
        color: #E2E8F0;
    }
    div[data-testid="stSidebar"] {
        background-color: #1E293B;
    }
    .nextarc-tag {
        font-size: 11px;
        color: #00C896;
        letter-spacing: 0.1em;
        text-transform: uppercase;
    }
</style>
""", unsafe_allow_html=True)


# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="brand-header">
    <p class="nextarc-tag">⚡ NextArc — Igniting Creativity, Inspiring Innovation</p>
    <h1 style="margin:0; font-size:28px; font-weight:700;">📈 Finance Dashboard</h1>
    <p style="margin:0; color:#94A3B8; font-size:14px;">Real-time stock analysis & portfolio tracker</p>
</div>
""", unsafe_allow_html=True)


# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Settings")

    mode = st.radio("Mode", ["📊 Single Stock", "💼 Portfolio"], index=0)
    st.divider()

    period_map = {
        "1 Month": "1mo",
        "3 Months": "3mo",
        "6 Months": "6mo",
        "1 Year": "1y",
        "2 Years": "2y",
    }
    period_label = st.selectbox("Time Period", list(period_map.keys()), index=2)
    period = period_map[period_label]

    st.divider()
    st.markdown("**Moving Averages**")
    show_ma7  = st.checkbox("MA 7",  value=True)
    show_ma21 = st.checkbox("MA 21", value=True)
    show_ma50 = st.checkbox("MA 50", value=False)

    st.divider()
    st.markdown(
        "<small style='color:#94A3B8'>Data via Yahoo Finance · Built with NextArc</small>",
        unsafe_allow_html=True
    )


# ── HELPER: metric card ────────────────────────────────────────────────────────
def metric_card(label, value, delta=None, prefix="", suffix=""):
    delta_html = ""
    if delta is not None:
        cls = "metric-delta-pos" if delta >= 0 else "metric-delta-neg"
        arrow = "▲" if delta >= 0 else "▼"
        delta_html = f'<p class="{cls}">{arrow} {abs(delta):.2f}%</p>'
    st.markdown(f"""
    <div class="metric-card">
        <p class="metric-label">{label}</p>
        <p class="metric-value">{prefix}{value}{suffix}</p>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MODE 1 — SINGLE STOCK
# ══════════════════════════════════════════════════════════════════════════════
if "📊 Single Stock" in mode:

    ticker_input = st.text_input(
        "🔍 Enter Stock Ticker",
        value="AAPL",
        placeholder="e.g. AAPL, TSLA, DANGOTE.LG, MTNN.LG",
        help="Use .LG suffix for Nigerian Exchange stocks (e.g. DANGOTE.LG)"
    ).strip().upper()

    if ticker_input:
        with st.spinner(f"Fetching data for {ticker_input}..."):
            df, err = fetch_stock_data(ticker_input, period=period)
            info, _ = fetch_stock_info(ticker_input)

        if err or df is None:
            st.error(f"❌ Could not fetch data: {err}")
            st.info("💡 Try tickers like: AAPL, MSFT, TSLA, GOOGL, DANGOTE.LG, MTNN.LG")
            st.stop()

        # Compute MAs
        windows = []
        if show_ma7:  windows.append(7)
        if show_ma21: windows.append(21)
        if show_ma50: windows.append(50)
        df = compute_moving_averages(df, windows=windows)

        # ── COMPANY INFO BAR ──────────────────────────────────────────────────
        company_name = info.get("longName", ticker_input)
        exchange     = info.get("exchange", "—")
        currency     = info.get("currency", "USD")
        sector       = info.get("sector", "—")
        industry     = info.get("industry", "—")

        st.markdown(f"""
        <div style="background:#1E293B; border-radius:10px; padding:14px 20px;
                    border:1px solid #334155; margin-bottom:16px;">
            <h3 style="margin:0; font-size:20px;">{company_name}
                <span style="font-size:13px; color:#94A3B8; font-weight:400;">
                ({ticker_input} · {exchange})
                </span>
            </h3>
            <span style="color:#94A3B8; font-size:13px;">
                {sector} · {industry} · {currency}
            </span>
        </div>
        """, unsafe_allow_html=True)

        # ── KEY METRICS ───────────────────────────────────────────────────────
        risk = compute_risk_metrics(df)
        latest_close = df["Close"].iloc[-1]
        prev_close   = info.get("previousClose", df["Close"].iloc[-2])
        day_change   = ((latest_close - prev_close) / prev_close) * 100

        market_cap = info.get("marketCap", None)
        mktcap_str = f"{market_cap/1e9:.1f}B" if market_cap else "—"

        pe = info.get("trailingPE", None)
        pe_str = f"{pe:.1f}x" if pe else "—"

        c1, c2, c3, c4, c5 = st.columns(5)
        with c1: metric_card("Current Price", f"{latest_close:.2f}", delta=day_change, prefix=f"{currency} ")
        with c2: metric_card("Market Cap", mktcap_str, prefix=f"{currency} ")
        with c3: metric_card("P/E Ratio", pe_str)
        with c4: metric_card("Volatility", f"{risk['volatility']}%")
        with c5: metric_card("Sharpe Ratio", risk['sharpe_ratio'])

        st.markdown("<br>", unsafe_allow_html=True)

        # ── TABS ──────────────────────────────────────────────────────────────
        tab1, tab2, tab3 = st.tabs(["🕯️ Price Chart", "📉 Returns", "📋 Raw Data"])

        with tab1:
            fig = candlestick_chart(df, ticker_input)
            st.plotly_chart(fig, use_container_width=True)

        with tab2:
            col_a, col_b = st.columns([3, 1])
            with col_a:
                fig2 = returns_distribution(df, ticker_input)
                st.plotly_chart(fig2, use_container_width=True)
            with col_b:
                st.markdown("#### 📊 Risk Summary")
                st.markdown(f"""
                | Metric | Value |
                |---|---|
                | Total Return | `{risk['total_return']}%` |
                | Annualised Vol | `{risk['volatility']}%` |
                | Sharpe Ratio | `{risk['sharpe_ratio']}` |
                | Max Drawdown | `{risk['max_drawdown']}%` |
                """)

        with tab3:
            st.dataframe(
                df[["Open", "High", "Low", "Close", "Volume"]].tail(50).sort_index(ascending=False),
                use_container_width=True,
            )
            st.download_button(
                "⬇️ Download CSV",
                data=df.to_csv().encode("utf-8"),
                file_name=f"{ticker_input}_{period}.csv",
                mime="text/csv",
            )


# ══════════════════════════════════════════════════════════════════════════════
# MODE 2 — PORTFOLIO TRACKER
# ══════════════════════════════════════════════════════════════════════════════
else:
    st.markdown("### 💼 Portfolio Builder")
    st.markdown(
        "<small style='color:#94A3B8'>Enter up to 5 tickers and their portfolio weights</small>",
        unsafe_allow_html=True
    )

    # Default portfolio
    default_tickers  = ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN"]
    default_weights  = [0.30, 0.25, 0.20, 0.15, 0.10]

    cols = st.columns(5)
    tickers, weights = [], []
    for i, col in enumerate(cols):
        with col:
            t = st.text_input(f"Ticker {i+1}", value=default_tickers[i]).strip().upper()
            w = st.number_input(f"Weight {i+1}", min_value=0.0, max_value=1.0,
                                value=default_weights[i], step=0.05)
            if t:
                tickers.append(t)
                weights.append(w)

    total_weight = sum(weights)
    if abs(total_weight - 1.0) > 0.01:
        st.warning(f"⚠️ Weights sum to {total_weight:.2f}. They will be auto-normalised to 1.0.")

    if st.button("📊 Build Portfolio", type="primary"):
        with st.spinner("Fetching portfolio data..."):
            result = build_portfolio_summary(tickers, weights, period=period)

        if result[0] is None:
            st.error(result[1])
            st.stop()

        price_df, portfolio_value, _ = result

        # ── PORTFOLIO CHART ───────────────────────────────────────────────────
        fig = portfolio_chart(portfolio_value, tickers)
        st.plotly_chart(fig, use_container_width=True)

        # ── INDIVIDUAL PERFORMANCE ────────────────────────────────────────────
        st.markdown("#### 📋 Individual Stock Performance")
        perf_cols = st.columns(len(price_df.columns))
        for i, ticker in enumerate(price_df.columns):
            s = price_df[ticker]
            ret = ((s.iloc[-1] - s.iloc[0]) / s.iloc[0]) * 100
            with perf_cols[i]:
                metric_card(ticker, f"{s.iloc[-1]:.2f}", delta=ret)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── ALLOCATION DONUT ──────────────────────────────────────────────────
        col1, col2 = st.columns([1, 2])
        w_norm = np.array(weights[:len(price_df.columns)])
        w_norm = w_norm / w_norm.sum()
        alloc = {t: round(float(w)*100, 1) for t, w in zip(price_df.columns, w_norm)}
        with col1:
            fig2 = sector_donut(alloc)
            st.plotly_chart(fig2, use_container_width=True)
        with col2:
            st.markdown("#### 📈 Portfolio Allocation")
            alloc_df = pd.DataFrame({
                "Ticker": list(alloc.keys()),
                "Weight (%)": list(alloc.values()),
            })
            st.dataframe(alloc_df, use_container_width=True, hide_index=True)
