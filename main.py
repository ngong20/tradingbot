"""
Main FastAPI application for the CryptoAI Trading Bot.
"""
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime
import asyncio

from config.settings import settings
from core.database import init_db, get_db
from core.exchange import exchange_manager, initialize_default_exchanges
from core.risk_manager import RiskManager
from core.trading_engine import TradingEngine
from backtesting.backtest_engine import BacktestEngine
from notifications.notifier import notification_manager
from models.database import User, Strategy, Trade, PerformanceMetrics

# Import strategies
from strategies.scalping_strategy import ScalpingStrategy
from strategies.trend_following_strategy import TrendFollowingStrategy
from strategies.sentiment_strategy import SentimentStrategy
from strategies.ai_adaptive_strategy import AIAdaptiveStrategy

from pydantic import BaseModel

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-Powered Cryptocurrency Trading Bot"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global trading engine
trading_engine: Optional[TradingEngine] = None
trading_task: Optional[asyncio.Task] = None


# Pydantic models for API
class StrategyCreate(BaseModel):
    name: str
    strategy_type: str
    parameters: Dict[str, Any]
    trading_pairs: List[str]
    is_paper_trading: bool = True


class BacktestRequest(BaseModel):
    strategy_type: str
    symbol: str
    start_date: str
    end_date: str
    initial_capital: float = 10000.0
    parameters: Optional[Dict[str, Any]] = None


class TradingStatus(BaseModel):
    is_running: bool
    mode: str
    active_strategies: int
    open_positions: int
    total_pnl: float


# Startup/Shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize bot on startup."""
    global trading_engine
    
    # Initialize database
    init_db()
    
    # Initialize exchanges
    initialize_default_exchanges()
    
    logger.info("🚀 CryptoAI Trading Bot API started")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    global trading_engine, trading_task
    
    if trading_engine:
        trading_engine.stop()
    
    if trading_task:
        trading_task.cancel()
    
    logger.info("👋 CryptoAI Trading Bot API stopped")


# API Routes
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }


@app.get("/api/v1/status")
async def get_status():
    """Get bot status."""
    if trading_engine:
        return trading_engine.get_status()
    
    return {
        "is_running": False,
        "message": "Trading engine not initialized"
    }


@app.post("/api/v1/trading/start")
async def start_trading(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Start the trading engine."""
    global trading_engine, trading_task
    
    if trading_engine and trading_engine.is_running:
        raise HTTPException(status_code=400, detail="Trading already running")
    
    # Initialize risk manager
    risk_config = {
        'max_position_size_pct': settings.max_position_size_pct,
        'max_daily_drawdown_pct': settings.max_daily_drawdown_pct,
        'max_total_drawdown_pct': settings.max_total_drawdown_pct,
        'default_stop_loss_pct': settings.default_stop_loss_pct,
        'use_trailing_stop': settings.use_trailing_stop,
    }
    risk_manager = RiskManager(risk_config)
    
    # Initialize trading engine
    trading_config = {
        'paper_trading': settings.default_trading_mode == 'paper',
        'default_exchange': settings.default_exchange,
        'enable_sentiment_analysis': settings.enable_sentiment_analysis,
    }
    trading_engine = TradingEngine(
        exchange_manager=exchange_manager,
        risk_manager=risk_manager,
        db_session=db,
        config=trading_config
    )
    
    # Add default strategies
    trading_engine.add_strategy(
        ScalpingStrategy(),
        ['BTC/USDT', 'ETH/USDT']
    )
    trading_engine.add_strategy(
        TrendFollowingStrategy(),
        ['BTC/USDT', 'ETH/USDT']
    )
    
    if settings.enable_sentiment_analysis:
        trading_engine.add_strategy(
            SentimentStrategy(),
            ['BTC/USDT', 'ETH/USDT']
        )
    
    if settings.enable_ai_predictions:
        trading_engine.add_strategy(
            AIAdaptiveStrategy(),
            ['BTC/USDT']
        )
    
    # Start trading loop in background
    trading_task = asyncio.create_task(trading_engine.run_trading_loop(interval_seconds=60))
    
    return {
        "message": "Trading started",
        "mode": "paper" if trading_config['paper_trading'] else "live",
        "strategies": len(trading_engine.strategies)
    }


@app.post("/api/v1/trading/stop")
async def stop_trading():
    """Stop the trading engine."""
    global trading_engine, trading_task
    
    if not trading_engine or not trading_engine.is_running:
        raise HTTPException(status_code=400, detail="Trading not running")
    
    trading_engine.stop()
    
    if trading_task:
        trading_task.cancel()
    
    return {"message": "Trading stopped"}


@app.get("/api/v1/strategies")
async def list_strategies(db: Session = Depends(get_db)):
    """List all strategies."""
    strategies = db.query(Strategy).all()
    return strategies


@app.post("/api/v1/strategies")
async def create_strategy(
    strategy_data: StrategyCreate,
    db: Session = Depends(get_db)
):
    """Create a new trading strategy."""
    
    # Create strategy in database
    strategy = Strategy(
        user_id=1,  # Default user
        name=strategy_data.name,
        strategy_type=strategy_data.strategy_type,
        parameters=strategy_data.parameters,
        trading_pairs=strategy_data.trading_pairs,
        is_paper_trading=strategy_data.is_paper_trading,
    )
    
    db.add(strategy)
    db.commit()
    db.refresh(strategy)
    
    return strategy


@app.get("/api/v1/trades")
async def list_trades(
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List recent trades."""
    trades = db.query(Trade).order_by(Trade.created_at.desc()).limit(limit).all()
    return trades


@app.get("/api/v1/performance")
async def get_performance(db: Session = Depends(get_db)):
    """Get performance metrics."""
    if trading_engine:
        return trading_engine.risk_manager.get_performance_metrics()
    
    # Return from database
    latest_metrics = db.query(PerformanceMetrics).order_by(
        PerformanceMetrics.date.desc()
    ).first()
    
    if latest_metrics:
        return {
            'total_trades': latest_metrics.total_trades,
            'win_rate': latest_metrics.win_rate,
            'total_pnl': latest_metrics.cumulative_profit_loss,
            'sharpe_ratio': latest_metrics.sharpe_ratio,
            'max_drawdown': latest_metrics.max_drawdown,
        }
    
    return {'message': 'No performance data available'}


@app.post("/api/v1/backtest")
async def run_backtest(
    request: BacktestRequest,
    db: Session = Depends(get_db)
):
    """Run strategy backtest."""
    
    # Create strategy instance
    strategy_map = {
        'scalping': ScalpingStrategy,
        'trend_following': TrendFollowingStrategy,
        'sentiment': SentimentStrategy,
        'ai_adaptive': AIAdaptiveStrategy,
    }
    
    if request.strategy_type not in strategy_map:
        raise HTTPException(status_code=400, detail="Invalid strategy type")
    
    strategy_class = strategy_map[request.strategy_type]
    strategy = strategy_class(request.parameters)
    
    # Fetch historical data
    from datetime import datetime
    # In production, fetch from exchange or database
    # For now, return mock result
    
    backtest_engine = BacktestEngine(request.initial_capital)
    
    return {
        "message": "Backtest would run here",
        "strategy": request.strategy_type,
        "symbol": request.symbol,
        "note": "Historical data fetching not implemented in this example"
    }


@app.get("/api/v1/market/{symbol}")
async def get_market_data(symbol: str):
    """Get current market data for a symbol."""
    try:
        ticker = await exchange_manager.fetch_ticker(
            settings.default_exchange,
            symbol
        )
        return ticker
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/v1/sentiment/{symbol}")
async def get_sentiment(symbol: str):
    """Get sentiment analysis for a symbol."""
    from analysis.sentiment import sentiment_analyzer
    
    try:
        sentiment_data = await sentiment_analyzer.get_combined_sentiment(
            symbol,
            hours_back=24
        )
        return sentiment_data
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/v1/notifications/test")
async def test_notification(channel: str = "telegram"):
    """Test notification system."""
    await notification_manager.send(
        "This is a test notification from CryptoAI Trading Bot",
        subject="Test Notification",
        channels=[channel]
    )
    
    return {"message": f"Test notification sent to {channel}"}


if __name__ == "__main__":
    import uvicorn
    from loguru import logger
    
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )

