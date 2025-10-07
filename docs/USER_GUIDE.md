
# CryptoAI Trading Bot - User Guide

## Table of Contents

1. [Introduction](#introduction)

2. [Getting Started](#getting-started)

3. [Understanding Strategies](#understanding-strategies)

4. [Risk Management](#risk-management)

5. [Using the Dashboard](#using-the-dashboard)

6. [Backtesting](#backtesting)

7. [Going Live](#going-live)

8. [Best Practices](#best-practices)

## Introduction

CryptoAI Trading Bot is an intelligent, adaptive trading system that combines technical analysis, sentiment analysis, and machine learning to trade cryptocurrencies automatically.

### Key Features

- ✅ **AI-Powered Decision Making** - Advanced ML models

- ✅ **Multi-Exchange Support** - Binance, Coinbase, Kraken, Bybit

- ✅ **Real-Time Sentiment Analysis** - News, Twitter, Reddit

- ✅ **No-Code Interface** - Drag-and-drop strategy builder

- ✅ **Comprehensive Backtesting** - Test before you trade

- ✅ **24/7 Automated Trading** - Set it and monitor

- ✅ **Smart Risk Management** - Protect your capital

## Getting Started

### Step 1: Initial Setup

1. **Install the Bot** (see [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md))

   ```bash

   pip install -r requirements.txt
   python scripts/init_db.py

   ```

2. **Configure Exchange API**

   - Go to your exchange (e.g., Binance)

   - Create API key with "Read" and "Trade" permissions

   - Enable IP whitelist for security

   - Add keys to `.env` file

3. **Start the Dashboard**

   ```bash

   streamlit run dashboard/app.py

   ```

### Step 2: Configure Settings

Navigate to **Settings** in the dashboard:

1. **General Settings**

   - Set to "Paper Trading" initially

   - Choose default exchange

   - Set max concurrent trades (start with 3-5)

2. **Exchange API**

   - Enter your API credentials

   - Enable testnet/sandbox mode

   - Test connection

3. **Notifications**

   - Set up Telegram (recommended)

   - Configure Discord/Email (optional)

   - Enable trade alerts

## Understanding Strategies

### Available Strategy Types

#### 1. Scalping Strategy

**Best For**: Quick profits from small price movements

**How it Works**:

- Uses RSI and Bollinger Bands

- Targets 0.5-1% profit per trade

- High trade frequency

- Tight stop-loss (0.3%)

**Parameters**:

- RSI Oversold: 30 (buy signal)

- RSI Overbought: 70 (sell signal)

- Min Volume Ratio: 1.2x average

**Example Signal**:

```text

🟢 BUY Signal Generated
Symbol: BTC/USDT
Reason: RSI oversold (28.5) + price at lower Bollinger Band
Confidence: 85%
Entry: $42,150
Stop Loss: $41,024 (-2.7%)
Take Profit: $42,570 (+1.0%)

```text

#### 2. Trend Following Strategy

**Best For**: Riding strong market trends

**How it Works**:

- Golden Cross / Death Cross detection

- MACD confirmation

- ADX for trend strength

- Works in trending markets

**Parameters**:

- Fast MA: 20 periods

- Slow MA: 50 periods

- ADX Threshold: 25 (minimum trend strength)

**Example Signal**:

```text

🟢 BUY Signal Generated
Symbol: ETH/USDT
Reason: Golden Cross (SMA 20 > SMA 50) + Strong ADX (31.2)
Confidence: 90%
Entry: $2,845
Stop Loss: $2,788 (-2%)
Take Profit: $2,987 (+5%)

```text

#### 3. Sentiment-Based Strategy

**Best For**: Leveraging market psychology

**How it Works**:

- Analyzes news articles

- Monitors Twitter/X mentions

- Scans Reddit discussions

- Combines with technical confirmation

**Parameters**:

- Bullish Threshold: 0.5 sentiment score

- Bearish Threshold: -0.5 sentiment score

- Min Sources: 2

**Example Signal**:

```text

🟢 BUY Signal Generated
Symbol: BTC/USDT
Reason: Very bullish sentiment (0.73) from 15 sources + RSI not overbought
Confidence: 80%
Sentiment Breakdown:

- News: 0.68 (12 articles)

- Twitter: 0.81 (247 tweets)

- Reddit: 0.71 (53 posts)

```text

#### 4. AI Adaptive Strategy

**Best For**: Complex pattern recognition

**How it Works**:

- Random Forest ML model

- Learns from market patterns

- Adapts to changing conditions

- Combines multiple indicators

**Parameters**:

- Prediction Threshold: 60% probability

- Retrain Frequency: Every 100 candles

**Example Signal**:

```text

🟢 BUY Signal Generated
Symbol: BTC/USDT
Reason: AI predicts upward movement (probability: 73%)
Confidence: 73%
AI Features:

- RSI: 45.2

- MACD: Bullish

- Volume: High

- Sentiment: Positive

```text

## Risk Management

### Position Sizing

The bot automatically calculates position size based on:

1. **Signal Confidence**: Higher confidence = larger position

2. **Account Balance**: Max 5% per trade (default)

3. **Volatility**: Reduces size in high volatility

**Example**:

```text

Account Balance: $10,000
Max Position Size: 5% = $500
Signal Confidence: 80%
Calculated Position: $400 (80% of $500)

```text

### Stop Loss Strategy

**Fixed Percentage**:

- Default: 2% from entry

- Automatically placed with every trade

**Trailing Stop** (Recommended):

- Moves up with price

- Locks in profits

- Example: 2% trailing stop

  - Entry: $100

  - Price moves to $110

  - Stop moves to $107.80 (2% below $110)

### Risk Limits

The bot has built-in safeguards:

1. **Max Daily Drawdown** (3%)

   - If daily loss exceeds 3%, trading pauses

   - Prevents emotional revenge trading

2. **Max Total Drawdown** (15%)

   - Emergency shutdown if portfolio drops 15%

   - Protects capital in extreme conditions

3. **Max Concurrent Trades** (5)

   - Prevents over-exposure

   - Diversifies risk

## Using the Dashboard

### Dashboard Overview

**Key Metrics** (Top Cards):

- Total P&L: Overall profit/loss

- Win Rate: % of profitable trades

- Open Positions: Currently active trades

- Max Drawdown: Worst peak-to-trough decline

**Equity Curve**:

- Shows portfolio value over time

- Indicates overall performance trend

**Win/Loss Distribution**:

- Pie chart of successful vs unsuccessful trades

- Quick visual of strategy effectiveness

**Recent Trades Table**:

- Last 10 trades

- Entry/exit prices

- P&L for each trade

### Strategy Builder

Build custom strategies without coding:

1. **Choose Strategy Type**

   - Select base strategy (Scalping, Trend, etc.)

2. **Set Trading Pairs**

   - Select which cryptocurrencies to trade

   - Start with 1-2 pairs

3. **Configure Risk**

   - Position size

   - Stop loss %

   - Take profit %

   - Trailing stop on/off

4. **Add Conditions**

   - Drag indicators: RSI, MACD, MA, etc.

   - Set thresholds: "RSI < 30"

   - Combine with AND/OR logic

5. **Save & Backtest**

   - Save your strategy

   - Test on historical data

**Example Strategy**:

```text

Strategy: Custom Scalper
Pairs: BTC/USDT, ETH/USDT
Position Size: 3%
Stop Loss: 1.5%
Take Profit: 3%

Entry Conditions:

- RSI < 35 AND

- Price < Lower Bollinger Band AND

- Volume > 1.5x Average

Exit Conditions:

- RSI > 65 OR

- Price > Upper Bollinger Band OR

- Take Profit hit OR

- Stop Loss hit

```text

## Backtesting

Test your strategy before risking real money!

### Running a Backtest

1. **Navigate to Backtest Tab**

2. **Configure Test**:

   - Strategy: Choose your strategy

   - Symbol: Select trading pair

   - Date Range: 90 days recommended

   - Initial Capital: $10,000 (or your amount)

3. **Advanced Options**:

   - Commission: 0.1% (typical)

   - Slippage: 0.05% (typical)

   - Monte Carlo: Optional (1000 iterations)

4. **Run & Analyze**:

   - Click "Run Backtest"

   - Review results

   - Check equity curve

   - Analyze metrics

### Interpreting Results

**Good Backtest Results**:

- ✅ Total Return: >30% annually

- ✅ Win Rate: >55%

- ✅ Sharpe Ratio: >1.5

- ✅ Max Drawdown: <15%

- ✅ Profit Factor: >1.5

**Warning Signs**:

- ❌ Win Rate: <45%

- ❌ Sharpe Ratio: <1.0

- ❌ Max Drawdown: >25%

- ❌ Inconsistent equity curve

**Example Good Backtest**:

```text

Period: 90 days
Initial Capital: $10,000
Final Capital: $13,450

Total Return: +34.5%
Total Trades: 64
Win Rate: 62.5%
Sharpe Ratio: 1.85
Max Drawdown: -8.2%
Profit Factor: 2.1

```text

## Going Live

### Pre-Launch Checklist

Before enabling live trading:

- [ ] Backtested strategy (>4 weeks data)

- [ ] Paper traded successfully (>2 weeks)

- [ ] Win rate >55% in paper trading

- [ ] Risk limits configured

- [ ] Notifications set up

- [ ] Exchange API tested

- [ ] Starting with small capital (<10% portfolio)

### Launch Process

1. **Start Small**

   ```

   Week 1: $500-$1000 capital
   Week 2-4: Monitor and adjust
   Week 5+: Scale up if successful

   ```

2. **Enable Live Trading**

   - Dashboard → Settings

   - Change mode to "Live Trading"

   - Confirm understanding of risks

   - Start bot

3. **Monitor Closely**

   - Check dashboard 2-3x daily (first week)

   - Review all trades

   - Watch for unusual behavior

   - Be ready to pause if needed

### What to Expect

**First Week**:

- 3-10 trades (depending on strategy)

- Small wins and losses

- Learning period for AI strategies

- Normal to see volatility

**First Month**:

- 20-50 trades

- Strategy performance stabilizes

- Win rate becomes clearer

- Can assess if profitable

## Best Practices

### Do's ✅

1. **Always Start with Paper Trading**

   - Test for at least 2 weeks

   - Verify strategies work

2. **Use Risk Management**

   - Never disable stop losses

   - Keep position sizes small (<5%)

   - Set daily drawdown limits

3. **Diversify Strategies**

   - Run 2-3 different strategies

   - Trade multiple pairs

   - Don't put all eggs in one basket

4. **Monitor Regularly**

   - Check performance daily

   - Review trade logs

   - Adjust as needed

5. **Keep Learning**

   - Study winning/losing trades

   - Understand why signals triggered

   - Improve strategy over time

### Don'ts ❌

1. **Don't Start with Large Capital**

   - Start small, scale gradually

   - Prove profitability first

2. **Don't Disable Risk Controls**

   - Stop losses are there for a reason

   - Drawdown limits protect you

3. **Don't Over-Optimize**

   - Avoid curve-fitting to backtest data

   - Keep strategies simple

4. **Don't Ignore Losses**

   - Losing trades are normal

   - Learn from them

5. **Don't Set and Forget**

   - Markets change

   - Strategies need updates

   - Stay involved

### Emergency Procedures

**If Things Go Wrong**:

1. **Stop the Bot**

   - Click "Stop" in dashboard

   - Or: `Ctrl+C` in terminal

2. **Close Open Positions**

   - Manually on exchange if needed

   - Assess damage

3. **Review Logs**

   - Check what happened

   - Identify the issue

4. **Adjust Strategy**

   - Fix problems

   - Backtest changes

   - Resume cautiously

## FAQs

**Q: How much money do I need to start?**
A: Minimum $500 for paper trading, $1000+ for live trading.

**Q: What's a good win rate?**
A: 55-65% is good. Even 50% can be profitable with good risk/reward.

**Q: How often should I check the bot?**
A: Daily for first month, then 2-3x per week.

**Q: Can I run multiple strategies?**
A: Yes! Recommended to diversify.

**Q: What if the market crashes?**
A: Bot will hit stop losses and drawdown limits to protect capital.

**Q: Is this guaranteed profit?**
A: No! Trading involves risk. Past performance doesn't guarantee future results.

## Support & Resources

- 📧 Email: support@cryptoai-bot.com

- 💬 Discord: [Community Server]

- 📚 Full Docs: [docs.cryptoai-bot.com]

- 🐛 Report Issues: [GitHub Issues]

- 📺 Video Tutorials: [YouTube Channel]

## Disclaimer

⚠️ **IMPORTANT RISK WARNING**

Trading cryptocurrencies involves substantial risk of loss and is not suitable for every investor. The valuation of cryptocurrencies may fluctuate, and, as a result, clients may lose more than their original investment.

- Past performance is not indicative of future results

- This bot does not guarantee profits

- Only invest what you can afford to lose

- Always start with paper trading

- Understand the risks before trading live

The developers of this software are not responsible for any financial losses incurred through its use.

---

**Happy Trading! 🚀**

