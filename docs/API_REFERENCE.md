
# API Reference

Complete API documentation for the CryptoAI Trading Bot.

## Base URL

```text

http://localhost:8000/api/v1

```text

## Authentication

Currently, the API uses JWT tokens for authentication (can be enabled in settings).

```bash

# Get token (future feature)

POST /api/v1/auth/login

```text

## Endpoints

### Status & Health

#### Get Bot Status

```http

GET /api/v1/status

```text

**Response:**

```json

{
  "is_running": true,
  "is_paper_trading": true,
  "active_strategies": 3,
  "open_positions": 2,
  "signals_generated": 145,
  "trades_executed": 38,
  "performance": {
    "total_trades": 38,
    "win_rate": 63.2,
    "total_pnl": 1250.50
  },
  "last_update": "2024-01-15T10:30:00"
}

```text

### Trading Control

#### Start Trading

```http

POST /api/v1/trading/start

```text

**Response:**

```json

{
  "message": "Trading started",
  "mode": "paper",
  "strategies": 3
}

```text

#### Stop Trading

```http

POST /api/v1/trading/stop

```text

**Response:**

```json

{
  "message": "Trading stopped"
}

```text

### Strategies

#### List Strategies

```http

GET /api/v1/strategies

```text

**Response:**

```json

[
  {
    "id": 1,
    "name": "Scalping BTC",
    "strategy_type": "scalping",
    "is_active": true,
    "is_paper_trading": true,
    "total_trades": 25,
    "winning_trades": 16,
    "total_profit_loss": 450.25
  }
]

```text

#### Create Strategy

```http

POST /api/v1/strategies

```text

**Request Body:**

```json

{
  "name": "My Custom Strategy",
  "strategy_type": "trend_following",
  "parameters": {
    "fast_ma": 20,
    "slow_ma": 50,
    "adx_threshold": 25
  },
  "trading_pairs": ["BTC/USDT", "ETH/USDT"],
  "is_paper_trading": true
}

```text

**Response:**

```json

{
  "id": 2,
  "name": "My Custom Strategy",
  "strategy_type": "trend_following",
  "created_at": "2024-01-15T10:30:00"
}

```text

### Trades

#### List Trades

```http

GET /api/v1/trades?limit=100

```text

**Query Parameters:**

- `limit` (optional): Number of trades to return (default: 100)

- `symbol` (optional): Filter by trading pair

- `status` (optional): Filter by status (open, closed, cancelled)

**Response:**

```json

[
  {
    "id": 123,
    "symbol": "BTC/USDT",
    "side": "buy",
    "entry_price": 42150.00,
    "exit_price": 42580.00,
    "quantity": 0.01,
    "profit_loss": 4.30,
    "profit_loss_pct": 1.02,
    "entry_reason": "RSI oversold + bullish sentiment",
    "exit_reason": "Take profit hit",
    "status": "closed",
    "is_paper_trade": true,
    "entry_time": "2024-01-15T08:00:00",
    "exit_time": "2024-01-15T10:30:00"
  }
]

```text

### Performance

#### Get Performance Metrics

```http

GET /api/v1/performance

```text

**Response:**

```json

{
  "total_trades": 38,
  "winning_trades": 24,
  "losing_trades": 14,
  "win_rate": 63.16,
  "total_pnl": 1250.50,
  "daily_pnl": 85.25,
  "avg_pnl": 32.91,
  "max_win": 125.50,
  "max_loss": -45.30,
  "profit_factor": 2.15,
  "current_drawdown": -3.5,
  "open_positions": 2
}

```text

### Market Data

#### Get Market Data

```http

GET /api/v1/market/{symbol}

```text

**Example:**

```http

GET /api/v1/market/BTC/USDT

```text

**Response:**

```json

{
  "symbol": "BTC/USDT",
  "last": 42580.50,
  "bid": 42578.00,
  "ask": 42582.00,
  "high": 43200.00,
  "low": 42100.00,
  "volume": 15234.56,
  "timestamp": "2024-01-15T10:30:00"
}

```text

### Sentiment Analysis

#### Get Sentiment

```http

GET /api/v1/sentiment/{symbol}

```text

**Example:**

```http

GET /api/v1/sentiment/BTC

```text

**Response:**

```json

{
  "symbol": "BTC",
  "combined_score": 0.68,
  "interpretation": "Bullish",
  "breakdown": {
    "news": {
      "score": 0.72,
      "count": 15
    },
    "twitter": {
      "score": 0.65,
      "count": 247
    },
    "reddit": {
      "score": 0.67,
      "count": 53
    }
  },
  "total_sources": 315,
  "timestamp": "2024-01-15T10:30:00"
}

```text

### Backtesting

#### Run Backtest

```http

POST /api/v1/backtest

```text

**Request Body:**

```json

{
  "strategy_type": "scalping",
  "symbol": "BTC/USDT",
  "start_date": "2023-10-01",
  "end_date": "2024-01-01",
  "initial_capital": 10000.0,
  "parameters": {
    "rsi_oversold": 30,
    "rsi_overbought": 70
  }
}

```text

**Response:**

```json

{
  "total_return": 34.5,
  "total_return_pct": 34.5,
  "total_trades": 64,
  "win_rate": 62.5,
  "sharpe_ratio": 1.85,
  "max_drawdown": -8.2,
  "profit_factor": 2.1
}

```text

### Notifications

#### Test Notification

```http

POST /api/v1/notifications/test?channel=telegram

```text

**Query Parameters:**

- `channel`: Notification channel (telegram, discord, email, sms)

**Response:**

```json

{
  "message": "Test notification sent to telegram"
}

```text

## Error Responses

All endpoints return standard HTTP status codes:

- `200`: Success

- `400`: Bad Request

- `401`: Unauthorized

- `404`: Not Found

- `500`: Internal Server Error

**Error Response Format:**

```json

{
  "detail": "Error message here"
}

```text

## Rate Limiting

- API calls: 100 requests per minute

- Exchange calls: 10 requests per second

## WebSocket Support (Future)

Real-time updates via WebSocket:

```javascript

ws://localhost:8000/ws/trades
ws://localhost:8000/ws/status

```text

## Code Examples

### Python

```python

import requests

# Get status

response = requests.get("http://localhost:8000/api/v1/status")
status = response.json()
print(f"Bot running: {status['is_running']}")

# Create strategy

strategy_data = {
    "name": "My Strategy",
    "strategy_type": "scalping",
    "parameters": {"rsi_oversold": 30},
    "trading_pairs": ["BTC/USDT"],
    "is_paper_trading": True
}
response = requests.post(
    "http://localhost:8000/api/v1/strategies",
    json=strategy_data
)
print(response.json())

```text

### JavaScript

```javascript

// Get status
fetch('http://localhost:8000/api/v1/status')
  .then(response => response.json())
  .then(data => console.log(data));

// Create strategy
fetch('http://localhost:8000/api/v1/strategies', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    name: 'My Strategy',
    strategy_type: 'scalping',
    parameters: {rsi_oversold: 30},
    trading_pairs: ['BTC/USDT'],
    is_paper_trading: true
  })
})
.then(response => response.json())
.then(data => console.log(data));

```text

### cURL

```bash

# Get status

curl http://localhost:8000/api/v1/status

# Start trading

curl -X POST http://localhost:8000/api/v1/trading/start

# Get trades

curl "http://localhost:8000/api/v1/trades?limit=10"

```text

## SDK (Future)

Official Python SDK coming soon:

```python

from cryptoai import TradingBot

bot = TradingBot(api_key="your-key")
bot.start_trading()
status = bot.get_status()

```text

