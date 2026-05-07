import streamlit as st
import yfinance as yf
import pandas as pd
import pandas_ta as ta
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page config
st.set_page_config(page_title="AI Stock Indicator", layout="wide")
st.title("📈 AI-Powered Stock Buy Indicator")
st.markdown("Enter a ticker symbol to analyze trends, momentum, and volume.")

# Sidebar input
ticker = st.sidebar.text_input("Enter Ticker Symbol", value="AAPL").upper()
period = st.sidebar.selectbox("Time Period", ["1y", "2y", "5y"], index=0)

if ticker:
    # 1. Fetch Data
    data = yf.download(ticker, period=period, interval="1d")
    
    if not data.empty:
        # 2. Calculate Indicators
        data['SMA50'] = ta.sma(data['Close'], length=50)
        data['SMA200'] = ta.sma(data['Close'], length=200)
        data['RSI'] = ta.rsi(data['Close'], length=14)
        
        # MACD calculation
        macd = ta.macd(data['Close'])
        data = pd.concat([data, macd], axis=1)
        
        current_price = data['Close'].iloc[-1]
        rsi_val = data['RSI'].iloc[-1]
        sma50 = data['SMA50'].iloc[-1]
        sma200 = data['SMA200'].iloc[-1]
        
        # 3. Buy Signal Logic
        signal = "NEUTRAL"
        color = "white"
        
        # Golden Cross check
        prev_sma50 = data['SMA50'].iloc[-2]
        prev_sma200 = data['SMA200'].iloc[-2]
        is_golden_cross = (prev_sma50 < prev_sma200) and (sma50 > sma200)
        
        if is_golden_cross:
            signal = "STRONG BUY (Golden Cross)"
            color = "#00FF00"
        elif current_price > sma200 and rsi_val < 40:
            signal = "BUY (Trend Support + Oversold)"
            color = "#90EE90"
        elif rsi_val > 70:
            signal = "SELL / OVERBOUGHT"
            color = "#FF4B4B"

        # Display Metrics
        col1, col2, col3 = st.columns(3)
        col1.metric("Current Price", f"${current_price:,.2f}")
        col2.metric("RSI (14)", f"{rsi_val:.2f}")
        col3.markdown(f"**Signal:** <span style='color:{color}; font-size:24px;'>{signal}</span>", unsafe_allow_html=True)

        # 4. Charting with Plotly
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                           vertical_spacing=0.1, row_heights=[0.7, 0.3])

        # Price and MAs
        fig.add_trace(go.Scatter(x=data.index, y=data['Close'], name='Price', line=dict(color='white')), row=1, col=1)
        fig.add_trace(go.Scatter(x=data.index, y=data['SMA50'], name='50-day MA', line=dict(color='cyan', dash='dot')), row=1, col=1)
        fig.add_trace(go.Scatter(x=data.index, y=data['SMA200'], name='200-day MA', line=dict(color='orange')), row=1, col=1)

        # RSI Chart
        fig.add_trace(go.Scatter(x=data.index, y=data['RSI'], name='RSI', line=dict(color='purple')), row=2, col=1)
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)

        fig.update_layout(height=800, template="plotly_dark", showlegend=True)
        st.plotly_chart(fig, use_container_width=True)
        
    else:
        st.error("Invalid Ticker or No Data Found.")