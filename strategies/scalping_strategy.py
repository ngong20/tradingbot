"""
Scalping strategy - high-frequency trading on small price movements.
"""
from typing import Dict, List, Optional, Any
import pandas as pd
from strategies.base_strategy import BaseStrategy, Signal


class ScalpingStrategy(BaseStrategy):
    """
    Scalping strategy using RSI, Bollinger Bands, and quick momentum.
    Targets small price movements with tight stop-losses.
    """
    
    def __init__(self, parameters: Dict[str, Any] = None):
        default_params = {
            'rsi_oversold': 30,
            'rsi_overbought': 70,
            'bb_std': 2.0,
            'min_volume_ratio': 1.2,  # Volume must be 20% above average
            'take_profit_pct': 0.5,  # 0.5% profit target
            'stop_loss_pct': 0.3,  # 0.3% stop loss
        }
        params = {**default_params, **(parameters or {})}
        super().__init__('Scalping', params)
    
    async def analyze(
        self,
        market_data: pd.DataFrame,
        sentiment_score: Optional[float] = None,
        additional_data: Optional[Dict] = None
    ) -> Signal:
        """Analyze market for scalping opportunities."""
        
        if len(market_data) < 20:
            return Signal('hold', 0.0, 'Insufficient data', market_data['close'].iloc[-1], {})
        
        # Get latest data
        current = market_data.iloc[-1]
        close = current['close']
        
        # Extract indicators
        rsi = current.get('rsi', 50)
        bb_upper = current.get('bb_upper', close * 1.02)
        bb_lower = current.get('bb_lower', close * 0.98)
        bb_middle = current.get('bb_middle', close)
        volume = current.get('volume', 0)
        volume_sma = current.get('volume_sma', volume)
        
        indicators = {
            'rsi': rsi,
            'bb_upper': bb_upper,
            'bb_lower': bb_lower,
            'bb_middle': bb_middle,
            'volume_ratio': volume / volume_sma if volume_sma > 0 else 1.0,
            'price': close
        }
        
        # Check volume requirement
        volume_ratio = volume / volume_sma if volume_sma > 0 else 0
        if volume_ratio < self.parameters['min_volume_ratio']:
            return Signal('hold', 0.2, 'Volume too low for scalping', close, indicators)
        
        # Buy conditions
        if rsi < self.parameters['rsi_oversold'] and close <= bb_lower:
            confidence = min(1.0, (self.parameters['rsi_oversold'] - rsi) / 20 + 0.5)
            reason = f"RSI oversold ({rsi:.1f}) + price at lower BB, high volume"
            return Signal('buy', confidence, reason, close, indicators)
        
        # Sell conditions
        if rsi > self.parameters['rsi_overbought'] and close >= bb_upper:
            confidence = min(1.0, (rsi - self.parameters['rsi_overbought']) / 20 + 0.5)
            reason = f"RSI overbought ({rsi:.1f}) + price at upper BB, high volume"
            return Signal('sell', confidence, reason, close, indicators)
        
        # Quick momentum plays
        if len(market_data) >= 3:
            recent_change = ((close - market_data.iloc[-3]['close']) / market_data.iloc[-3]['close']) * 100
            
            # Strong upward momentum with good volume
            if recent_change > 0.3 and volume_ratio > 1.5 and rsi < 60:
                return Signal(
                    'buy', 0.6,
                    f"Strong momentum ({recent_change:.2f}%) with volume",
                    close, indicators
                )
            
            # Strong downward momentum with good volume
            if recent_change < -0.3 and volume_ratio > 1.5 and rsi > 40:
                return Signal(
                    'sell', 0.6,
                    f"Negative momentum ({recent_change:.2f}%) with volume",
                    close, indicators
                )
        
        return Signal('hold', 0.3, 'No scalping opportunity', close, indicators)
    
    def get_entry_conditions(self) -> List[str]:
        return [
            f"RSI < {self.parameters['rsi_oversold']} AND price at lower Bollinger Band",
            f"Volume > {self.parameters['min_volume_ratio']}x average",
            "Strong momentum (>0.3%) with high volume"
        ]
    
    def get_exit_conditions(self) -> List[str]:
        return [
            f"Take profit at +{self.parameters['take_profit_pct']}%",
            f"Stop loss at -{self.parameters['stop_loss_pct']}%",
            f"RSI > {self.parameters['rsi_overbought']} OR price at upper Bollinger Band"
        ]

