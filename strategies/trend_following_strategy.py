"""
Trend following strategy - ride the momentum with moving averages.
"""
from typing import Dict, List, Optional, Any
import pandas as pd
from strategies.base_strategy import BaseStrategy, Signal


class TrendFollowingStrategy(BaseStrategy):
    """
    Trend following using moving averages, MACD, and ADX.
    Enters when trend is confirmed and strong.
    """
    
    def __init__(self, parameters: Dict[str, Any] = None):
        default_params = {
            'fast_ma': 20,
            'slow_ma': 50,
            'adx_threshold': 25,  # Trend strength
            'macd_threshold': 0,
            'trailing_stop_pct': 2.0,
            'take_profit_pct': 5.0,
        }
        params = {**default_params, **(parameters or {})}
        super().__init__('TrendFollowing', params)
    
    async def analyze(
        self,
        market_data: pd.DataFrame,
        sentiment_score: Optional[float] = None,
        additional_data: Optional[Dict] = None
    ) -> Signal:
        """Analyze market for trend following opportunities."""
        
        if len(market_data) < 50:
            return Signal('hold', 0.0, 'Insufficient data', market_data['close'].iloc[-1], {})
        
        current = market_data.iloc[-1]
        previous = market_data.iloc[-2]
        close = current['close']
        
        # Extract indicators
        sma_20 = current.get('sma_20')
        sma_50 = current.get('sma_50')
        sma_200 = current.get('sma_200')
        macd = current.get('macd')
        macd_signal = current.get('macd_signal')
        adx = current.get('adx', 0)
        
        # Previous values for crossover detection
        prev_sma_20 = previous.get('sma_20')
        prev_sma_50 = previous.get('sma_50')
        
        indicators = {
            'sma_20': sma_20,
            'sma_50': sma_50,
            'sma_200': sma_200,
            'macd': macd,
            'macd_signal': macd_signal,
            'adx': adx,
            'price': close
        }
        
        # Check for None values
        if None in [sma_20, sma_50, macd, macd_signal]:
            return Signal('hold', 0.0, 'Indicators not calculated', close, indicators)
        
        # Check trend strength
        trend_is_strong = adx > self.parameters['adx_threshold']
        
        # Bullish trend conditions
        uptrend = sma_20 > sma_50
        if sma_200 is not None:
            strong_uptrend = uptrend and close > sma_200
        else:
            strong_uptrend = uptrend
        
        # Bearish trend conditions
        downtrend = sma_20 < sma_50
        if sma_200 is not None:
            strong_downtrend = downtrend and close < sma_200
        else:
            strong_downtrend = downtrend
        
        # Golden Cross (bullish)
        golden_cross = (prev_sma_20 is not None and
                       prev_sma_20 <= prev_sma_50 and
                       sma_20 > sma_50)
        
        # Death Cross (bearish)
        death_cross = (prev_sma_20 is not None and
                      prev_sma_20 >= prev_sma_50 and
                      sma_20 < sma_50)
        
        # MACD confirmation
        macd_bullish = macd > macd_signal and macd > self.parameters['macd_threshold']
        macd_bearish = macd < macd_signal and macd < self.parameters['macd_threshold']
        
        # Buy signal
        if golden_cross and trend_is_strong:
            confidence = 0.9
            reason = f"Golden Cross with strong trend (ADX: {adx:.1f})"
            return Signal('buy', confidence, reason, close, indicators)
        
        if strong_uptrend and macd_bullish and trend_is_strong:
            # Consider sentiment if available
            if sentiment_score is not None and sentiment_score > 0.3:
                confidence = 0.85
                reason = f"Strong uptrend + MACD bullish + positive sentiment ({sentiment_score:.2f})"
            else:
                confidence = 0.75
                reason = f"Strong uptrend + MACD bullish (ADX: {adx:.1f})"
            return Signal('buy', confidence, reason, close, indicators)
        
        # Sell signal
        if death_cross and trend_is_strong:
            confidence = 0.9
            reason = f"Death Cross with strong trend (ADX: {adx:.1f})"
            return Signal('sell', confidence, reason, close, indicators)
        
        if strong_downtrend and macd_bearish and trend_is_strong:
            # Consider sentiment if available
            if sentiment_score is not None and sentiment_score < -0.3:
                confidence = 0.85
                reason = f"Strong downtrend + MACD bearish + negative sentiment ({sentiment_score:.2f})"
            else:
                confidence = 0.75
                reason = f"Strong downtrend + MACD bearish (ADX: {adx:.1f})"
            return Signal('sell', confidence, reason, close, indicators)
        
        # Weak signals
        if uptrend and macd_bullish and not trend_is_strong:
            return Signal('buy', 0.5, f"Uptrend but weak (ADX: {adx:.1f})", close, indicators)
        
        if downtrend and macd_bearish and not trend_is_strong:
            return Signal('sell', 0.5, f"Downtrend but weak (ADX: {adx:.1f})", close, indicators)
        
        return Signal('hold', 0.4, 'No clear trend', close, indicators)
    
    def get_entry_conditions(self) -> List[str]:
        return [
            "Golden Cross (SMA 20 crosses above SMA 50)",
            f"ADX > {self.parameters['adx_threshold']} (strong trend)",
            "MACD > Signal line",
            "Price above SMA 200 (long-term uptrend)",
            "Positive sentiment (optional boost)"
        ]
    
    def get_exit_conditions(self) -> List[str]:
        return [
            f"Trailing stop at {self.parameters['trailing_stop_pct']}%",
            f"Take profit at +{self.parameters['take_profit_pct']}%",
            "Death Cross (SMA 20 crosses below SMA 50)",
            "MACD crosses below signal line"
        ]

