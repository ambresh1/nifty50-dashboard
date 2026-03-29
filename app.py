import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

st.set_page_config(
    page_title="Nifty 50 Dashboard",
    page_icon="📈",
    layout="wide"
)

# --- Custom CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        background-color: #0d0f14;
        color: #e8eaf0;
    }
    .stApp { background-color: #0d0f14; }

    h1, h2, h3 { font-family: 'Space Mono', monospace; }

    .metric-card {
        background: linear-gradient(135deg, #1a1d27 0%, #141720 100%);
        border: 1px solid #2a2d3a;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }
    .positive { color: #00e676; }
    .negative { color: #ff5252; }

    .stSelectbox > div > div {
        background-color: #1a1d27;
        border: 1px solid #2a2d3a;
        color: #e8eaf0;
    }
    .stSlider > div { color: #e8eaf0; }

    div[data-testid="metric-container"] {
        background: #1a1d27;
        border: 1px solid #2a2d3a;
        border-radius: 10px;
        padding: 12px 18px;
    }
    div[data-testid="metric-container"] label {
        color: #8b8fa8 !important;
        font-size: 12px;
        font-family: 'Space Mono', monospace;
    }
    div[data-testid="metric-container"] div[data-testid="metric-value"] {
        color: #e8eaf0 !important;
        font-family: 'Space Mono', monospace;
        font-size: 20px;
    }
    div[data-testid="stMetricDelta"] svg { display: none; }
</style>
""", unsafe_allow_html=True)

# --- Nifty 50 Stocks ---
NIFTY50_STOCKS = {
    "Reliance Industries": "RELIANCE.NS",
    "TCS": "TCS.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "Infosys": "INFY.NS",
    "Bharti Airtel": "BHARTIARTL.NS",
    "SBI": "SBIN.NS",
    "Hindustan Unilever": "HINDUNILVR.NS",
    "ITC": "ITC.NS",
    "Kotak Mahindra Bank": "KOTAKBANK.NS",
    "Larsen & Toubro": "LT.NS",
    "Axis Bank": "AXISBANK.NS",
    "Asian Paints": "ASIANPAINT.NS",
    "Bajaj Finance": "BAJFINANCE.NS",
    "Maruti Suzuki": "MARUTI.NS",
    "HCL Technologies": "HCLTECH.NS",
    "Wipro": "WIPRO.NS",
    "Sun Pharma": "SUNPHARMA.NS",
    "Titan Company": "TITAN.NS",
    "UltraTech Cement": "ULTRACEMCO.NS",
    "NTPC": "NTPC.NS",
    "Power Grid": "POWERGRID.NS",
    "Bajaj Finserv": "BAJAJFINSV.NS",
    "Tech Mahindra": "TECHM.NS",
    "Nestle India": "NESTLEIND.NS",
    "JSW Steel": "JSWSTEEL.NS",
    "Tata Steel": "TATASTEEL.NS",
    "M&M": "M&M.NS",
    "HDFC Life": "HDFCLIFE.NS",
    "SBI Life": "SBILIFE.NS",
    "Tata Motors": "TATAMOTORS.NS",
    "Adani Ports": "ADANIPORTS.NS",
    "Coal India": "COALINDIA.NS",
    "Grasim Industries": "GRASIM.NS",
    "Cipla": "CIPLA.NS",
    "Dr. Reddy's": "DRREDDY.NS",
    "Divis Labs": "DIVISLAB.NS",
    "Eicher Motors": "EICHERMOT.NS",
    "Hero MotoCorp": "HEROMOTOCO.NS",
    "IndusInd Bank": "INDUSINDBK.NS",
    "ONGC": "ONGC.NS",
    "Britannia": "BRITANNIA.NS",
    "Apollo Hospitals": "APOLLOHOSP.NS",
    "Tata Consumer": "TATACONSUM.NS",
    "Hindalco": "HINDALCO.NS",
    "BEL": "BEL.NS",
    "Shriram Finance": "SHRIRAMFIN.NS",
    "Bajaj Auto": "BAJAJ-AUTO.NS",
    "BPCL": "BPCL.NS",
    "Trent": "TRENT.NS",
}

PERIODS = {
    "1 Week": "7d",
    "1 Month": "1mo",
    "3 Months": "3mo",
    "6 Months": "6mo",
    "1 Year": "1y",
    "2 Years": "2y",
    "5 Years": "5y",
}

CHART_TYPES = ["Candlestick", "Line", "Area", "OHLC"]

@st.cache_data(ttl=300)
def get_stock_data(ticker, period):
    try:
        df = yf.download(ticker, period=period, progress=False, auto_adjust=True)
        if df.empty:
            return None
        # Flatten MultiIndex columns if present
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        return df
    except Exception as e:
        return None

@st.cache_data(ttl=300)
def get_current_price(ticker):
    try:
        t = yf.Ticker(ticker)
        info = t.fast_info
        price = info.last_price
        prev_close = info.previous_close
        change = price - prev_close
        change_pct = (change / prev_close) * 100
        return price, change, change_pct
    except:
        return None, None, None

def add_technical_indicators(df):
    df = df.copy()
    # MA20 and MA50
    df["MA20"] = df["Close"].rolling(20).mean()
    df["MA50"] = df["Close"].rolling(50).mean()
    # Bollinger Bands
    std = df["Close"].rolling(20).std()
    df["BB_upper"] = df["MA20"] + 2 * std
    df["BB_lower"] = df["MA20"] - 2 * std
    # RSI
    delta = df["Close"].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss
    df["RSI"] = 100 - (100 / (1 + rs))
    # MACD
    ema12 = df["Close"].ewm(span=12).mean()
    ema26 = df["Close"].ewm(span=26).mean()
    df["MACD"] = ema12 - ema26
    df["Signal"] = df["MACD"].ewm(span=9).mean()
    df["Histogram"] = df["MACD"] - df["Signal"]
    return df

# ── Header ──
st.markdown("## 📈 NIFTY 50 · STOCK DASHBOARD")
st.markdown("<p style='color:#8b8fa8;margin-top:-12px;font-size:13px;'>Live data via Yahoo Finance · Auto-refreshes every 5 min</p>", unsafe_allow_html=True)

st.divider()

# ── Sidebar ──
with st.sidebar:
    st.markdown("### ⚙️ Settings")
    selected_name = st.selectbox("Select Stock", list(NIFTY50_STOCKS.keys()))
    selected_ticker = NIFTY50_STOCKS[selected_name]
    selected_period_label = st.selectbox("Time Period", list(PERIODS.keys()), index=3)
    selected_period = PERIODS[selected_period_label]
    chart_type = st.selectbox("Chart Type", CHART_TYPES)

    st.markdown("### 📊 Indicators")
    show_ma = st.checkbox("Moving Averages (MA20/50)", value=True)
    show_bb = st.checkbox("Bollinger Bands", value=False)
    show_volume = st.checkbox("Volume", value=True)
    show_rsi = st.checkbox("RSI (14)", value=False)
    show_macd = st.checkbox("MACD", value=False)

    st.markdown("---")
    st.markdown("### 🔄 Compare Stocks")
    compare_mode = st.checkbox("Enable Comparison")
    compare_stocks = []
    if compare_mode:
        compare_stocks = st.multiselect(
            "Add stocks to compare",
            [k for k in NIFTY50_STOCKS.keys() if k != selected_name],
            max_selections=4
        )

# ── Load Data ──
df = get_stock_data(selected_ticker, selected_period)

if df is None or df.empty:
    st.error(f"⚠️ Could not load data for {selected_name}. Try again later.")
    st.stop()

df = add_technical_indicators(df)
price, change, change_pct = get_current_price(selected_ticker)

# ── Metrics Row ──
col1, col2, col3, col4, col5 = st.columns(5)

close_vals = df["Close"].dropna()
high_vals  = df["High"].dropna()
low_vals   = df["Low"].dropna()
vol_vals   = df["Volume"].dropna()

period_high  = float(high_vals.max())
period_low   = float(low_vals.min())
avg_volume   = int(vol_vals.mean()) if len(vol_vals) > 0 else 0
period_return = float(((close_vals.iloc[-1] - close_vals.iloc[0]) / close_vals.iloc[0]) * 100) if len(close_vals) > 1 else 0.0

with col1:
    if price:
        delta_str = f"{change_pct:+.2f}%" if change_pct is not None else ""
        st.metric("Current Price", f"₹{price:,.2f}", delta=delta_str)
    else:
        st.metric("Last Close", f"₹{float(close_vals.iloc[-1]):,.2f}")

with col2:
    st.metric(f"{selected_period_label} High", f"₹{period_high:,.2f}")

with col3:
    st.metric(f"{selected_period_label} Low", f"₹{period_low:,.2f}")

with col4:
    color = "positive" if period_return >= 0 else "negative"
    st.metric(f"{selected_period_label} Return", f"{period_return:+.2f}%")

with col5:
    st.metric("Avg Volume", f"{avg_volume:,}")

st.markdown("<br>", unsafe_allow_html=True)

# ── Main Chart ──
def build_main_chart(df, name, chart_type, show_ma, show_bb):
    fig = go.Figure()
    colors = {"up": "#00e676", "down": "#ff5252", "neutral": "#5c9bff"}

    if chart_type == "Candlestick":
        fig.add_trace(go.Candlestick(
            x=df.index, open=df["Open"], high=df["High"],
            low=df["Low"], close=df["Close"],
            name=name,
            increasing_line_color=colors["up"],
            decreasing_line_color=colors["down"],
            increasing_fillcolor=colors["up"],
            decreasing_fillcolor=colors["down"],
        ))
    elif chart_type == "OHLC":
        fig.add_trace(go.Ohlc(
            x=df.index, open=df["Open"], high=df["High"],
            low=df["Low"], close=df["Close"],
            name=name,
            increasing_line_color=colors["up"],
            decreasing_line_color=colors["down"],
        ))
    elif chart_type == "Area":
        fig.add_trace(go.Scatter(
            x=df.index, y=df["Close"], name=name,
            fill="tozeroy",
            line=dict(color=colors["neutral"], width=2),
            fillcolor="rgba(92,155,255,0.12)"
        ))
    else:  # Line
        fig.add_trace(go.Scatter(
            x=df.index, y=df["Close"], name=name,
            line=dict(color=colors["neutral"], width=2)
        ))

    if show_ma and "MA20" in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df["MA20"], name="MA20",
            line=dict(color="#ffd54f", width=1.2, dash="dot")))
        fig.add_trace(go.Scatter(x=df.index, y=df["MA50"], name="MA50",
            line=dict(color="#f48fb1", width=1.2, dash="dash")))

    if show_bb and "BB_upper" in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df["BB_upper"], name="BB Upper",
            line=dict(color="#80cbc4", width=1, dash="dot"), opacity=0.7))
        fig.add_trace(go.Scatter(x=df.index, y=df["BB_lower"], name="BB Lower",
            line=dict(color="#80cbc4", width=1, dash="dot"),
            fill="tonexty", fillcolor="rgba(128,203,196,0.06)", opacity=0.7))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0d0f14",
        plot_bgcolor="#141720",
        font=dict(family="DM Sans", color="#8b8fa8"),
        xaxis=dict(showgrid=True, gridcolor="#1f2230", rangeslider=dict(visible=False)),
        yaxis=dict(showgrid=True, gridcolor="#1f2230", tickprefix="₹"),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
        margin=dict(l=10, r=10, t=40, b=10),
        height=450,
        title=dict(text=f"{name} · {chart_type}", font=dict(family="Space Mono", size=14, color="#e8eaf0"))
    )
    return fig

if compare_mode and compare_stocks:
    # Normalised comparison chart
    fig_cmp = go.Figure()
    palette = ["#5c9bff", "#00e676", "#ffd54f", "#f48fb1", "#80cbc4"]
    
    base_close = df["Close"].dropna()
    if len(base_close) > 0:
        norm = (base_close / float(base_close.iloc[0]) - 1) * 100
        fig_cmp.add_trace(go.Scatter(x=df.index, y=norm,
            name=selected_name, line=dict(color=palette[0], width=2)))

    for i, cname in enumerate(compare_stocks):
        cdf = get_stock_data(NIFTY50_STOCKS[cname], selected_period)
        if cdf is not None and not cdf.empty:
            if isinstance(cdf.columns, pd.MultiIndex):
                cdf.columns = cdf.columns.get_level_values(0)
            cc = cdf["Close"].dropna()
            if len(cc) > 0:
                cnorm = (cc / float(cc.iloc[0]) - 1) * 100
                fig_cmp.add_trace(go.Scatter(x=cdf.index, y=cnorm,
                    name=cname, line=dict(color=palette[i+1 % len(palette)], width=2)))

    fig_cmp.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0d0f14", plot_bgcolor="#141720",
        font=dict(family="DM Sans", color="#8b8fa8"),
        xaxis=dict(showgrid=True, gridcolor="#1f2230"),
        yaxis=dict(showgrid=True, gridcolor="#1f2230", ticksuffix="%"),
        legend=dict(orientation="h", yanchor="bottom", y=1.01),
        margin=dict(l=10, r=10, t=40, b=10), height=420,
        title=dict(text="📊 Normalised Returns Comparison",
                   font=dict(family="Space Mono", size=14, color="#e8eaf0"))
    )
    st.plotly_chart(fig_cmp, use_container_width=True)
else:
    fig_main = build_main_chart(df, selected_name, chart_type, show_ma, show_bb)
    st.plotly_chart(fig_main, use_container_width=True)

# ── Volume Chart ──
if show_volume:
    vol_colors = ["#00e676" if df["Close"].iloc[i] >= df["Open"].iloc[i] else "#ff5252"
                  for i in range(len(df))]
    fig_vol = go.Figure(go.Bar(
        x=df.index, y=df["Volume"],
        marker_color=vol_colors, name="Volume", opacity=0.8
    ))
    fig_vol.update_layout(
        template="plotly_dark", paper_bgcolor="#0d0f14", plot_bgcolor="#141720",
        font=dict(family="DM Sans", color="#8b8fa8"),
        xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor="#1f2230"),
        margin=dict(l=10, r=10, t=30, b=10), height=150,
        title=dict(text="Volume", font=dict(family="Space Mono", size=12, color="#8b8fa8"))
    )
    st.plotly_chart(fig_vol, use_container_width=True)

# ── RSI ──
if show_rsi and "RSI" in df.columns:
    fig_rsi = go.Figure()
    fig_rsi.add_trace(go.Scatter(x=df.index, y=df["RSI"], name="RSI",
        line=dict(color="#ffd54f", width=1.5)))
    fig_rsi.add_hline(y=70, line_dash="dash", line_color="#ff5252", opacity=0.5,
                      annotation_text="Overbought (70)")
    fig_rsi.add_hline(y=30, line_dash="dash", line_color="#00e676", opacity=0.5,
                      annotation_text="Oversold (30)")
    fig_rsi.update_layout(
        template="plotly_dark", paper_bgcolor="#0d0f14", plot_bgcolor="#141720",
        font=dict(family="DM Sans", color="#8b8fa8"),
        yaxis=dict(range=[0, 100], showgrid=True, gridcolor="#1f2230"),
        margin=dict(l=10, r=10, t=30, b=10), height=180,
        title=dict(text="RSI (14)", font=dict(family="Space Mono", size=12, color="#8b8fa8"))
    )
    st.plotly_chart(fig_rsi, use_container_width=True)

# ── MACD ──
if show_macd and "MACD" in df.columns:
    fig_macd = go.Figure()
    fig_macd.add_trace(go.Scatter(x=df.index, y=df["MACD"], name="MACD",
        line=dict(color="#5c9bff", width=1.5)))
    fig_macd.add_trace(go.Scatter(x=df.index, y=df["Signal"], name="Signal",
        line=dict(color="#f48fb1", width=1.5, dash="dot")))
    hist_colors = ["#00e676" if v >= 0 else "#ff5252" for v in df["Histogram"].fillna(0)]
    fig_macd.add_trace(go.Bar(x=df.index, y=df["Histogram"],
        name="Histogram", marker_color=hist_colors, opacity=0.6))
    fig_macd.update_layout(
        template="plotly_dark", paper_bgcolor="#0d0f14", plot_bgcolor="#141720",
        font=dict(family="DM Sans", color="#8b8fa8"),
        yaxis=dict(showgrid=True, gridcolor="#1f2230"),
        margin=dict(l=10, r=10, t=30, b=10), height=200,
        title=dict(text="MACD (12,26,9)", font=dict(family="Space Mono", size=12, color="#8b8fa8"))
    )
    st.plotly_chart(fig_macd, use_container_width=True)

# ── Market Overview (Nifty 50 mini heatmap) ──
st.divider()
st.markdown("### 🗺️ Market Snapshot — Top 20 Nifty 50 Stocks")
st.caption("Returns for the selected period")

top20 = list(NIFTY50_STOCKS.items())[:20]

@st.cache_data(ttl=600)
def get_returns_batch(stocks_dict, period):
    results = {}
    for name, ticker in stocks_dict:
        try:
            d = yf.download(ticker, period=period, progress=False, auto_adjust=True)
            if d.empty:
                continue
            if isinstance(d.columns, pd.MultiIndex):
                d.columns = d.columns.get_level_values(0)
            close = d["Close"].dropna()
            if len(close) >= 2:
                ret = float((close.iloc[-1] - close.iloc[0]) / close.iloc[0] * 100)
                results[name] = round(ret, 2)
        except:
            pass
    return results

with st.spinner("Loading market snapshot..."):
    returns = get_returns_batch(top20, selected_period)

if returns:
    ret_df = pd.DataFrame(list(returns.items()), columns=["Stock", "Return (%)"])
    ret_df = ret_df.sort_values("Return (%)", ascending=False)

    fig_heat = px.bar(
        ret_df, x="Stock", y="Return (%)",
        color="Return (%)",
        color_continuous_scale=["#ff5252", "#1a1d27", "#00e676"],
        color_continuous_midpoint=0,
        text="Return (%)"
    )
    fig_heat.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig_heat.update_layout(
        template="plotly_dark", paper_bgcolor="#0d0f14", plot_bgcolor="#141720",
        font=dict(family="DM Sans", color="#8b8fa8"),
        xaxis=dict(tickangle=-45, showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#1f2230", ticksuffix="%"),
        coloraxis_showscale=False,
        margin=dict(l=10, r=10, t=20, b=80),
        height=380
    )
    st.plotly_chart(fig_heat, use_container_width=True)

# ── Raw Data ──
with st.expander("📋 View Raw Data"):
    show_df = df[["Open", "High", "Low", "Close", "Volume"]].tail(50).copy()
    show_df.index = show_df.index.strftime("%Y-%m-%d")
    show_df = show_df.round(2)
    st.dataframe(show_df, use_container_width=True)

# ── Footer ──
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#3d4057;font-size:11px;font-family:Space Mono,monospace'>"
    "Data from Yahoo Finance · Not financial advice · Refresh page for latest prices"
    "</p>",
    unsafe_allow_html=True
)
