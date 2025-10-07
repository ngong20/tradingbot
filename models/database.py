"""
Database models for the trading bot.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, JSON, ForeignKey, Enum, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import enum

Base = declarative_base()


class TradeStatus(str, enum.Enum):
    """Trade status enumeration."""
    PENDING = "pending"
    OPEN = "open"
    CLOSED = "closed"
    CANCELLED = "cancelled"
    FAILED = "failed"


class StrategyType(str, enum.Enum):
    """Strategy type enumeration."""
    SCALPING = "scalping"
    ARBITRAGE = "arbitrage"
    TREND_FOLLOWING = "trend_following"
    MEAN_REVERSION = "mean_reversion"
    SENTIMENT_BASED = "sentiment_based"
    AI_ADAPTIVE = "ai_adaptive"
    CUSTOM = "custom"


class OrderSide(str, enum.Enum):
    """Order side enumeration."""
    BUY = "buy"
    SELL = "sell"


class User(Base):
    """User model for authentication and preferences."""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    strategies = relationship("Strategy", back_populates="user")
    trades = relationship("Trade", back_populates="user")
    exchange_configs = relationship("ExchangeConfig", back_populates="user")


class ExchangeConfig(Base):
    """Exchange configuration and API credentials."""
    __tablename__ = "exchange_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    exchange_name = Column(String, nullable=False)  # binance, coinbase, etc.
    api_key_encrypted = Column(Text, nullable=False)
    api_secret_encrypted = Column(Text, nullable=False)
    passphrase_encrypted = Column(Text, nullable=True)  # For Coinbase
    is_testnet = Column(Boolean, default=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="exchange_configs")


class Strategy(Base):
    """Trading strategy configuration."""
    __tablename__ = "strategies"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    strategy_type = Column(Enum(StrategyType), nullable=False)
    description = Column(Text, nullable=True)
    
    # Strategy parameters (JSON)
    parameters = Column(JSON, nullable=False)
    
    # Risk settings
    max_position_size_pct = Column(Float, default=5.0)
    stop_loss_pct = Column(Float, default=2.0)
    take_profit_pct = Column(Float, nullable=True)
    use_trailing_stop = Column(Boolean, default=True)
    
    # Trading pairs
    trading_pairs = Column(JSON, nullable=False)  # ["BTC/USDT", "ETH/USDT"]
    
    # Status
    is_active = Column(Boolean, default=False)
    is_paper_trading = Column(Boolean, default=True)
    
    # Performance metrics
    total_trades = Column(Integer, default=0)
    winning_trades = Column(Integer, default=0)
    total_profit_loss = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="strategies")
    trades = relationship("Trade", back_populates="strategy")


class Trade(Base):
    """Individual trade record."""
    __tablename__ = "trades"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    strategy_id = Column(Integer, ForeignKey("strategies.id"), nullable=False)
    
    # Trade details
    exchange = Column(String, nullable=False)
    symbol = Column(String, nullable=False)  # BTC/USDT
    side = Column(Enum(OrderSide), nullable=False)
    status = Column(Enum(TradeStatus), default=TradeStatus.PENDING)
    
    # Order information
    entry_price = Column(Float, nullable=True)
    exit_price = Column(Float, nullable=True)
    quantity = Column(Float, nullable=False)
    
    # Risk management
    stop_loss_price = Column(Float, nullable=True)
    take_profit_price = Column(Float, nullable=True)
    
    # P&L
    profit_loss = Column(Float, default=0.0)
    profit_loss_pct = Column(Float, default=0.0)
    
    # Execution
    entry_order_id = Column(String, nullable=True)
    exit_order_id = Column(String, nullable=True)
    entry_time = Column(DateTime, nullable=True)
    exit_time = Column(DateTime, nullable=True)
    
    # AI Decision explanation
    entry_reason = Column(Text, nullable=True)
    exit_reason = Column(Text, nullable=True)
    
    # Sentiment & indicators at trade time
    sentiment_score = Column(Float, nullable=True)
    indicators = Column(JSON, nullable=True)
    
    # Paper trading flag
    is_paper_trade = Column(Boolean, default=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="trades")
    strategy = relationship("Strategy", back_populates="trades")


class MarketData(Base):
    """Historical market data for analysis and backtesting."""
    __tablename__ = "market_data"
    
    id = Column(Integer, primary_key=True, index=True)
    exchange = Column(String, nullable=False)
    symbol = Column(String, nullable=False, index=True)
    timeframe = Column(String, nullable=False)  # 1m, 5m, 1h, 1d, etc.
    
    timestamp = Column(DateTime, nullable=False, index=True)
    open = Column(Float, nullable=False)
    high = Column(Float, nullable=False)
    low = Column(Float, nullable=False)
    close = Column(Float, nullable=False)
    volume = Column(Float, nullable=False)
    
    # Additional data
    indicators = Column(JSON, nullable=True)  # RSI, MACD, etc.
    
    created_at = Column(DateTime, default=datetime.utcnow)


class SentimentData(Base):
    """Sentiment analysis data from various sources."""
    __tablename__ = "sentiment_data"
    
    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String, nullable=False, index=True)  # BTC, ETH, etc.
    source = Column(String, nullable=False)  # twitter, reddit, news
    
    timestamp = Column(DateTime, nullable=False, index=True)
    sentiment_score = Column(Float, nullable=False)  # -1.0 to 1.0
    
    # Raw data
    text = Column(Text, nullable=True)
    url = Column(String, nullable=True)
    
    # Metadata
    metadata = Column(JSON, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class PerformanceMetrics(Base):
    """Performance metrics for strategies."""
    __tablename__ = "performance_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    strategy_id = Column(Integer, ForeignKey("strategies.id"), nullable=False)
    
    date = Column(DateTime, nullable=False, index=True)
    
    # Daily metrics
    total_trades = Column(Integer, default=0)
    winning_trades = Column(Integer, default=0)
    losing_trades = Column(Integer, default=0)
    win_rate = Column(Float, default=0.0)
    
    # P&L
    daily_profit_loss = Column(Float, default=0.0)
    cumulative_profit_loss = Column(Float, default=0.0)
    
    # Risk metrics
    sharpe_ratio = Column(Float, nullable=True)
    max_drawdown = Column(Float, default=0.0)
    volatility = Column(Float, nullable=True)
    
    # Portfolio value
    portfolio_value = Column(Float, nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    """Audit log for all bot actions."""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    action = Column(String, nullable=False)
    entity_type = Column(String, nullable=True)  # trade, strategy, etc.
    entity_id = Column(Integer, nullable=True)
    
    details = Column(JSON, nullable=True)
    ip_address = Column(String, nullable=True)
    user_agent = Column(String, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class Notification(Base):
    """Notification queue."""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    type = Column(String, nullable=False)  # telegram, email, discord, sms
    subject = Column(String, nullable=True)
    message = Column(Text, nullable=False)
    
    status = Column(String, default="pending")  # pending, sent, failed
    sent_at = Column(DateTime, nullable=True)
    
    metadata = Column(JSON, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)

