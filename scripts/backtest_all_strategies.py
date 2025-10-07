"""
Script to backtest all strategies and compare results.
"""
import sys
from pathlib import Path
import asyncio
import pandas as pd
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from backtesting.backtest_engine import BacktestEngine
from strategies.scalping_strategy import ScalpingStrategy
from strategies.trend_following_strategy import TrendFollowingStrategy
from strategies.sentiment_strategy import SentimentStrategy
from strategies.ai_adaptive_strategy import AIAdaptiveStrategy
from core.exchange import exchange_manager, initialize_default_exchanges
from config.settings import settings
from loguru import logger


async def generate_sample_data(symbol: str, days: int = 90):
    """Generate sample historical data for backtesting."""
    try:
        # Try to fetch real data
        initialize_default_exchanges()
        data = await exchange_manager.fetch_ohlcv(
            settings.default_exchange,
            symbol,
            timeframe='1h',
            limit=days * 24
        )
        return data
    except Exception as e:
        logger.warning(f"Could not fetch real data: {e}. Using mock data.")
        
        # Generate mock data
        dates = pd.date_range(
            start=datetime.now() - timedelta(days=days),
            end=datetime.now(),
            freq='1H'
        )
        
        # Simulate price movement
        import numpy as np
        np.random.seed(42)
        
        base_price = 40000 if 'BTC' in symbol else 2500
        prices = [base_price]
        
        for _ in range(len(dates) - 1):
            change = np.random.normal(0, 0.02)  # 2% volatility
            new_price = prices[-1] * (1 + change)
            prices.append(new_price)
        
        data = pd.DataFrame({
            'timestamp': dates,
            'open': prices,
            'high': [p * 1.01 for p in prices],
            'low': [p * 0.99 for p in prices],
            'close': prices,
            'volume': np.random.uniform(1000, 10000, len(dates))
        })
        
        return data


async def main():
    """Run backtests on all strategies."""
    
    logger.info("=" * 80)
    logger.info("BACKTESTING ALL STRATEGIES")
    logger.info("=" * 80)
    
    # Configuration
    symbol = "BTC/USDT"
    initial_capital = 10000.0
    days = 90
    
    # Fetch historical data
    logger.info(f"Fetching {days} days of data for {symbol}...")
    historical_data = await generate_sample_data(symbol, days)
    logger.info(f"✅ Loaded {len(historical_data)} candles")
    
    # Initialize backtest engine
    backtest_engine = BacktestEngine(initial_capital)
    
    # Strategies to test
    strategies = [
        ('Scalping', ScalpingStrategy()),
        ('Trend Following', TrendFollowingStrategy()),
        ('Sentiment', SentimentStrategy()),
        ('AI Adaptive', AIAdaptiveStrategy()),
    ]
    
    results = []
    
    # Run backtests
    for strategy_name, strategy in strategies:
        logger.info(f"\n{'=' * 80}")
        logger.info(f"Testing: {strategy_name}")
        logger.info(f"{'=' * 80}")
        
        try:
            result = await backtest_engine.backtest_strategy(
                strategy=strategy,
                historical_data=historical_data,
                symbol=symbol,
                commission=0.001,  # 0.1%
                slippage=0.0005,   # 0.05%
            )
            
            metrics = result.calculate_metrics()
            results.append({
                'Strategy': strategy_name,
                **metrics
            })
            
            # Print results
            logger.info(f"\n📊 Results for {strategy_name}:")
            logger.info(f"  Total Return: {metrics['total_return_pct']:.2f}%")
            logger.info(f"  Total Trades: {metrics['total_trades']}")
            logger.info(f"  Win Rate: {metrics['win_rate']:.2f}%")
            logger.info(f"  Profit Factor: {metrics['profit_factor']:.2f}")
            logger.info(f"  Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
            logger.info(f"  Max Drawdown: {metrics['max_drawdown']:.2f}%")
            
        except Exception as e:
            logger.error(f"❌ Error backtesting {strategy_name}: {e}")
            results.append({
                'Strategy': strategy_name,
                'Error': str(e)
            })
    
    # Compare results
    logger.info(f"\n{'=' * 80}")
    logger.info("COMPARISON OF ALL STRATEGIES")
    logger.info(f"{'=' * 80}\n")
    
    # Create comparison table
    df = pd.DataFrame(results)
    
    # Sort by total return
    if 'total_return_pct' in df.columns:
        df = df.sort_values('total_return_pct', ascending=False)
    
    # Print table
    print(df.to_string(index=False))
    
    # Determine best strategy
    if 'total_return_pct' in df.columns:
        best_strategy = df.iloc[0]
        logger.info(f"\n🏆 BEST STRATEGY: {best_strategy['Strategy']}")
        logger.info(f"   Return: {best_strategy['total_return_pct']:.2f}%")
        logger.info(f"   Win Rate: {best_strategy['win_rate']:.2f}%")
        logger.info(f"   Sharpe: {best_strategy['sharpe_ratio']:.2f}")
    
    # Save results to CSV
    output_file = f"backtest_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(output_file, index=False)
    logger.info(f"\n💾 Results saved to: {output_file}")
    
    logger.info(f"\n{'=' * 80}")
    logger.info("BACKTEST COMPLETE")
    logger.info(f"{'=' * 80}")


if __name__ == "__main__":
    asyncio.run(main())

