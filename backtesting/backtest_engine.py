"""
Backtesting engine for testing strategies on historical data.
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from loguru import logger

from strategies.base_strategy import BaseStrategy, Signal
from analysis.indicators import technical_indicators


class BacktestResult:
    """Results from a backtest run."""
    
    def __init__(self):
        self.trades: List[Dict] = []
        self.equity_curve: List[float] = []
        self.timestamps: List[datetime] = []
        self.initial_capital = 0.0
        self.final_capital = 0.0
        
    def calculate_metrics(self) -> Dict[str, Any]:
        """Calculate performance metrics."""
        if not self.trades:
            return {
                'total_trades': 0,
                'total_return': 0.0,
                'total_return_pct': 0.0,
                'win_rate': 0.0,
                'profit_factor': 0.0,
                'max_drawdown': 0.0,
                'sharpe_ratio': 0.0,
                'avg_trade_pct': 0.0,
            }
        
        # Basic metrics
        winning_trades = [t for t in self.trades if t['pnl'] > 0]
        losing_trades = [t for t in self.trades if t['pnl'] < 0]
        
        total_wins = sum(t['pnl'] for t in winning_trades)
        total_losses = abs(sum(t['pnl'] for t in losing_trades))
        
        total_return = self.final_capital - self.initial_capital
        total_return_pct = (total_return / self.initial_capital) * 100
        
        # Drawdown
        max_drawdown = self._calculate_max_drawdown()
        
        # Sharpe ratio
        sharpe_ratio = self._calculate_sharpe_ratio()
        
        # Average trade
        avg_trade = total_return / len(self.trades)
        avg_trade_pct = sum(t['pnl_pct'] for t in self.trades) / len(self.trades)
        
        return {
            'total_trades': len(self.trades),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': (len(winning_trades) / len(self.trades)) * 100,
            'total_return': total_return,
            'total_return_pct': total_return_pct,
            'profit_factor': total_wins / total_losses if total_losses > 0 else float('inf'),
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'avg_trade': avg_trade,
            'avg_trade_pct': avg_trade_pct,
            'max_win': max(t['pnl'] for t in self.trades),
            'max_loss': min(t['pnl'] for t in self.trades),
            'avg_win': total_wins / len(winning_trades) if winning_trades else 0,
            'avg_loss': total_losses / len(losing_trades) if losing_trades else 0,
        }
    
    def _calculate_max_drawdown(self) -> float:
        """Calculate maximum drawdown percentage."""
        if not self.equity_curve:
            return 0.0
        
        peak = self.equity_curve[0]
        max_dd = 0.0
        
        for value in self.equity_curve:
            if value > peak:
                peak = value
            dd = ((peak - value) / peak) * 100
            if dd > max_dd:
                max_dd = dd
        
        return max_dd
    
    def _calculate_sharpe_ratio(self) -> float:
        """Calculate Sharpe ratio (assuming 0% risk-free rate)."""
        if len(self.equity_curve) < 2:
            return 0.0
        
        # Calculate returns
        returns = np.diff(self.equity_curve) / self.equity_curve[:-1]
        
        if len(returns) == 0 or np.std(returns) == 0:
            return 0.0
        
        # Sharpe ratio (annualized)
        sharpe = np.mean(returns) / np.std(returns) * np.sqrt(252)  # 252 trading days
        
        return sharpe


class BacktestEngine:
    """Engine for backtesting trading strategies."""
    
    def __init__(self, initial_capital: float = 10000.0):
        self.initial_capital = initial_capital
    
    async def backtest_strategy(
        self,
        strategy: BaseStrategy,
        historical_data: pd.DataFrame,
        symbol: str,
        commission: float = 0.001,  # 0.1% commission
        slippage: float = 0.0005,  # 0.05% slippage
    ) -> BacktestResult:
        """
        Backtest a strategy on historical data.
        
        Args:
            strategy: Strategy to test
            historical_data: OHLCV DataFrame
            symbol: Trading pair symbol
            commission: Trading commission as decimal
            slippage: Slippage as decimal
            
        Returns:
            BacktestResult with trades and metrics
        """
        logger.info(
            f"📊 Starting backtest: {strategy.name} on {symbol} "
            f"({len(historical_data)} candles)"
        )
        
        # Add technical indicators
        data = technical_indicators.add_all_indicators(historical_data.copy())
        
        result = BacktestResult()
        result.initial_capital = self.initial_capital
        
        capital = self.initial_capital
        position = None  # Current position
        
        # Track equity
        result.equity_curve.append(capital)
        result.timestamps.append(data.iloc[0]['timestamp'])
        
        # Simulate trading
        for i in range(50, len(data)):  # Start after enough data for indicators
            current_data = data.iloc[:i+1]
            current_candle = data.iloc[i]
            current_price = current_candle['close']
            
            # Get strategy signal
            signal = await strategy.analyze(current_data)
            
            # Execute trades
            if position is None:
                # No position - look for entry
                if signal.action == 'buy' and signal.confidence >= 0.6:
                    # Open long position
                    entry_price = current_price * (1 + slippage)  # Account for slippage
                    position_size = (capital * 0.95) / entry_price  # Use 95% of capital
                    cost = position_size * entry_price * (1 + commission)
                    
                    if cost <= capital:
                        position = {
                            'side': 'buy',
                            'entry_price': entry_price,
                            'size': position_size,
                            'entry_time': current_candle['timestamp'],
                            'entry_reason': signal.reason,
                            'stop_loss': entry_price * 0.98,  # 2% stop loss
                            'take_profit': entry_price * 1.05,  # 5% take profit
                        }
                        capital -= cost
                
                elif signal.action == 'sell' and signal.confidence >= 0.6:
                    # Open short position (if supported)
                    pass  # Skip short for simplicity
            
            else:
                # Have position - check for exit
                should_exit = False
                exit_reason = ""
                
                # Check stop loss
                if position['side'] == 'buy' and current_price <= position['stop_loss']:
                    should_exit = True
                    exit_reason = "Stop loss hit"
                
                # Check take profit
                elif position['side'] == 'buy' and current_price >= position['take_profit']:
                    should_exit = True
                    exit_reason = "Take profit hit"
                
                # Check strategy signal for exit
                elif signal.action == 'sell' or signal.action == 'hold' and signal.confidence < 0.4:
                    should_exit = True
                    exit_reason = f"Strategy exit: {signal.reason}"
                
                if should_exit:
                    # Close position
                    exit_price = current_price * (1 - slippage)
                    proceeds = position['size'] * exit_price * (1 - commission)
                    
                    pnl = proceeds - (position['size'] * position['entry_price'])
                    pnl_pct = ((exit_price - position['entry_price']) / position['entry_price']) * 100
                    
                    capital += proceeds
                    
                    # Record trade
                    result.trades.append({
                        'entry_time': position['entry_time'],
                        'exit_time': current_candle['timestamp'],
                        'entry_price': position['entry_price'],
                        'exit_price': exit_price,
                        'size': position['size'],
                        'pnl': pnl,
                        'pnl_pct': pnl_pct,
                        'entry_reason': position['entry_reason'],
                        'exit_reason': exit_reason,
                    })
                    
                    position = None
            
            # Update equity curve
            equity = capital
            if position:
                equity += position['size'] * current_price  # Mark-to-market
            
            result.equity_curve.append(equity)
            result.timestamps.append(current_candle['timestamp'])
        
        # Close any remaining position
        if position:
            final_price = data.iloc[-1]['close']
            proceeds = position['size'] * final_price * (1 - commission)
            pnl = proceeds - (position['size'] * position['entry_price'])
            pnl_pct = ((final_price - position['entry_price']) / position['entry_price']) * 100
            
            capital += proceeds
            
            result.trades.append({
                'entry_time': position['entry_time'],
                'exit_time': data.iloc[-1]['timestamp'],
                'entry_price': position['entry_price'],
                'exit_price': final_price,
                'size': position['size'],
                'pnl': pnl,
                'pnl_pct': pnl_pct,
                'entry_reason': position['entry_reason'],
                'exit_reason': 'Backtest end',
            })
        
        result.final_capital = capital
        
        metrics = result.calculate_metrics()
        logger.info(
            f"✅ Backtest complete: {metrics['total_trades']} trades, "
            f"{metrics['total_return_pct']:.2f}% return, "
            f"{metrics['win_rate']:.2f}% win rate"
        )
        
        return result
    
    async def monte_carlo_simulation(
        self,
        strategy: BaseStrategy,
        historical_data: pd.DataFrame,
        symbol: str,
        iterations: int = 1000
    ) -> Dict[str, Any]:
        """
        Run Monte Carlo simulation on backtest results.
        
        Args:
            strategy: Strategy to test
            historical_data: Historical price data
            symbol: Trading pair
            iterations: Number of simulations
            
        Returns:
            Dictionary with simulation results
        """
        logger.info(f"🎲 Running Monte Carlo simulation ({iterations} iterations)")
        
        # First run a backtest to get trade distribution
        base_result = await self.backtest_strategy(strategy, historical_data, symbol)
        
        if not base_result.trades:
            return {'error': 'No trades in base backtest'}
        
        # Extract trade returns
        trade_returns = [t['pnl_pct'] for t in base_result.trades]
        
        # Run simulations
        final_returns = []
        
        for i in range(iterations):
            capital = self.initial_capital
            
            # Randomly sample trades with replacement
            num_trades = len(trade_returns)
            sampled_returns = np.random.choice(trade_returns, size=num_trades, replace=True)
            
            for ret in sampled_returns:
                capital *= (1 + ret / 100)
            
            final_return = ((capital - self.initial_capital) / self.initial_capital) * 100
            final_returns.append(final_return)
        
        # Calculate statistics
        final_returns = np.array(final_returns)
        
        return {
            'iterations': iterations,
            'mean_return': np.mean(final_returns),
            'median_return': np.median(final_returns),
            'std_return': np.std(final_returns),
            'min_return': np.min(final_returns),
            'max_return': np.max(final_returns),
            'percentile_5': np.percentile(final_returns, 5),
            'percentile_25': np.percentile(final_returns, 25),
            'percentile_75': np.percentile(final_returns, 75),
            'percentile_95': np.percentile(final_returns, 95),
            'prob_profit': (final_returns > 0).sum() / iterations * 100,
            'prob_loss_10pct': (final_returns < -10).sum() / iterations * 100,
        }

