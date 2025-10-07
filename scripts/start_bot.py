"""
Convenient script to start the trading bot.
"""
import sys
from pathlib import Path
import asyncio

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from core.database import init_db, get_db_context
from core.exchange import initialize_default_exchanges
from core.risk_manager import RiskManager
from core.trading_engine import TradingEngine
from core.exchange import exchange_manager
from config.settings import settings
from strategies.scalping_strategy import ScalpingStrategy
from strategies.trend_following_strategy import TrendFollowingStrategy
from strategies.sentiment_strategy import SentimentStrategy
from strategies.ai_adaptive_strategy import AIAdaptiveStrategy
from loguru import logger


async def main():
    """Main entry point."""
    
    logger.info("=" * 60)
    logger.info(f"Starting {settings.app_name} v{settings.app_version}")
    logger.info("=" * 60)
    
    # Initialize database
    init_db()
    
    # Initialize exchanges
    initialize_default_exchanges()
    
    # Initialize risk manager
    risk_config = {
        'max_position_size_pct': settings.max_position_size_pct,
        'max_daily_drawdown_pct': settings.max_daily_drawdown_pct,
        'max_total_drawdown_pct': settings.max_total_drawdown_pct,
        'default_stop_loss_pct': settings.default_stop_loss_pct,
        'use_trailing_stop': settings.use_trailing_stop,
        'max_concurrent_trades': settings.max_concurrent_trades,
    }
    risk_manager = RiskManager(risk_config)
    
    # Initialize trading engine
    with get_db_context() as db:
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
        
        # Add strategies
        logger.info("Adding trading strategies...")
        
        # Scalping
        trading_engine.add_strategy(
            ScalpingStrategy(),
            ['BTC/USDT', 'ETH/USDT']
        )
        
        # Trend Following
        trading_engine.add_strategy(
            TrendFollowingStrategy(),
            ['BTC/USDT', 'ETH/USDT', 'SOL/USDT']
        )
        
        # Sentiment-based (if enabled)
        if settings.enable_sentiment_analysis:
            trading_engine.add_strategy(
                SentimentStrategy(),
                ['BTC/USDT', 'ETH/USDT']
            )
        
        # AI Adaptive (if enabled)
        if settings.enable_ai_predictions:
            trading_engine.add_strategy(
                AIAdaptiveStrategy(),
                ['BTC/USDT']
            )
        
        logger.info(f"Loaded {len(trading_engine.strategies)} strategies")
        logger.info(f"Trading Mode: {'PAPER' if trading_config['paper_trading'] else 'LIVE'}")
        logger.info("=" * 60)
        
        # Start trading loop
        try:
            await trading_engine.run_trading_loop(interval_seconds=60)
        except KeyboardInterrupt:
            logger.info("\n⏹️  Shutdown requested by user")
            trading_engine.stop()
        except Exception as e:
            logger.error(f"❌ Error in trading loop: {e}")
            trading_engine.stop()
        
        # Print final summary
        logger.info("=" * 60)
        logger.info("Trading Session Summary:")
        metrics = risk_manager.get_performance_metrics()
        logger.info(f"Total Trades: {metrics['total_trades']}")
        logger.info(f"Win Rate: {metrics['win_rate']:.2f}%")
        logger.info(f"Total P&L: ${metrics['total_pnl']:.2f}")
        logger.info("=" * 60)
        logger.info("👋 Goodbye!")


if __name__ == "__main__":
    asyncio.run(main())

