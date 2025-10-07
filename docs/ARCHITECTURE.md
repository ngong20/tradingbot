
# System Architecture

## Overview

CryptoAI Trading Bot is a modular, event-driven trading system designed for cryptocurrency markets. The architecture emphasizes scalability, reliability, and ease of use.

## Architecture Diagram

```text

┌─────────────────────────────────────────────────────────────────┐
│                         User Interfaces                          │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │  Web Dashboard   │  │   REST API       │  │   CLI Tools   │ │
│  │   (Streamlit)    │  │   (FastAPI)      │  │   (Scripts)   │ │
│  └──────────────────┘  └──────────────────┘  └───────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Application Layer                           │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                   Trading Engine (Core)                   │  │
│  │  • Strategy Execution                                     │  │
│  │  • Signal Processing                                      │  │
│  │  • Order Management                                       │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    ▼            ▼            ▼
┌─────────────┐ ┌─────────────┐ ┌──────────────┐ ┌──────────────┐
│  Strategy   │ │    Risk     │ │   Analysis   │ │ Notification │
│  Manager    │ │  Manager    │ │   Engine     │ │   Manager    │
└─────────────┘ └─────────────┘ └──────────────┘ └──────────────┘
                                 │
                    ┌────────────┼────────────┐
                    ▼            ▼            ▼
┌─────────────┐ ┌─────────────┐ ┌──────────────┐
│  Exchange   │ │  Sentiment  │ │  Technical   │
│  Connector  │ │  Analyzer   │ │  Indicators  │
│   (CCXT)    │ │             │ │              │
└─────────────┘ └─────────────┘ └──────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Data Layer                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  PostgreSQL  │  │    Redis     │  │   External APIs      │  │
│  │  (Main DB)   │  │  (Cache)     │  │  • News • Twitter    │  │
│  └──────────────┘  └──────────────┘  │  • Reddit • Exchanges│  │
│                                       └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘

```text

## Core Components

### 1. Trading Engine (`core/trading_engine.py`)

**Responsibilities:**

- Coordinate all trading activities

- Execute strategies in parallel

- Manage trading loop lifecycle

- Handle position monitoring

**Key Features:**

- Multi-strategy support

- Async/await for performance

- Paper trading simulation

- Real-time position updates

**Flow:**

```python

1. Fetch market data → 2. Add indicators → 3. Get sentiment
→ 4. Analyze with strategies → 5. Generate signals
→ 6. Check risk limits → 7. Execute trades → 8. Update positions

```text

### 2. Risk Manager (`core/risk_manager.py`)

**Responsibilities:**

- Position sizing

- Stop-loss management

- Drawdown monitoring

- Portfolio risk limits

**Key Algorithms:**

**Position Sizing:**

```python

position_size = (account_balance * max_position_pct * confidence) / price

# Adjusted for volatility:

if volatility > threshold:
    position_size *= (1 - volatility_adjustment)

```text

**Dynamic Stop Loss:**

```python

# ATR-based (adaptive)

stop_loss = entry_price - (ATR * multiplier)

# Percentage-based (fixed)

stop_loss = entry_price * (1 - stop_loss_pct)

```text

**Trailing Stop:**

```python

# Moves with price

if current_price > previous_high:
    trailing_stop = current_price * (1 - trailing_pct)

```text

### 3. Exchange Manager (`core/exchange.py`)

**Responsibilities:**

- Multi-exchange connectivity

- Order execution

- Market data fetching

- API rate limiting

**Supported Exchanges:**

- Binance

- Coinbase Pro

- Kraken

- Bybit

- Extensible via CCXT

**Features:**

- Automatic rate limiting

- Testnet/sandbox support

- Error handling & retries

- Arbitrage detection

### 4. Strategy System (`strategies/`)

**Base Strategy Pattern:**

```python

class BaseStrategy(ABC):
    @abstractmethod
    async def analyze(market_data, sentiment, ...) -> Signal:
        """Generate trading signal"""
        pass

    @abstractmethod
    def get_entry_conditions() -> List[str]:
        """Define when to enter"""
        pass

    @abstractmethod
    def get_exit_conditions() -> List[str]:
        """Define when to exit"""
        pass

```text

**Available Strategies:**

1. **Scalping Strategy**

   - Technical: RSI + Bollinger Bands

   - Timeframe: 1m-15m

   - Target: 0.5-1% per trade

2. **Trend Following**

   - Technical: MA crossovers + MACD + ADX

   - Timeframe: 1h-4h

   - Target: 3-10% per trade

3. **Sentiment Strategy**

   - Sources: News + Twitter + Reddit

   - Technical confirmation: RSI + MACD

   - Timeframe: 30m-1h

4. **AI Adaptive**

   - ML: Random Forest classifier

   - Features: Multiple indicators + sentiment

   - Auto-retraining: Every 100 candles

### 5. Analysis Engine

#### Technical Indicators (`analysis/indicators.py`)

**Implemented:**

- Trend: SMA, EMA, MACD, ADX

- Momentum: RSI, Stochastic

- Volatility: Bollinger Bands, ATR

- Volume: OBV, Volume SMA

- Support/Resistance detection

- Pattern recognition

#### Sentiment Analyzer (`analysis/sentiment.py`)

**Data Sources:**

- NewsAPI: News articles

- Twitter API: Tweets

- Reddit API: Subreddit posts

**Processing:**

```python

1. Fetch data from sources

2. Filter by relevance (keywords)

3. Analyze with VADER sentiment

4. Aggregate weighted score

5. Combine with technical indicators

```text

**Output:**

```python

{
    'combined_score': 0.68,      # -1 to 1
    'interpretation': 'Bullish',
    'sources': 315,
    'breakdown': {
        'news': {'score': 0.72, 'count': 15},
        'twitter': {'score': 0.65, 'count': 247},
        'reddit': {'score': 0.67, 'count': 53}
    }
}

```text

### 6. Backtesting Engine (`backtesting/backtest_engine.py`)

**Features:**

- Historical simulation

- Commission & slippage modeling

- Monte Carlo analysis

- Walk-forward optimization

**Metrics Calculated:**

- Total return & win rate

- Sharpe ratio

- Maximum drawdown

- Profit factor

- Average trade P&L

**Monte Carlo Simulation:**

```python

1. Run initial backtest → get trade distribution

2. For each iteration:

   - Randomly sample trades with replacement

   - Calculate final return

3. Analyze distribution:

   - Mean, median, std dev

   - Percentiles (5%, 25%, 75%, 95%)

   - Probability of profit

```text

### 7. Notification System (`notifications/notifier.py`)

**Channels:**

- Telegram (instant)

- Discord (webhooks)

- Email (SendGrid)

- SMS (Twilio)

**Event Types:**

- Trade opened/closed

- Risk alerts

- System errors

- Daily summaries

**Architecture:**

```python

NotificationManager
  ├── TelegramNotifier
  ├── DiscordNotifier
  ├── EmailNotifier
  └── SMSNotifier

# Usage:

await notification_manager.notify_trade_opened({...})

```text

## Data Models

### Database Schema (`models/database.py`)

**Core Tables:**

1. **Users**

   - Authentication

   - Preferences

   - API configurations

2. **Strategies**

   - Strategy definitions

   - Parameters (JSON)

   - Performance metrics

3. **Trades**

   - Entry/exit prices

   - P&L calculations

   - AI decision explanations

4. **Market Data**

   - OHLCV data

   - Calculated indicators

   - Multi-timeframe support

5. **Sentiment Data**

   - Source tracking

   - Score history

   - Raw text (optional)

6. **Performance Metrics**

   - Daily aggregations

   - Portfolio value

   - Risk metrics

7. **Audit Logs**

   - All bot actions

   - User activity

   - Compliance trail

## Data Flow

### Real-Time Trading Flow

```text

1. MARKET DATA COLLECTION
   ├── Exchange WebSocket → Market prices
   ├── REST API → Order books
   └── Historical → OHLCV data

2. INDICATOR CALCULATION
   ├── Technical indicators → pandas-ta
   ├── Support/Resistance → Price levels
   └── Pattern detection → Chart patterns

3. SENTIMENT ANALYSIS
   ├── News API → Articles
   ├── Twitter API → Tweets
   ├── Reddit API → Posts
   └── VADER → Sentiment scores

4. STRATEGY ANALYSIS
   ├── Combine market data + indicators + sentiment
   ├── Each strategy → Generate signal
   └── Signal aggregation → Confidence score

5. RISK VALIDATION
   ├── Check drawdown limits
   ├── Validate position size
   ├── Verify concurrent trades
   └── Calculate stop-loss/take-profit

6. TRADE EXECUTION
   ├── Create order (market/limit)
   ├── Submit to exchange
   ├── Track order status
   └── Update database

7. POSITION MONITORING
   ├── Real-time price updates
   ├── Check exit conditions
   ├── Update trailing stops
   └── Close when triggered

8. NOTIFICATION
   ├── Send trade alerts
   ├── Update dashboard
   └── Log for audit

```text

### Backtest Flow

```text

1. HISTORICAL DATA
   ├── Load OHLCV data
   └── Calculate indicators

2. SIMULATION
   ├── For each candle:
   │   ├── Strategy analysis
   │   ├── Signal generation
   │   ├── Position management
   │   └── P&L calculation
   └── Track equity curve

3. ANALYSIS
   ├── Calculate metrics
   ├── Generate reports
   └── Visualize results

```text

## Security Architecture

### API Key Protection

```python

1. Encryption at rest (Fernet)

2. Decryption only in memory

3. Never logged or exposed

4. Rotation support

```text

### Authentication

```python

1. JWT tokens for API

2. Secure password hashing (bcrypt)

3. Session management

4. IP whitelisting (optional)

```text

### Audit Trail

```python

1. Log all actions

2. Track user activity

3. Record trade decisions

4. Maintain compliance

```text

## Scalability

### Horizontal Scaling

**Current (Single Instance):**

- Handles 5-10 strategies

- 10-20 trading pairs

- Sub-second response

**Future (Multi-Instance):**

```text

Load Balancer
  ├── Bot Instance 1 (Strategies 1-3)
  ├── Bot Instance 2 (Strategies 4-6)
  └── Bot Instance 3 (Strategies 7-9)
     │
     └── Shared PostgreSQL + Redis

```text

### Performance Optimizations

1. **Caching (Redis)**

   - Market data (1-5 min TTL)

   - Indicators (5-15 min TTL)

   - Sentiment scores (30-60 min TTL)

2. **Async Operations**

   - Parallel strategy execution

   - Concurrent API calls

   - Non-blocking I/O

3. **Database**

   - Indexed queries

   - Connection pooling

   - Batch inserts

## Deployment Architecture

### Development

```text

Developer Machine
  └── SQLite + Local Redis
      └── Single Process

```text

### Staging

```text

VPS/Cloud
  ├── Docker Compose
  │   ├── API Container
  │   ├── Dashboard Container
  │   └── Background Workers
  └── PostgreSQL + Redis

```text

### Production

```text

Kubernetes Cluster
  ├── API Pods (auto-scale)
  ├── Worker Pods (auto-scale)
  ├── Dashboard Pods
  ├── Managed PostgreSQL (RDS/Cloud SQL)
  ├── Managed Redis (ElastiCache)
  └── Load Balancer

```text

## Monitoring & Observability

### Logging

- Structured logging (JSON)

- Log levels: DEBUG, INFO, WARNING, ERROR

- Centralized collection (optional)

### Metrics

- Prometheus endpoints

- Custom metrics:

  - Trades per minute

  - Strategy performance

  - API response times

  - Error rates

### Alerting

- Critical errors → SMS/Phone

- Risk alerts → Telegram/Discord

- Daily summaries → Email

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.9+, FastAPI, asyncio |
| **Database** | PostgreSQL, SQLAlchemy |
| **Cache** | Redis |
| **Exchange** | CCXT library |
| **ML/AI** | scikit-learn, TensorFlow |
| **Indicators** | pandas-ta, TA-Lib |
| **Sentiment** | VADER, NewsAPI, Tweepy, PRAW |
| **Frontend** | Streamlit |
| **Deployment** | Docker, docker-compose |
| **Monitoring** | Loguru, Prometheus, Sentry |

## Extension Points

### Adding New Strategy

```python

# strategies/my_strategy.py

class MyStrategy(BaseStrategy):
    async def analyze(self, market_data, sentiment, ...):
        # Your logic
        return Signal(...)

```text

### Adding New Exchange

```python

# Automatically supported via CCXT

exchange_manager.add_exchange('new_exchange', api_key, secret)

```text

### Adding New Indicator

```python

# analysis/indicators.py

@staticmethod
def my_indicator(df):
    # Calculate
    return df

```text

### Adding New Notification Channel

```python

# notifications/notifier.py

class SlackNotifier(NotificationChannel):
    async def send(self, message, subject=None):
        # Implementation
        pass

```text

## Best Practices

1. **Always use async/await** for I/O operations

2. **Cache expensive calculations** (indicators, sentiment)

3. **Log all trades** with full context

4. **Validate all inputs** before execution

5. **Handle errors gracefully** with retries

6. **Test strategies** before deployment

7. **Monitor resource usage** (memory, CPU)

8. **Keep API keys secure** (encrypted, never logged)

## Future Enhancements

- [ ] WebSocket support for real-time updates

- [ ] Advanced AI models (LSTM, Transformers)

- [ ] Multi-timeframe analysis

- [ ] Options/futures trading

- [ ] DeFi integration

- [ ] Social trading (copy trading)

- [ ] Mobile app

- [ ] Advanced backtesting (genetic algorithms)

- [ ] Custom plugin system

---

For more details, see:

- [User Guide](USER_GUIDE.md)

- [API Reference](API_REFERENCE.md)

- [Deployment Guide](DEPLOYMENT_GUIDE.md)

