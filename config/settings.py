"""
Configuration settings for the trading bot.
Uses environment variables with sensible defaults.
"""
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Application
    app_name: str = "CryptoAI Trading Bot"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = True
    secret_key: str = "change-this-in-production"
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/api/v1"
    
    # Database
    database_url: str = "sqlite:///./tradingbot.db"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # Exchange API Keys
    binance_api_key: Optional[str] = None
    binance_api_secret: Optional[str] = None
    binance_testnet: bool = True
    
    coinbase_api_key: Optional[str] = None
    coinbase_api_secret: Optional[str] = None
    coinbase_passphrase: Optional[str] = None
    
    kraken_api_key: Optional[str] = None
    kraken_api_secret: Optional[str] = None
    
    bybit_api_key: Optional[str] = None
    bybit_api_secret: Optional[str] = None
    
    # News & Sentiment
    news_api_key: Optional[str] = None
    twitter_bearer_token: Optional[str] = None
    reddit_client_id: Optional[str] = None
    reddit_client_secret: Optional[str] = None
    reddit_user_agent: str = "CryptoAI Trading Bot"
    
    # AI Services
    openai_api_key: Optional[str] = None
    huggingface_api_key: Optional[str] = None
    
    # Notifications
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    discord_webhook_url: Optional[str] = None
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_from_number: Optional[str] = None
    sendgrid_api_key: Optional[str] = None
    smtp_from_email: str = "bot@cryptoai.com"
    
    # Trading Configuration
    default_trading_mode: str = "paper"  # paper, live
    default_exchange: str = "binance"
    default_base_currency: str = "USDT"
    max_concurrent_trades: int = 5
    enable_sentiment_analysis: bool = True
    
    # Risk Management
    max_position_size_pct: float = 5.0
    max_daily_drawdown_pct: float = 3.0
    max_total_drawdown_pct: float = 15.0
    default_stop_loss_pct: float = 2.0
    use_trailing_stop: bool = True
    
    # Monitoring
    sentry_dsn: Optional[str] = None
    enable_prometheus: bool = False
    log_level: str = "INFO"
    
    # Feature Flags
    enable_backtesting: bool = True
    enable_paper_trading: bool = True
    enable_live_trading: bool = False
    enable_arbitrage: bool = True
    enable_ai_predictions: bool = True
    
    # Rate Limiting
    api_rate_limit: str = "100/minute"
    exchange_rate_limit: str = "10/second"
    
    # Security
    encryption_key: str = "change-this-encryption-key"
    jwt_secret_key: str = "change-this-jwt-secret"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Backtesting
    backtest_start_date: str = "2023-01-01"
    backtest_end_date: str = "2024-01-01"
    backtest_initial_capital: float = 10000.0
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

