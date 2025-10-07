"""
Sentiment-based strategy - trade based on market sentiment from news and social media.
"""
from typing import Dict, List, Optional, Any
import pandas as pd
from strategies.base_strategy import BaseStrategy, Signal


class SentimentStrategy(BaseStrategy):
    """
    Trade based on sentiment analysis combined with technical confirmation.
    """
    
    def __init__(self, parameters: Dict[str, Any] = None):
        default_params = {
            'sentiment_threshold_bullish': 0.5,
            'sentiment_threshold_bearish': -0.5,
            'min_sentiment_sources': 2,
            'require_technical_confirmation': True,
            'rsi_oversold': 35,
            'rsi_overbought': 65,
        }
        params = {**default_params, **(parameters or {})}
        super().__init__('SentimentBased', params)
    
    async def analyze(
        self,
        market_data: pd.DataFrame,
        sentiment_score: Optional[float] = None,
        additional_data: Optional[Dict] = None
    ) -> Signal:
        """Analyze market using sentiment and technical indicators."""
        
        if sentiment_score is None:
            return Signal(
                'hold', 0.0,
                'Sentiment data not available',
                market_data['close'].iloc[-1],
                {}
            )
        
        current = market_data.iloc[-1]
        close = current['close']
        
        # Get sentiment breakdown if available
        sentiment_breakdown = additional_data.get('sentiment_breakdown', {}) if additional_data else {}
        source_count = sentiment_breakdown.get('total_sources', 0)
        
        # Technical indicators for confirmation
        rsi = current.get('rsi', 50)
        macd = current.get('macd', 0)
        macd_signal = current.get('macd_signal', 0)
        
        indicators = {
            'sentiment_score': sentiment_score,
            'sentiment_sources': source_count,
            'rsi': rsi,
            'macd': macd,
            'price': close
        }
        
        # Check minimum sources requirement
        if source_count < self.parameters['min_sentiment_sources']:
            return Signal(
                'hold', 0.3,
                f'Insufficient sentiment sources ({source_count})',
                close, indicators
            )
        
        # Bullish sentiment signal
        if sentiment_score >= self.parameters['sentiment_threshold_bullish']:
            confidence = min(1.0, sentiment_score + 0.3)
            
            # Technical confirmation
            if self.parameters['require_technical_confirmation']:
                if rsi < self.parameters['rsi_overbought'] and macd > macd_signal:
                    reason = (
                        f"Very bullish sentiment ({sentiment_score:.2f}) "
                        f"+ technical confirmation (RSI: {rsi:.1f}, MACD bullish)"
                    )
                    return Signal('buy', confidence, reason, close, indicators)
                else:
                    return Signal(
                        'buy', confidence * 0.7,
                        f"Bullish sentiment ({sentiment_score:.2f}) but weak technicals",
                        close, indicators
                    )
            else:
                reason = f"Very bullish sentiment ({sentiment_score:.2f}) from {source_count} sources"
                return Signal('buy', confidence, reason, close, indicators)
        
        # Bearish sentiment signal
        if sentiment_score <= self.parameters['sentiment_threshold_bearish']:
            confidence = min(1.0, abs(sentiment_score) + 0.3)
            
            # Technical confirmation
            if self.parameters['require_technical_confirmation']:
                if rsi > self.parameters['rsi_oversold'] and macd < macd_signal:
                    reason = (
                        f"Very bearish sentiment ({sentiment_score:.2f}) "
                        f"+ technical confirmation (RSI: {rsi:.1f}, MACD bearish)"
                    )
                    return Signal('sell', confidence, reason, close, indicators)
                else:
                    return Signal(
                        'sell', confidence * 0.7,
                        f"Bearish sentiment ({sentiment_score:.2f}) but weak technicals",
                        close, indicators
                    )
            else:
                reason = f"Very bearish sentiment ({sentiment_score:.2f}) from {source_count} sources"
                return Signal('sell', confidence, reason, close, indicators)
        
        # Moderate sentiment
        if 0.2 <= sentiment_score < self.parameters['sentiment_threshold_bullish']:
            # Moderately bullish
            if rsi < self.parameters['rsi_oversold']:
                return Signal(
                    'buy', 0.6,
                    f"Moderately bullish sentiment ({sentiment_score:.2f}) + oversold RSI",
                    close, indicators
                )
        
        if self.parameters['sentiment_threshold_bearish'] < sentiment_score <= -0.2:
            # Moderately bearish
            if rsi > self.parameters['rsi_overbought']:
                return Signal(
                    'sell', 0.6,
                    f"Moderately bearish sentiment ({sentiment_score:.2f}) + overbought RSI",
                    close, indicators
                )
        
        return Signal(
            'hold', 0.4,
            f'Neutral sentiment ({sentiment_score:.2f})',
            close, indicators
        )
    
    def get_entry_conditions(self) -> List[str]:
        return [
            f"Sentiment score > {self.parameters['sentiment_threshold_bullish']} (bullish)",
            f"OR Sentiment score < {self.parameters['sentiment_threshold_bearish']} (bearish)",
            f"Minimum {self.parameters['min_sentiment_sources']} sources",
            "Technical confirmation (RSI, MACD) if required"
        ]
    
    def get_exit_conditions(self) -> List[str]:
        return [
            "Sentiment reversal (crosses neutral threshold)",
            "Technical indicators turn against position",
            "Standard stop-loss and take-profit rules"
        ]

