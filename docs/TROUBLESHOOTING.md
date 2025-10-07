
# Troubleshooting Guide

Common issues and solutions for the CryptoAI Trading Bot.

## Installation Issues

### Issue: `pip install` fails for ta-lib

**Error:**

```text

ERROR: Could not build wheels for TA-Lib

```text

**Solution:**

**Windows:**

```bash

# Download precompiled wheel from:

# https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib

pip install TA_Lib-0.4.28-cp39-cp39-win_amd64.whl

```text

**Mac:**

```bash

brew install ta-lib
pip install ta-lib

```text

**Linux:**

```bash

wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
tar -xzf ta-lib-0.4.0-src.tar.gz
cd ta-lib/
./configure --prefix=/usr
make
sudo make install
pip install ta-lib

```text

### Issue: Database connection error

**Error:**

```text

sqlalchemy.exc.OperationalError: could not connect to server

```text

**Solution:**

1. Check DATABASE_URL in `.env` file

2. Ensure PostgreSQL is running:

   ```bash

   # Check status
   docker-compose ps

   # Restart database
   docker-compose restart db

   ```

3. For SQLite (development):

   ```bash

   # Change in .env
   DATABASE_URL=sqlite:///./tradingbot.db

   ```

## Exchange Connection Issues

### Issue: Exchange authentication fails

**Error:**

```text

ccxt.AuthenticationError: API key invalid

```text

**Solutions:**

1. **Verify API Keys:**

   - Check keys are correctly copied (no extra spaces)

   - Ensure keys haven't expired

   - Verify API permissions (need "Read" and "Trade")

2. **Check IP Whitelist:**

   - Some exchanges require IP whitelisting

   - Add your IP to exchange settings

   - Use VPN if exchange blocked in your region

3. **Testnet vs Live:**

   ```bash

   # Ensure correct mode in .env
   BINANCE_TESTNET=true  # For testing

   ```

### Issue: Rate limit exceeded

**Error:**

```text

ccxt.RateLimitExceeded: binance {"code":-1003}

```text

**Solution:**

```python

# In config/settings.py, adjust:

EXCHANGE_RATE_LIMIT=5/second  # Reduce frequency

```text

## Trading Issues

### Issue: No trades being executed

**Checklist:**

1. **Bot is running:**

   ```bash

   curl http://localhost:8000/api/v1/status
   # Should show: "is_running": true

   ```

2. **Strategies are active:**

   - Check dashboard → Strategies

   - Ensure at least one strategy is enabled

3. **Signals not strong enough:**

   - Signals require 60%+ confidence by default

   - Lower threshold in strategy parameters

4. **Risk limits hit:**

   - Check daily drawdown limit

   - Verify max concurrent trades not reached

   - Review position size limits

5. **Check logs:**

   ```bash

   # View detailed logs
   tail -f logs/trading.log

   ```

### Issue: All trades losing money

**Diagnosis Steps:**

1. **Run backtest first:**

   ```bash

   python scripts/backtest_all_strategies.py

   ```

2. **Check market conditions:**

   - Strategies perform differently in different markets

   - Scalping works in sideways markets

   - Trend following needs trending markets

3. **Review parameters:**

   - Default parameters might not suit current market

   - Adjust RSI thresholds, MA periods, etc.

4. **Slippage and fees:**

   - High-frequency strategies affected by fees

   - Check commission settings match reality

### Issue: Positions not closing

**Solutions:**

1. **Check stop-loss settings:**

   ```python

   # Verify in risk manager
   USE_TRAILING_STOP=true
   DEFAULT_STOP_LOSS_PCT=2.0

   ```

2. **Manual close if needed:**

   - Go to exchange

   - Manually close positions

   - Then restart bot

3. **Review exit conditions:**

   - Check strategy exit logic

   - Ensure conditions can be met

## Dashboard Issues

### Issue: Dashboard won't start

**Error:**

```text

streamlit: command not found

```text

**Solution:**

```bash

pip install streamlit
streamlit run dashboard/app.py

```text

### Issue: Dashboard shows "API not reachable"

**Solutions:**

1. **Start the API first:**

   ```bash

   # Terminal 1
   python main.py

   # Terminal 2 (after API starts)
   streamlit run dashboard/app.py

   ```

2. **Check API URL:**

   ```python

   # In dashboard/app.py, verify:
   API_URL = "http://localhost:8000/api/v1"

   ```

3. **Firewall blocking:**

   ```bash

   # Allow port 8000
   sudo ufw allow 8000

   ```

## Sentiment Analysis Issues

### Issue: Sentiment always returns 0

**Reasons:**

1. **API keys not configured:**

   ```bash

   # Add to .env
   NEWS_API_KEY=your_key
   TWITTER_BEARER_TOKEN=your_token

   ```

2. **API rate limits:**

   - Free tier APIs have limits

   - Reduce update frequency

3. **No recent data:**

   - Increase `hours_back` parameter

   - Try more popular coins (BTC, ETH)

### Issue: Twitter/Reddit APIs not working

**Solutions:**

1. **Install dependencies:**

   ```bash

   pip install tweepy praw newsapi-python

   ```

2. **Get API credentials:**

   - Twitter: https://developer.twitter.com

   - Reddit: https://www.reddit.com/prefs/apps

   - News: https://newsapi.org

## Performance Issues

### Issue: Bot is slow

**Optimizations:**

1. **Reduce update frequency:**

   ```python

   # In trading loop
   await trading_engine.run_trading_loop(
       interval_seconds=300  # 5 minutes instead of 1
   )

   ```

2. **Limit trading pairs:**

   ```python

   # Trade fewer pairs
   ['BTC/USDT', 'ETH/USDT']  # Instead of 10 pairs

   ```

3. **Disable sentiment analysis:**

   ```bash

   ENABLE_SENTIMENT_ANALYSIS=false

   ```

4. **Use Redis caching:**

   ```bash

   # Ensure Redis is running
   docker-compose up -d redis

   ```

### Issue: High memory usage

**Solutions:**

1. **Limit historical data:**

   ```python

   # In exchange.py, reduce limit
   limit=100  # Instead of 1000

   ```

2. **Clear old data:**

   ```sql

   -- In database
   DELETE FROM market_data WHERE timestamp < NOW() - INTERVAL '30 days';

   ```

## Notification Issues

### Issue: Telegram notifications not working

**Debug Steps:**

1. **Verify bot token:**

   ```bash

   curl https://api.telegram.org/bot<YOUR_TOKEN>/getMe

   ```

2. **Get your chat ID:**

   ```bash

   # Send message to your bot, then:
   curl https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates

   ```

3. **Test notification:**

   ```bash

   curl -X POST http://localhost:8000/api/v1/notifications/test?channel=telegram

   ```

### Issue: Email notifications failing

**Solutions:**

1. **Check SendGrid API key:**

   - Verify key is active

   - Check sending limits

2. **Verify sender email:**

   - Must be verified in SendGrid

   - Check spam folder

## Docker Issues

### Issue: Docker containers won't start

**Solutions:**

1. **Check Docker is running:**

   ```bash

   docker --version
   docker-compose --version

   ```

2. **View logs:**

   ```bash

   docker-compose logs bot-api

   ```

3. **Rebuild containers:**

   ```bash

   docker-compose down
   docker-compose build --no-cache
   docker-compose up -d

   ```

4. **Port conflicts:**

   ```bash

   # Check if ports in use
   netstat -an | grep 8000

   # Change ports in docker-compose.yml
   ports:

     - "8001:8000"  # Use different port

   ```

## Data Issues

### Issue: Indicators showing NaN

**Cause:** Not enough historical data

**Solution:**

```python

# Ensure minimum candles

if len(market_data) < 200:
    return Signal('hold', 0.0, 'Insufficient data', ...)

```text

### Issue: Backtest results unrealistic

**Checks:**

1. **Commission too low:**

   ```python

   # Use realistic fees
   commission=0.001  # 0.1%
   slippage=0.0005   # 0.05%

   ```

2. **Look-ahead bias:**

   - Ensure indicators calculated on past data only

   - Don't use future data in signals

3. **Overfitting:**

   - Test on different time periods

   - Use walk-forward optimization

## Getting Help

### Before Asking for Help

1. **Check logs:**

   ```bash

   tail -f logs/trading.log

   ```

2. **Enable debug mode:**

   ```bash

   # In .env
   DEBUG=true
   LOG_LEVEL=DEBUG

   ```

3. **Test individual components:**

   ```bash

   # Test exchange connection
   python -c "from core.exchange import *; initialize_default_exchanges()"

   # Test strategy
   python -c "from strategies.scalping_strategy import *; print(ScalpingStrategy())"

   ```

### How to Report Issues

Include:

1. Error message (full traceback)

2. Configuration (hide API keys!)

3. Steps to reproduce

4. What you've tried

5. System info (OS, Python version)

**Template:**

```markdown

**Environment:**

- OS: Windows 10

- Python: 3.9.7

- Bot Version: 1.0.0

**Issue:**
Bot crashes when starting

**Error:**
[Paste full error here]

**Steps to Reproduce:**

1. Start bot with `python main.py`

2. Error appears immediately

**What I've Tried:**

- Reinstalled dependencies

- Checked .env file

```text

### Community Support

- Discord: [Join Server]

- GitHub Issues: [Report Bug]

- Email: support@cryptoai-bot.com

## Emergency Procedures

### Bot is making bad trades

**Immediate Actions:**

1. **Stop the bot:**

   ```bash

   # Click Stop in dashboard
   # OR press Ctrl+C
   # OR kill process

   ```

2. **Close all positions:**

   - Log into exchange

   - Manually close all open positions

3. **Review what happened:**

   - Check trade logs

   - Review signals that triggered

   - Identify the issue

4. **Fix and test:**

   - Fix the problem

   - Backtest changes

   - Paper trade before going live again

### Database corruption

**Recovery:**

1. **Stop bot**

2. **Restore from backup:**

   ```bash

   psql tradingbot < backup_20240115.sql

   ```

3. **If no backup, reinitialize:**

   ```bash

   python scripts/init_db.py

   ```

### Lost API access

**If exchange API compromised:**

1. Immediately revoke API keys in exchange

2. Generate new keys

3. Update `.env` file

4. Restart bot

## Prevention Tips

1. **Always start with paper trading**

2. **Backtest thoroughly (90+ days)**

3. **Start with small capital**

4. **Set strict risk limits**

5. **Monitor regularly**

6. **Keep bot and dependencies updated**

7. **Have backups of configs and database**

8. **Use strong, unique API keys**

---

**Still stuck? Contact support with detailed information!**

