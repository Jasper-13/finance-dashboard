import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd


COLORS = {
    "green": "#00C896",
    "red": "#FF4B4B",
    "blue": "#4B9EFF",
    "purple": "#A78BFA",
    "orange": "#FB923C",
    "bg": "#0F172A",
    "card": "#1E293B",
    "text": "#E2E8F0",
    "subtext": "#94A3B8",
    "grid": "#334155",
}

MA_COLORS = {
    "MA7": "#FACC15",
    "MA21": "#F472B6",
    "MA50": "#60A5FA",
}


def candlestick_chart(df: pd.DataFrame, ticker: str):
    """Full candlestick chart with volume and moving averages."""
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.75, 0.25],
    )

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"],
        name="Price",
        increasing_line_color=COLORS["green"],
        decreasing_line_color=COLORS["red"],
    ), row=1, col=1)

    # Moving averages
    for ma in ["MA7", "MA21", "MA50"]:
        if ma in df.columns:
            fig.add_trace(go.Scatter(
                x=df.index, y=df[ma],
                name=ma,
                line=dict(color=MA_COLORS[ma], width=1.2),
                opacity=0.85,
            ), row=1, col=1)

    # Volume bars
    colors = [COLORS["green"] if c >= o else COLORS["red"]
              for c, o in zip(df["Close"], df["Open"])]
    fig.add_trace(go.Bar(
        x=df.index, y=df["Volume"],
        name="Volume",
        marker_color=colors,
        opacity=0.6,
    ), row=2, col=1)

    fig.update_layout(
        title=f"{ticker.upper()} — Price & Volume",
        xaxis_rangeslider_visible=False,
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["bg"],
        font=dict(color=COLORS["text"], family="Inter, sans-serif"),
        legend=dict(bgcolor=COLORS["card"], bordercolor=COLORS["grid"]),
        margin=dict(l=10, r=10, t=40, b=10),
        height=520,
    )
    fig.update_xaxes(gridcolor=COLORS["grid"], showgrid=True)
    fig.update_yaxes(gridcolor=COLORS["grid"], showgrid=True)

    return fig


def returns_distribution(df: pd.DataFrame, ticker: str):
    """Histogram of daily returns."""
    returns = df["Close"].pct_change().dropna() * 100

    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=returns,
        nbinsx=50,
        name="Daily Returns",
        marker_color=COLORS["blue"],
        opacity=0.8,
    ))
    fig.add_vline(x=0, line_dash="dash", line_color=COLORS["subtext"])
    fig.add_vline(x=returns.mean(), line_dash="dot",
                  line_color=COLORS["green"],
                  annotation_text=f"Mean: {returns.mean():.2f}%",
                  annotation_font_color=COLORS["green"])

    fig.update_layout(
        title=f"{ticker.upper()} — Daily Returns Distribution",
        xaxis_title="Return (%)",
        yaxis_title="Frequency",
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["bg"],
        font=dict(color=COLORS["text"]),
        margin=dict(l=10, r=10, t=40, b=10),
        height=320,
    )
    fig.update_xaxes(gridcolor=COLORS["grid"])
    fig.update_yaxes(gridcolor=COLORS["grid"])

    return fig


def portfolio_chart(portfolio_value, tickers: list):
    """Line chart of normalised portfolio value over time."""
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=portfolio_value.index,
        y=portfolio_value.values,
        name="Portfolio",
        line=dict(color=COLORS["green"], width=2),
        fill="tozeroy",
        fillcolor="rgba(0,200,150,0.08)",
    ))

    fig.add_hline(y=100, line_dash="dash",
                  line_color=COLORS["subtext"],
                  annotation_text="Start (100)",
                  annotation_font_color=COLORS["subtext"])

    fig.update_layout(
        title="Portfolio Performance (Normalised to 100)",
        xaxis_title="Date",
        yaxis_title="Value",
        paper_bgcolor=COLORS["bg"],
        plot_bgcolor=COLORS["bg"],
        font=dict(color=COLORS["text"]),
        margin=dict(l=10, r=10, t=40, b=10),
        height=380,
    )
    fig.update_xaxes(gridcolor=COLORS["grid"])
    fig.update_yaxes(gridcolor=COLORS["grid"])

    return fig


def sector_donut(sector_data: dict):
    """Donut chart for portfolio sector allocation."""
    labels = list(sector_data.keys())
    values = list(sector_data.values())

    fig = go.Figure(go.Pie(
        labels=labels,
        values=values,
        hole=0.55,
        marker=dict(colors=[
            COLORS["green"], COLORS["blue"], COLORS["purple"],
            COLORS["orange"], COLORS["red"]
        ]),
        textfont=dict(color=COLORS["text"]),
    ))

    fig.update_layout(
        title="Portfolio Allocation",
        paper_bgcolor=COLORS["bg"],
        font=dict(color=COLORS["text"]),
        legend=dict(bgcolor=COLORS["card"]),
        margin=dict(l=10, r=10, t=40, b=10),
        height=320,
    )

    return fig
