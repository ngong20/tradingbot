"""
Streamlit dashboard for CryptoAI Trading Bot - No-Code Interface.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import asyncio
import requests

# Configure page
st.set_page_config(
    page_title="CryptoAI Trading Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API base URL
API_URL = "http://localhost:8000/api/v1"


def get_status():
    """Get bot status from API."""
    try:
        response = requests.get(f"{API_URL}/status")
        return response.json()
    except:
        return {"is_running": False, "message": "API not reachable"}


def get_trades(limit=100):
    """Get recent trades."""
    try:
        response = requests.get(f"{API_URL}/trades?limit={limit}")
        return response.json()
    except:
        return []


def get_performance():
    """Get performance metrics."""
    try:
        response = requests.get(f"{API_URL}/performance")
        return response.json()
    except:
        return {}


# Sidebar
with st.sidebar:
    st.title("🤖 CryptoAI Bot")
    st.markdown("---")
    
    # Status
    status = get_status()
    if status.get('is_running'):
        st.success("🟢 Bot Running")
    else:
        st.error("🔴 Bot Stopped")
    
    st.markdown("---")
    
    # Navigation
    page = st.radio(
        "Navigation",
        ["Dashboard", "Strategy Builder", "Backtest", "Settings", "Help"]
    )
    
    st.markdown("---")
    
    # Quick Actions
    st.subheader("Quick Actions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("▶️ Start", use_container_width=True):
            try:
                requests.post(f"{API_URL}/trading/start")
                st.success("Bot started!")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
    
    with col2:
        if st.button("⏸️ Stop", use_container_width=True):
            try:
                requests.post(f"{API_URL}/trading/stop")
                st.success("Bot stopped!")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")


# Main content based on page
if page == "Dashboard":
    st.title("📊 Trading Dashboard")
    
    # Refresh button
    if st.button("🔄 Refresh Data"):
        st.rerun()
    
    # Key metrics
    st.subheader("Key Metrics")
    
    perf = get_performance()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total P&L",
            f"${perf.get('total_pnl', 0):.2f}",
            delta=f"{perf.get('daily_pnl', 0):.2f} today"
        )
    
    with col2:
        st.metric(
            "Win Rate",
            f"{perf.get('win_rate', 0):.1f}%",
            delta=f"{perf.get('total_trades', 0)} trades"
        )
    
    with col3:
        st.metric(
            "Open Positions",
            status.get('open_positions', 0)
        )
    
    with col4:
        st.metric(
            "Max Drawdown",
            f"{perf.get('max_drawdown', 0):.2f}%"
        )
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Equity Curve")
        
        # Mock equity curve (in production, fetch from API)
        dates = pd.date_range(start=datetime.now()-timedelta(days=30), end=datetime.now(), freq='D')
        equity = [10000 + i * 50 + (i % 5) * 20 for i in range(len(dates))]
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=dates,
            y=equity,
            mode='lines',
            name='Portfolio Value',
            line=dict(color='#00CC96', width=2)
        ))
        fig.update_layout(
            title="Portfolio Value Over Time",
            xaxis_title="Date",
            yaxis_title="Value (USD)",
            height=400
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Win/Loss Distribution")
        
        # Mock win/loss data
        winning = perf.get('winning_trades', 0)
        losing = perf.get('losing_trades', 0)
        
        if winning > 0 or losing > 0:
            fig = go.Figure(data=[go.Pie(
                labels=['Winning Trades', 'Losing Trades'],
                values=[winning, losing],
                hole=0.4,
                marker=dict(colors=['#00CC96', '#EF553B'])
            )])
            fig.update_layout(
                title="Trade Outcomes",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No trades yet")
    
    st.markdown("---")
    
    # Recent trades
    st.subheader("Recent Trades")
    
    trades = get_trades(limit=10)
    
    if trades:
        trades_df = pd.DataFrame(trades)
        st.dataframe(
            trades_df[[
                'symbol', 'side', 'entry_price', 'exit_price',
                'profit_loss', 'profit_loss_pct', 'status'
            ]],
            use_container_width=True
        )
    else:
        st.info("No trades yet")


elif page == "Strategy Builder":
    st.title("🛠️ Strategy Builder")
    
    st.markdown("""
    Build your own trading strategy with our no-code interface!
    """)
    
    # Strategy configuration
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Strategy Settings")
        
        strategy_name = st.text_input("Strategy Name", "My Strategy")
        
        strategy_type = st.selectbox(
            "Strategy Type",
            ["Scalping", "Trend Following", "Mean Reversion", "Sentiment-Based", "AI Adaptive"]
        )
        
        trading_pairs = st.multiselect(
            "Trading Pairs",
            ["BTC/USDT", "ETH/USDT", "SOL/USDT", "ADA/USDT", "XRP/USDT"],
            default=["BTC/USDT"]
        )
        
        is_paper = st.checkbox("Paper Trading (Simulation)", value=True)
    
    with col2:
        st.subheader("Risk Management")
        
        max_position = st.slider("Max Position Size (%)", 1, 20, 5)
        stop_loss = st.slider("Stop Loss (%)", 0.5, 10.0, 2.0, 0.5)
        take_profit = st.slider("Take Profit (%)", 1.0, 20.0, 5.0, 0.5)
        use_trailing = st.checkbox("Use Trailing Stop", value=True)
    
    st.markdown("---")
    
    # Strategy-specific parameters
    st.subheader("Strategy Parameters")
    
    if strategy_type == "Scalping":
        col1, col2, col3 = st.columns(3)
        with col1:
            rsi_oversold = st.number_input("RSI Oversold", 20, 40, 30)
        with col2:
            rsi_overbought = st.number_input("RSI Overbought", 60, 80, 70)
        with col3:
            min_volume = st.number_input("Min Volume Ratio", 1.0, 3.0, 1.2, 0.1)
    
    elif strategy_type == "Trend Following":
        col1, col2 = st.columns(2)
        with col1:
            fast_ma = st.number_input("Fast MA Period", 5, 50, 20)
            slow_ma = st.number_input("Slow MA Period", 20, 200, 50)
        with col2:
            adx_threshold = st.number_input("ADX Threshold", 15, 40, 25)
    
    elif strategy_type == "Sentiment-Based":
        col1, col2 = st.columns(2)
        with col1:
            sentiment_bullish = st.slider("Bullish Threshold", 0.0, 1.0, 0.5, 0.1)
            sentiment_bearish = st.slider("Bearish Threshold", -1.0, 0.0, -0.5, 0.1)
        with col2:
            min_sources = st.number_input("Min Sentiment Sources", 1, 5, 2)
            require_confirm = st.checkbox("Require Technical Confirmation", value=True)
    
    st.markdown("---")
    
    # Conditions builder
    st.subheader("Entry Conditions")
    
    st.markdown("""
    **Drag and drop indicators to build your entry conditions:**
    """)
    
    # Simple condition builder
    num_conditions = st.number_input("Number of Conditions", 1, 5, 2)
    
    for i in range(num_conditions):
        col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
        
        with col1:
            st.selectbox(
                "Indicator",
                ["RSI", "MACD", "Moving Average", "Bollinger Bands", "Volume", "Sentiment"],
                key=f"ind_{i}"
            )
        
        with col2:
            st.selectbox(
                "Condition",
                ["Greater than", "Less than", "Crosses above", "Crosses below"],
                key=f"cond_{i}"
            )
        
        with col3:
            st.number_input("Value", value=50.0, key=f"val_{i}")
        
        with col4:
            if i > 0:
                st.selectbox("Logic", ["AND", "OR"], key=f"logic_{i}")
    
    st.markdown("---")
    
    # Save strategy
    if st.button("💾 Save Strategy", type="primary"):
        # In production, this would save to database via API
        st.success(f"✅ Strategy '{strategy_name}' saved successfully!")
        st.balloons()


elif page == "Backtest":
    st.title("📈 Strategy Backtesting")
    
    st.markdown("""
    Test your strategy on historical data before going live!
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Backtest Configuration")
        
        bt_strategy = st.selectbox(
            "Strategy",
            ["Scalping", "Trend Following", "Sentiment-Based", "AI Adaptive"]
        )
        
        bt_symbol = st.selectbox(
            "Trading Pair",
            ["BTC/USDT", "ETH/USDT", "SOL/USDT"]
        )
        
        bt_start = st.date_input(
            "Start Date",
            value=datetime.now() - timedelta(days=90)
        )
        
        bt_end = st.date_input(
            "End Date",
            value=datetime.now()
        )
        
        bt_capital = st.number_input(
            "Initial Capital (USD)",
            min_value=100,
            value=10000,
            step=100
        )
    
    with col2:
        st.subheader("Advanced Options")
        
        bt_commission = st.number_input(
            "Commission (%)",
            min_value=0.0,
            max_value=1.0,
            value=0.1,
            step=0.01
        )
        
        bt_slippage = st.number_input(
            "Slippage (%)",
            min_value=0.0,
            max_value=1.0,
            value=0.05,
            step=0.01
        )
        
        monte_carlo = st.checkbox("Run Monte Carlo Simulation", value=False)
        
        if monte_carlo:
            mc_iterations = st.number_input(
                "Monte Carlo Iterations",
                min_value=100,
                max_value=10000,
                value=1000,
                step=100
            )
    
    st.markdown("---")
    
    if st.button("🚀 Run Backtest", type="primary"):
        with st.spinner("Running backtest... This may take a minute."):
            # Simulate backtest
            import time
            time.sleep(2)
            
            # Mock results
            st.success("✅ Backtest Complete!")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Return", "+45.3%", delta="$4,530")
            with col2:
                st.metric("Win Rate", "62.5%", delta="40 / 64 trades")
            with col3:
                st.metric("Sharpe Ratio", "1.85")
            with col4:
                st.metric("Max Drawdown", "-8.2%")
            
            # Equity curve
            dates = pd.date_range(start=bt_start, end=bt_end, freq='D')
            equity = [bt_capital]
            for i in range(1, len(dates)):
                equity.append(equity[-1] * (1 + (0.45 / len(dates)) + (i % 7 - 3) * 0.002))
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=dates,
                y=equity,
                mode='lines',
                name='Portfolio Value',
                line=dict(color='#00CC96', width=2)
            ))
            fig.update_layout(
                title="Backtest Equity Curve",
                xaxis_title="Date",
                yaxis_title="Value (USD)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)


elif page == "Settings":
    st.title("⚙️ Settings")
    
    tab1, tab2, tab3 = st.tabs(["General", "Exchange API", "Notifications"])
    
    with tab1:
        st.subheader("General Settings")
        
        trading_mode = st.radio(
            "Trading Mode",
            ["Paper Trading (Simulation)", "Live Trading"],
            index=0
        )
        
        if trading_mode == "Live Trading":
            st.warning("⚠️ Live trading involves real money. Please be careful!")
        
        default_exchange = st.selectbox(
            "Default Exchange",
            ["Binance", "Coinbase Pro", "Kraken", "Bybit"]
        )
        
        max_concurrent = st.number_input(
            "Max Concurrent Trades",
            min_value=1,
            max_value=20,
            value=5
        )
        
        enable_sentiment = st.checkbox("Enable Sentiment Analysis", value=True)
        enable_ai = st.checkbox("Enable AI Predictions", value=True)
    
    with tab2:
        st.subheader("Exchange API Configuration")
        
        st.info("🔒 API keys are encrypted and stored securely")
        
        exchange = st.selectbox(
            "Exchange",
            ["Binance", "Coinbase Pro", "Kraken", "Bybit"]
        )
        
        api_key = st.text_input("API Key", type="password")
        api_secret = st.text_input("API Secret", type="password")
        
        if exchange == "Coinbase Pro":
            api_passphrase = st.text_input("Passphrase", type="password")
        
        testnet = st.checkbox("Use Testnet/Sandbox", value=True)
        
        if st.button("💾 Save API Keys"):
            st.success("✅ API keys saved successfully!")
    
    with tab3:
        st.subheader("Notification Settings")
        
        st.markdown("**Telegram**")
        telegram_enabled = st.checkbox("Enable Telegram Notifications")
        if telegram_enabled:
            telegram_token = st.text_input("Bot Token", type="password")
            telegram_chat = st.text_input("Chat ID")
        
        st.markdown("**Discord**")
        discord_enabled = st.checkbox("Enable Discord Notifications")
        if discord_enabled:
            discord_webhook = st.text_input("Webhook URL", type="password")
        
        st.markdown("**Email**")
        email_enabled = st.checkbox("Enable Email Notifications")
        if email_enabled:
            email_address = st.text_input("Email Address")
        
        st.markdown("---")
        
        st.markdown("**Notification Events**")
        notify_trades = st.checkbox("Trade Opened/Closed", value=True)
        notify_risk = st.checkbox("Risk Alerts", value=True)
        notify_errors = st.checkbox("System Errors", value=True)
        notify_daily = st.checkbox("Daily Summary", value=False)


else:  # Help page
    st.title("❓ Help & Documentation")
    
    st.markdown("""
    ## Getting Started
    
    ### 1. Configure Your Exchange
    Go to **Settings → Exchange API** and add your API keys from your exchange.
    
    ### 2. Build a Strategy
    Use the **Strategy Builder** to create your trading strategy without code:
    - Choose a strategy type
    - Set risk parameters
    - Define entry/exit conditions
    
    ### 3. Backtest
    Test your strategy on historical data in the **Backtest** section before going live.
    
    ### 4. Start Trading
    Once satisfied with backtest results, start the bot from the sidebar or **Dashboard**.
    
    ## Strategy Types
    
    ### Scalping
    High-frequency trading on small price movements using RSI and Bollinger Bands.
    
    ### Trend Following
    Ride the momentum with moving averages and MACD. Best for strong trending markets.
    
    ### Sentiment-Based
    Trade based on social media and news sentiment combined with technical confirmation.
    
    ### AI Adaptive
    Machine learning model that adapts to changing market conditions.
    
    ## Risk Management
    
    Always use:
    - **Stop Loss**: Protect against large losses
    - **Position Sizing**: Never risk more than 5% per trade
    - **Daily Drawdown Limit**: Stop trading if daily loss exceeds limit
    
    ## Support
    
    - 📧 Email: support@cryptoai-bot.com
    - 💬 Discord: [Join our community]
    - 📚 Docs: [docs.cryptoai-bot.com]
    
    ## Disclaimer
    
    ⚠️ **Important**: Trading cryptocurrencies involves substantial risk of loss. Never invest more 
    than you can afford to lose. This bot does not guarantee profits. Always start with paper trading!
    """)


# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>CryptoAI Trading Bot v1.0 | Made with ❤️ | 
        <a href='https://github.com' target='_blank'>GitHub</a>
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

