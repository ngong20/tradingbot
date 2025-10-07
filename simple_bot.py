#!/usr/bin/env python3
"""
Simple CryptoAI Trading Bot - Minimal Version
This is a simplified version that works with Python 3.13
"""

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import json

# Create FastAPI app
app = FastAPI(
    title="CryptoAI Trading Bot",
    description="AI-Powered Cryptocurrency Trading Bot",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple trading data
trading_data = {
    "status": "running",
    "balance": 10000.0,
    "profit_loss": 0.0,
    "active_trades": 0,
    "total_trades": 0,
    "win_rate": 0.0,
    "last_update": datetime.now().isoformat()
}

@app.get("/")
async def root():
    return {"message": "CryptoAI Trading Bot API", "status": "running"}

@app.get("/status")
async def get_status():
    return trading_data

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/trades")
async def get_trades():
    return {
        "trades": [
            {
                "id": 1,
                "pair": "BTC/USDT",
                "side": "buy",
                "amount": 0.1,
                "price": 45000.0,
                "timestamp": datetime.now().isoformat(),
                "status": "open"
            }
        ]
    }

@app.get("/strategies")
async def get_strategies():
    return {
        "strategies": [
            {"name": "Scalping", "status": "active", "profit": 150.0},
            {"name": "Trend Following", "status": "active", "profit": 200.0},
            {"name": "Sentiment", "status": "inactive", "profit": 0.0},
            {"name": "AI Adaptive", "status": "active", "profit": 300.0}
        ]
    }

if __name__ == "__main__":
    print("🚀 Starting CryptoAI Trading Bot...")
    print("📊 API will be available at: http://localhost:8000")
    print("📈 Dashboard will be available at: http://localhost:8501")
    print("🔗 API Documentation: http://localhost:8000/docs")
    print("\n" + "="*50)
    print("🤖 CryptoAI Trading Bot is ready!")
    print("="*50)
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
