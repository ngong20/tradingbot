
# 🚀 Quick Start Guide

Get your CryptoAI Trading Bot running in 5 minutes!

## Prerequisites

- Python 3.9+ installed

- pip (Python package manager)

- Internet connection

## Step 1: Install (2 minutes)

```bash

# Navigate to the project folder

cd tradingbot

# Install dependencies

pip install -r requirements.txt

```text

## Step 2: Configure (2 minutes)

```bash

# Copy example config

cp config.example.env .env

# Edit configuration (use notepad, nano, or any text editor)

notepad .env  # Windows
nano .env     # Mac/Linux

```text

**Minimal configuration (for testing):**

```bash

# Just set these to get started:

DEFAULT_TRADING_MODE=paper
ENABLE_LIVE_TRADING=false

```text

**For real trading (add exchange API keys):**

```bash

BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
BINANCE_TESTNET=true  # Start with testnet!

```text

## Step 3: Initialize (30 seconds)

```bash

# Create database

python scripts/init_db.py

```text

## Step 4: Run (30 seconds)

**Choose ONE option:**

### Option A: Dashboard (Recommended for beginners)

```bash

# Terminal 1: Start API

python main.py

# Terminal 2: Start Dashboard

streamlit run dashboard/app.py

```text

Then open http://localhost:8501 in your browser

### Option B: Command Line

```bash

python scripts/start_bot.py

```text

### Option C: Docker (Advanced)

```bash

docker-compose up -d

```text

## Step 5: Test Your First Strategy (1 minute)

1. **Open Dashboard** (http://localhost:8501)

2. **Check Status**

   - Should show: 🟢 Bot Running (Paper Mode)

3. **Click "Start Trading"**

   - Bot will begin analyzing markets

   - Trades are simulated (no real money)

4. **Watch it work!**

   - View live signals in the Dashboard

   - Check Recent Trades table

   - Monitor P&L metrics

## What's Happening

The bot is now:

- ✅ Fetching real-time market data from exchanges

- ✅ Analyzing technical indicators (RSI, MACD, Moving Averages)

- ✅ Generating trading signals

- ✅ Executing simulated trades (Paper Trading)

- ✅ Managing risk automatically

## Next Steps

### 1. Understand Your Strategy

The bot starts with **3 default strategies**:

- **Scalping**: Quick trades on small movements

- **Trend Following**: Rides market momentum

- **Sentiment**: Uses news/social media analysis

### 2. Run a Backtest

```bash

python scripts/backtest_all_strategies.py

```text

This tests strategies on 90 days of historical data.

**Good results to look for:**

- Win Rate > 55%

- Sharpe Ratio > 1.5

- Max Drawdown < 15%

### 3. Customize Your Strategy

**In the Dashboard:**

1. Go to "Strategy Builder"

2. Adjust parameters:

   - RSI thresholds

   - Moving average periods

   - Position sizes

   - Stop loss %

3. Save and backtest

**Example customization:**

```text

Strategy: Conservative Scalping

- RSI Oversold: 25 (more selective)

- Stop Loss: 1.5% (tighter)

- Position Size: 3% (smaller)

- Take Profit: 2.5% (realistic)

```text

### 4. Paper Trade for 2+ Weeks

**Before using real money:**

- Run in paper mode for at least 2 weeks

- Verify consistent profitability

- Understand all trades (why they happened)

- Check win rate is stable

### 5. Go Live (When Ready)

**Checklist before live trading:**

- [ ] Paper traded successfully for 2+ weeks

- [ ] Backtested with positive results

- [ ] Win rate > 55%

- [ ] Understand all strategy parameters

- [ ] Have emergency stop plan

- [ ] Starting with small capital (<10% of portfolio)

**To enable live trading:**

1. Get exchange API keys:

   - Go to your exchange (e.g., Binance)

   - Create API key

   - Enable "Spot Trading" permission

   - Add IP whitelist (security)

2. Update `.env`:

   ```bash

   DEFAULT_TRADING_MODE=live
   ENABLE_LIVE_TRADING=true
   BINANCE_API_KEY=your_real_api_key
   BINANCE_API_SECRET=your_real_secret
   BINANCE_TESTNET=false

   ```

3. **Start small:**

   ```bash

   # First live trade with minimal capital
   MAX_POSITION_SIZE_PCT=1.0  # Only 1% per trade

   ```

4. **Monitor closely:**

   - Check dashboard multiple times daily

   - Review every trade

   - Be ready to stop if needed

## Common Commands

```bash

# Check bot status

curl http://localhost:8000/api/v1/status

# View logs

tail -f logs/trading.log

# Run backtest

python scripts/backtest_all_strategies.py

# Stop bot (if running in terminal)

Ctrl + C

# Restart bot

python scripts/start_bot.py

```text

## Quick Troubleshooting

### Bot won't start

```bash

# Check Python version

python --version  # Should be 3.9+

# Reinstall dependencies

pip install -r requirements.txt --upgrade

```text

### No trades happening

- Check: Bot is in "paper" mode (safe for testing)

- Strategies need strong signals (60%+ confidence)

- Markets might not have opportunities right now

- This is normal - wait and monitor

### Dashboard shows errors

```bash

# Ensure API is running first

python main.py

# Then start dashboard in new terminal

streamlit run dashboard/app.py

```text

### Need help

- Check: [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)

- Discord: [Community Support]

- Email: support@cryptoai-bot.com

## Learning Resources

- **Full User Guide**: [docs/USER_GUIDE.md](docs/USER_GUIDE.md)

- **API Documentation**: [docs/API_REFERENCE.md](docs/API_REFERENCE.md)

- **Deployment Guide**: [docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md)

- **Strategy Details**: [docs/STRATEGIES.md](docs/STRATEGIES.md) (see below)

## Example: Your First Hour

**Minute 0-5: Setup**

```bash

pip install -r requirements.txt
cp config.example.env .env
python scripts/init_db.py

```text

**Minute 5-10: Start Bot**

```bash

# Terminal 1

python main.py

# Terminal 2

streamlit run dashboard/app.py

```text

**Minute 10-20: Explore Dashboard**

- Watch signals being generated

- See simulated trades

- Review performance metrics

**Minute 20-40: Run Backtest**

```bash

python scripts/backtest_all_strategies.py

```text

Review which strategy performed best.

**Minute 40-60: Customize**

- Go to Strategy Builder

- Adjust parameters

- Save your custom strategy

## Safety Reminders ⚠️

1. **Start with Paper Trading** - No real money at risk

2. **Backtest First** - Verify strategy works

3. **Start Small** - Use minimal capital when going live

4. **Set Stop Losses** - Always protect your capital

5. **Monitor Regularly** - Don't set and forget

6. **Understand Risks** - Trading can result in losses

## Success Tips 💡

1. **Be Patient**: Good trades take time

2. **Follow the Data**: Trust backtests, not emotions

3. **Risk Management**: Protect capital first, profits second

4. **Keep Learning**: Study your winning AND losing trades

5. **Stay Updated**: Markets change, strategies must adapt

---

## Ready? Let's Go! 🚀

```bash

# Start your trading journey

python main.py
streamlit run dashboard/app.py

```text

**Happy Trading!** Remember: Start with paper trading, test thoroughly, and never risk more than you can afford to lose.

---

**Questions?** Check the [docs/](docs/) folder or reach out to support!

