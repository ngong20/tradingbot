"""
Risk management system for the trading bot.
"""
from typing import Dict, Optional, Any, List
from datetime import datetime, timedelta
from loguru import logger
import math


class Position:
    """Represents an open position."""
    
    def __init__(
        self,
        symbol: str,
        side: str,
        entry_price: float,
        quantity: float,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None
    ):
        self.symbol = symbol
        self.side = side  # 'buy' or 'sell'
        self.entry_price = entry_price
        self.quantity = quantity
        self.stop_loss = stop_loss
        self.take_profit = take_profit
        self.entry_time = datetime.utcnow()
        self.trailing_stop_price = stop_loss
    
    def calculate_pnl(self, current_price: float) -> float:
        """Calculate current profit/loss."""
        if self.side == 'buy':
            return (current_price - self.entry_price) * self.quantity
        else:  # sell/short
            return (self.entry_price - current_price) * self.quantity
    
    def calculate_pnl_pct(self, current_price: float) -> float:
        """Calculate profit/loss percentage."""
        if self.side == 'buy':
            return ((current_price - self.entry_price) / self.entry_price) * 100
        else:
            return ((self.entry_price - current_price) / self.entry_price) * 100
    
    def update_trailing_stop(self, current_price: float, trailing_pct: float):
        """Update trailing stop loss."""
        if self.side == 'buy':
            new_stop = current_price * (1 - trailing_pct / 100)
            if self.trailing_stop_price is None or new_stop > self.trailing_stop_price:
                self.trailing_stop_price = new_stop
        else:  # sell/short
            new_stop = current_price * (1 + trailing_pct / 100)
            if self.trailing_stop_price is None or new_stop < self.trailing_stop_price:
                self.trailing_stop_price = new_stop
    
    def should_close(self, current_price: float) -> tuple[bool, str]:
        """Check if position should be closed."""
        # Check stop loss
        if self.trailing_stop_price is not None:
            if self.side == 'buy' and current_price <= self.trailing_stop_price:
                return True, f"Trailing stop hit at {self.trailing_stop_price:.2f}"
            elif self.side == 'sell' and current_price >= self.trailing_stop_price:
                return True, f"Trailing stop hit at {self.trailing_stop_price:.2f}"
        
        if self.stop_loss is not None:
            if self.side == 'buy' and current_price <= self.stop_loss:
                return True, f"Stop loss hit at {self.stop_loss:.2f}"
            elif self.side == 'sell' and current_price >= self.stop_loss:
                return True, f"Stop loss hit at {self.stop_loss:.2f}"
        
        # Check take profit
        if self.take_profit is not None:
            if self.side == 'buy' and current_price >= self.take_profit:
                return True, f"Take profit hit at {self.take_profit:.2f}"
            elif self.side == 'sell' and current_price <= self.take_profit:
                return True, f"Take profit hit at {self.take_profit:.2f}"
        
        return False, ""


class RiskManager:
    """Manages risk across all trading activities."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        
        # Risk parameters
        self.max_position_size_pct = self.config.get('max_position_size_pct', 5.0)
        self.max_daily_drawdown_pct = self.config.get('max_daily_drawdown_pct', 3.0)
        self.max_total_drawdown_pct = self.config.get('max_total_drawdown_pct', 15.0)
        self.default_stop_loss_pct = self.config.get('default_stop_loss_pct', 2.0)
        self.use_trailing_stop = self.config.get('use_trailing_stop', True)
        self.max_concurrent_trades = self.config.get('max_concurrent_trades', 5)
        self.max_correlation_exposure = self.config.get('max_correlation_exposure', 0.7)
        
        # State
        self.positions: Dict[str, Position] = {}
        self.daily_pnl = 0.0
        self.total_pnl = 0.0
        self.peak_portfolio_value = 0.0
        self.portfolio_value = 0.0
        self.last_reset_date = datetime.utcnow().date()
        self.trade_history = []
        self.is_trading_halted = False
        self.halt_reason = ""
    
    def calculate_position_size(
        self,
        signal_confidence: float,
        account_balance: float,
        price: float,
        volatility: Optional[float] = None
    ) -> float:
        """
        Calculate optimal position size based on risk parameters.
        
        Args:
            signal_confidence: Strategy confidence (0-1)
            account_balance: Available account balance
            price: Asset price
            volatility: Current market volatility (optional)
            
        Returns:
            Position size (quantity to trade)
        """
        # Base position size as % of account
        base_size_pct = self.max_position_size_pct * signal_confidence
        
        # Adjust for volatility if available
        if volatility is not None:
            # Reduce size in high volatility
            volatility_adjustment = max(0.5, 1 - (volatility / 100))
            base_size_pct *= volatility_adjustment
        
        # Calculate USD amount
        position_value = account_balance * (base_size_pct / 100)
        
        # Convert to quantity
        quantity = position_value / price
        
        return quantity
    
    def calculate_stop_loss(
        self,
        entry_price: float,
        side: str,
        atr: Optional[float] = None
    ) -> float:
        """
        Calculate stop loss price.
        
        Args:
            entry_price: Entry price
            side: 'buy' or 'sell'
            atr: Average True Range (for dynamic stops)
            
        Returns:
            Stop loss price
        """
        if atr is not None:
            # ATR-based stop (more dynamic)
            stop_distance = atr * 2  # 2x ATR
        else:
            # Percentage-based stop
            stop_distance = entry_price * (self.default_stop_loss_pct / 100)
        
        if side == 'buy':
            return entry_price - stop_distance
        else:  # sell/short
            return entry_price + stop_distance
    
    def calculate_take_profit(
        self,
        entry_price: float,
        side: str,
        risk_reward_ratio: float = 2.0
    ) -> float:
        """
        Calculate take profit price based on risk/reward ratio.
        
        Args:
            entry_price: Entry price
            side: 'buy' or 'sell'
            risk_reward_ratio: Risk/reward ratio (default 2:1)
            
        Returns:
            Take profit price
        """
        stop_distance = entry_price * (self.default_stop_loss_pct / 100)
        profit_distance = stop_distance * risk_reward_ratio
        
        if side == 'buy':
            return entry_price + profit_distance
        else:
            return entry_price - profit_distance
    
    def can_open_position(
        self,
        symbol: str,
        side: str,
        account_balance: float
    ) -> tuple[bool, str]:
        """
        Check if a new position can be opened.
        
        Returns:
            (allowed, reason)
        """
        # Check if trading is halted
        if self.is_trading_halted:
            return False, f"Trading halted: {self.halt_reason}"
        
        # Reset daily stats if new day
        self._check_daily_reset()
        
        # Check max concurrent positions
        if len(self.positions) >= self.max_concurrent_trades:
            return False, f"Max concurrent trades reached ({self.max_concurrent_trades})"
        
        # Check daily drawdown
        if account_balance > 0:
            daily_dd_pct = (self.daily_pnl / account_balance) * 100
            if daily_dd_pct < -self.max_daily_drawdown_pct:
                self.halt_trading(f"Daily drawdown limit reached ({daily_dd_pct:.2f}%)")
                return False, self.halt_reason
        
        # Check total drawdown
        if self.peak_portfolio_value > 0:
            total_dd_pct = ((self.portfolio_value - self.peak_portfolio_value) / self.peak_portfolio_value) * 100
            if total_dd_pct < -self.max_total_drawdown_pct:
                self.halt_trading(f"Total drawdown limit reached ({total_dd_pct:.2f}%)")
                return False, self.halt_reason
        
        # Check if already have position in this symbol
        if symbol in self.positions:
            return False, f"Already have open position in {symbol}"
        
        return True, "OK"
    
    def open_position(
        self,
        symbol: str,
        side: str,
        entry_price: float,
        quantity: float,
        stop_loss: Optional[float] = None,
        take_profit: Optional[float] = None
    ) -> Position:
        """Open a new position."""
        position = Position(
            symbol=symbol,
            side=side,
            entry_price=entry_price,
            quantity=quantity,
            stop_loss=stop_loss,
            take_profit=take_profit
        )
        
        self.positions[symbol] = position
        
        logger.info(
            f"📈 Opened {side.upper()} position: {quantity:.6f} {symbol} "
            f"@ {entry_price:.2f} (SL: {stop_loss:.2f}, TP: {take_profit:.2f})"
        )
        
        return position
    
    def close_position(
        self,
        symbol: str,
        exit_price: float,
        reason: str
    ) -> Dict[str, Any]:
        """Close a position."""
        if symbol not in self.positions:
            return {'success': False, 'reason': 'Position not found'}
        
        position = self.positions[symbol]
        pnl = position.calculate_pnl(exit_price)
        pnl_pct = position.calculate_pnl_pct(exit_price)
        
        # Update P&L tracking
        self.daily_pnl += pnl
        self.total_pnl += pnl
        self.portfolio_value += pnl
        
        # Update peak
        if self.portfolio_value > self.peak_portfolio_value:
            self.peak_portfolio_value = self.portfolio_value
        
        # Record trade
        trade_record = {
            'symbol': symbol,
            'side': position.side,
            'entry_price': position.entry_price,
            'exit_price': exit_price,
            'quantity': position.quantity,
            'pnl': pnl,
            'pnl_pct': pnl_pct,
            'entry_time': position.entry_time,
            'exit_time': datetime.utcnow(),
            'reason': reason
        }
        self.trade_history.append(trade_record)
        
        # Remove position
        del self.positions[symbol]
        
        logger.info(
            f"📊 Closed {position.side.upper()} position: {symbol} "
            f"@ {exit_price:.2f} | P&L: {pnl:.2f} ({pnl_pct:+.2f}%) | {reason}"
        )
        
        return {
            'success': True,
            'pnl': pnl,
            'pnl_pct': pnl_pct,
            'trade_record': trade_record
        }
    
    def update_positions(self, current_prices: Dict[str, float]):
        """Update all positions with current prices."""
        positions_to_close = []
        
        for symbol, position in self.positions.items():
            if symbol not in current_prices:
                continue
            
            current_price = current_prices[symbol]
            
            # Update trailing stop
            if self.use_trailing_stop:
                position.update_trailing_stop(current_price, self.default_stop_loss_pct)
            
            # Check if should close
            should_close, reason = position.should_close(current_price)
            if should_close:
                positions_to_close.append((symbol, current_price, reason))
        
        # Close positions
        results = []
        for symbol, price, reason in positions_to_close:
            result = self.close_position(symbol, price, reason)
            results.append(result)
        
        return results
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """Get performance metrics."""
        if not self.trade_history:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0.0,
                'total_pnl': 0.0,
                'avg_pnl': 0.0,
                'max_win': 0.0,
                'max_loss': 0.0,
                'profit_factor': 0.0,
            }
        
        winning_trades = [t for t in self.trade_history if t['pnl'] > 0]
        losing_trades = [t for t in self.trade_history if t['pnl'] < 0]
        
        total_wins = sum(t['pnl'] for t in winning_trades)
        total_losses = abs(sum(t['pnl'] for t in losing_trades))
        
        return {
            'total_trades': len(self.trade_history),
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': (len(winning_trades) / len(self.trade_history)) * 100,
            'total_pnl': self.total_pnl,
            'daily_pnl': self.daily_pnl,
            'avg_pnl': self.total_pnl / len(self.trade_history),
            'max_win': max([t['pnl'] for t in self.trade_history]) if self.trade_history else 0,
            'max_loss': min([t['pnl'] for t in self.trade_history]) if self.trade_history else 0,
            'profit_factor': total_wins / total_losses if total_losses > 0 else 0,
            'current_drawdown': self._calculate_current_drawdown(),
            'open_positions': len(self.positions),
        }
    
    def halt_trading(self, reason: str):
        """Halt all trading."""
        self.is_trading_halted = True
        self.halt_reason = reason
        logger.warning(f"⛔ Trading halted: {reason}")
    
    def resume_trading(self):
        """Resume trading."""
        self.is_trading_halted = False
        self.halt_reason = ""
        logger.info("✅ Trading resumed")
    
    def _check_daily_reset(self):
        """Reset daily stats if new day."""
        today = datetime.utcnow().date()
        if today > self.last_reset_date:
            self.daily_pnl = 0.0
            self.last_reset_date = today
            logger.info("📅 Daily stats reset")
    
    def _calculate_current_drawdown(self) -> float:
        """Calculate current drawdown percentage."""
        if self.peak_portfolio_value == 0:
            return 0.0
        
        return ((self.portfolio_value - self.peak_portfolio_value) / self.peak_portfolio_value) * 100

