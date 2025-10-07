"""
Base strategy class that all trading strategies inherit from.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from datetime import datetime
import pandas as pd
from loguru import logger


class Signal:
    """Trading signal."""
    
    def __init__(
        self,
        action: str,  # 'buy', 'sell', 'hold'
        confidence: float,  # 0.0 to 1.0
        reason: str,
        price: float,
        indicators: Dict[str, Any],
        timestamp: datetime = None
    ):
        self.action = action
        self.confidence = confidence
        self.reason = reason
        self.price = price
        self.indicators = indicators
        self.timestamp = timestamp or datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'action': self.action,
            'confidence': self.confidence,
            'reason': self.reason,
            'price': self.price,
            'indicators': self.indicators,
            'timestamp': self.timestamp.isoformat()
        }


class BaseStrategy(ABC):
    """Base class for all trading strategies."""
    
    def __init__(self, name: str, parameters: Dict[str, Any] = None):
        self.name = name
        self.parameters = parameters or {}
        self.performance_history = []
    
    @abstractmethod
    async def analyze(
        self,
        market_data: pd.DataFrame,
        sentiment_score: Optional[float] = None,
        additional_data: Optional[Dict] = None
    ) -> Signal:
        """
        Analyze market data and return a trading signal.
        
        Args:
            market_data: DataFrame with OHLCV data and indicators
            sentiment_score: Current sentiment score (-1 to 1)
            additional_data: Any additional data needed for analysis
            
        Returns:
            Signal object with trading decision
        """
        pass
    
    @abstractmethod
    def get_entry_conditions(self) -> List[str]:
        """Return list of entry conditions for this strategy."""
        pass
    
    @abstractmethod
    def get_exit_conditions(self) -> List[str]:
        """Return list of exit conditions for this strategy."""
        pass
    
    def validate_parameters(self) -> bool:
        """Validate strategy parameters."""
        return True
    
    def update_performance(self, trade_result: Dict[str, Any]):
        """Update strategy performance metrics."""
        self.performance_history.append({
            'timestamp': datetime.utcnow(),
            'profit_loss': trade_result.get('profit_loss', 0),
            'trade_id': trade_result.get('trade_id'),
        })
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        if not self.performance_history:
            return {
                'total_trades': 0,
                'total_profit_loss': 0.0,
                'win_rate': 0.0
            }
        
        total_pl = sum(t['profit_loss'] for t in self.performance_history)
        winning_trades = sum(1 for t in self.performance_history if t['profit_loss'] > 0)
        
        return {
            'total_trades': len(self.performance_history),
            'total_profit_loss': total_pl,
            'win_rate': (winning_trades / len(self.performance_history)) * 100,
            'avg_profit_loss': total_pl / len(self.performance_history)
        }
    
    def log_signal(self, signal: Signal):
        """Log trading signal."""
        logger.info(
            f"[{self.name}] Signal: {signal.action.upper()} "
            f"(confidence: {signal.confidence:.2f}) - {signal.reason}"
        )

