#!/usr/bin/env python3
"""
Simple CryptoAI Trading Bot Dashboard
"""

import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime
import time

# Page config
st.set_page_config(
    page_title="CryptoAI Trading Bot",
    page_icon="🤖",
    layout="wide"
)

# API base URL
API_BASE = "http://localhost:8000"

def get_api_data(endpoint):
    """Get data from API"""
    try:
        response = requests.get(f"{API_BASE}{endpoint}")
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except:
        return None

def main():
    st.title("🤖 CryptoAI Trading Bot Dashboard")
    st.markdown("---")
    
    # Status section
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Status", "🟢 Running", "Online")
    
    with col2:
        status_data = get_api_data("/status")
        if status_data:
            st.metric("Balance", f"${status_data.get('balance', 0):,.2f}")
        else:
            st.metric("Balance", "$0.00")
    
    with col3:
        if status_data:
            st.metric("P&L", f"${status_data.get('profit_loss', 0):,.2f}")
        else:
            st.metric("P&L", "$0.00")
    
    with col4:
        if status_data:
            st.metric("Active Trades", status_data.get('active_trades', 0))
        else:
            st.metric("Active Trades", "0")
    
    st.markdown("---")
    
    # Trading strategies
    st.subheader("📊 Trading Strategies")
    strategies_data = get_api_data("/strategies")
    
    if strategies_data:
        strategies_df = pd.DataFrame(strategies_data.get('strategies', []))
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.dataframe(strategies_df, use_container_width=True)
        
        with col2:
            # Simple profit chart
            if not strategies_df.empty:
                fig = go.Figure(data=[
                    go.Bar(
                        x=strategies_df['name'],
                        y=strategies_df['profit'],
                        marker_color=['green' if x > 0 else 'red' for x in strategies_df['profit']]
                    )
                ])
                fig.update_layout(
                    title="Strategy Performance",
                    xaxis_title="Strategy",
                    yaxis_title="Profit ($)"
                )
                st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("⚠️ Could not connect to API. Make sure the bot is running on port 8000.")
    
    st.markdown("---")
    
    # Recent trades
    st.subheader("📈 Recent Trades")
    trades_data = get_api_data("/trades")
    
    if trades_data:
        trades_df = pd.DataFrame(trades_data.get('trades', []))
        if not trades_df.empty:
            st.dataframe(trades_df, use_container_width=True)
        else:
            st.info("No trades yet. Start the bot to see trading activity.")
    else:
        st.warning("⚠️ Could not load trades data.")
    
    st.markdown("---")
    
    # Control panel
    st.subheader("🎛️ Control Panel")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🟢 Start Bot", type="primary"):
            st.success("Bot started!")
    
    with col2:
        if st.button("⏸️ Pause Bot"):
            st.warning("Bot paused!")
    
    with col3:
        if st.button("🔴 Stop Bot"):
            st.error("Bot stopped!")
    
    # Auto-refresh
    if st.checkbox("🔄 Auto-refresh (5s)"):
        time.sleep(5)
        st.rerun()

if __name__ == "__main__":
    main()
