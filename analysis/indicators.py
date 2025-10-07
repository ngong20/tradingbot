"""
Technical indicators for trading strategy analysis.
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
import pandas_ta as ta


class TechnicalIndicators:
    """Calculate technical indicators from price data."""
    
    @staticmethod
    def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """
        Add all common technical indicators to OHLCV dataframe.
        
        Args:
            df: DataFrame with columns: open, high, low, close, volume
            
        Returns:
            DataFrame with added indicator columns
        """
        df = df.copy()
        
        # Moving Averages
        df['sma_20'] = ta.sma(df['close'], length=20)
        df['sma_50'] = ta.sma(df['close'], length=50)
        df['sma_200'] = ta.sma(df['close'], length=200)
        df['ema_12'] = ta.ema(df['close'], length=12)
        df['ema_26'] = ta.ema(df['close'], length=26)
        
        # RSI
        df['rsi'] = ta.rsi(df['close'], length=14)
        
        # MACD
        macd = ta.macd(df['close'])
        if macd is not None:
            df['macd'] = macd['MACD_12_26_9']
            df['macd_signal'] = macd['MACDs_12_26_9']
            df['macd_histogram'] = macd['MACDh_12_26_9']
        
        # Bollinger Bands
        bbands = ta.bbands(df['close'], length=20, std=2)
        if bbands is not None:
            df['bb_upper'] = bbands['BBU_20_2.0']
            df['bb_middle'] = bbands['BBM_20_2.0']
            df['bb_lower'] = bbands['BBL_20_2.0']
        
        # Stochastic
        stoch = ta.stoch(df['high'], df['low'], df['close'])
        if stoch is not None:
            df['stoch_k'] = stoch['STOCHk_14_3_3']
            df['stoch_d'] = stoch['STOCHd_14_3_3']
        
        # ADX (Trend Strength)
        adx = ta.adx(df['high'], df['low'], df['close'])
        if adx is not None:
            df['adx'] = adx['ADX_14']
        
        # ATR (Volatility)
        df['atr'] = ta.atr(df['high'], df['low'], df['close'], length=14)
        
        # Volume indicators
        df['volume_sma'] = ta.sma(df['volume'], length=20)
        
        # OBV (On-Balance Volume)
        df['obv'] = ta.obv(df['close'], df['volume'])
        
        return df
    
    @staticmethod
    def calculate_support_resistance(
        df: pd.DataFrame,
        window: int = 20
    ) -> Dict[str, float]:
        """
        Calculate support and resistance levels.
        
        Args:
            df: DataFrame with OHLC data
            window: Lookback window
            
        Returns:
            Dictionary with support and resistance levels
        """
        recent_df = df.tail(window)
        
        return {
            'support_1': recent_df['low'].min(),
            'support_2': recent_df['low'].nsmallest(5).mean(),
            'resistance_1': recent_df['high'].max(),
            'resistance_2': recent_df['high'].nlargest(5).mean(),
            'current_price': df['close'].iloc[-1]
        }
    
    @staticmethod
    def detect_patterns(df: pd.DataFrame) -> Dict[str, bool]:
        """
        Detect common chart patterns.
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            Dictionary of detected patterns
        """
        patterns = {}
        
        # Need at least 5 candles
        if len(df) < 5:
            return patterns
        
        close = df['close'].values
        high = df['high'].values
        low = df['low'].values
        
        # Golden Cross (bullish)
        if 'sma_50' in df.columns and 'sma_200' in df.columns:
            sma_50 = df['sma_50'].values
            sma_200 = df['sma_200'].values
            
            if len(sma_50) > 1 and len(sma_200) > 1:
                patterns['golden_cross'] = (
                    sma_50[-2] <= sma_200[-2] and
                    sma_50[-1] > sma_200[-1]
                )
                
                # Death Cross (bearish)
                patterns['death_cross'] = (
                    sma_50[-2] >= sma_200[-2] and
                    sma_50[-1] < sma_200[-1]
                )
        
        # Bullish Engulfing
        if len(close) >= 2:
            patterns['bullish_engulfing'] = (
                close[-2] < close[-3] and  # Previous candle was bearish
                close[-1] > close[-2] and  # Current candle is bullish
                abs(close[-1] - close[-2]) > abs(close[-2] - close[-3])  # Current engulfs previous
            )
            
            # Bearish Engulfing
            patterns['bearish_engulfing'] = (
                close[-2] > close[-3] and  # Previous candle was bullish
                close[-1] < close[-2] and  # Current candle is bearish
                abs(close[-1] - close[-2]) > abs(close[-2] - close[-3])  # Current engulfs previous
            )
        
        # Hammer (bullish reversal)
        if len(close) >= 1:
            body = abs(close[-1] - df['open'].values[-1])
            lower_shadow = min(close[-1], df['open'].values[-1]) - low[-1]
            upper_shadow = high[-1] - max(close[-1], df['open'].values[-1])
            
            patterns['hammer'] = (
                lower_shadow > 2 * body and
                upper_shadow < body
            )
            
            # Shooting Star (bearish reversal)
            patterns['shooting_star'] = (
                upper_shadow > 2 * body and
                lower_shadow < body
            )
        
        return patterns
    
    @staticmethod
    def calculate_volatility(df: pd.DataFrame, window: int = 14) -> float:
        """
        Calculate volatility (standard deviation of returns).
        
        Args:
            df: DataFrame with close prices
            window: Lookback window
            
        Returns:
            Volatility as a percentage
        """
        returns = df['close'].pct_change()
        volatility = returns.tail(window).std() * np.sqrt(window) * 100
        return volatility
    
    @staticmethod
    def get_signal_strength(df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate overall signal strength from multiple indicators.
        
        Args:
            df: DataFrame with calculated indicators
            
        Returns:
            Dictionary with signal strength and details
        """
        if len(df) < 2:
            return {'strength': 0, 'direction': 'neutral', 'signals': {}}
        
        signals = {}
        bullish_signals = 0
        bearish_signals = 0
        
        # RSI
        if 'rsi' in df.columns:
            rsi = df['rsi'].iloc[-1]
            if pd.notna(rsi):
                if rsi < 30:
                    signals['rsi'] = 'oversold'
                    bullish_signals += 1
                elif rsi > 70:
                    signals['rsi'] = 'overbought'
                    bearish_signals += 1
                else:
                    signals['rsi'] = 'neutral'
        
        # MACD
        if 'macd' in df.columns and 'macd_signal' in df.columns:
            macd = df['macd'].iloc[-1]
            signal = df['macd_signal'].iloc[-1]
            
            if pd.notna(macd) and pd.notna(signal):
                if macd > signal:
                    signals['macd'] = 'bullish'
                    bullish_signals += 1
                else:
                    signals['macd'] = 'bearish'
                    bearish_signals += 1
        
        # Moving Average Cross
        if 'sma_20' in df.columns and 'sma_50' in df.columns:
            sma_20 = df['sma_20'].iloc[-1]
            sma_50 = df['sma_50'].iloc[-1]
            
            if pd.notna(sma_20) and pd.notna(sma_50):
                if sma_20 > sma_50:
                    signals['ma_cross'] = 'bullish'
                    bullish_signals += 1
                else:
                    signals['ma_cross'] = 'bearish'
                    bearish_signals += 1
        
        # Bollinger Bands
        if 'bb_lower' in df.columns and 'bb_upper' in df.columns:
            close = df['close'].iloc[-1]
            bb_lower = df['bb_lower'].iloc[-1]
            bb_upper = df['bb_upper'].iloc[-1]
            
            if pd.notna(bb_lower) and pd.notna(bb_upper):
                if close < bb_lower:
                    signals['bollinger'] = 'oversold'
                    bullish_signals += 1
                elif close > bb_upper:
                    signals['bollinger'] = 'overbought'
                    bearish_signals += 1
        
        # Calculate strength (-1 to 1)
        total_signals = bullish_signals + bearish_signals
        if total_signals > 0:
            strength = (bullish_signals - bearish_signals) / total_signals
        else:
            strength = 0
        
        # Determine direction
        if strength > 0.3:
            direction = 'bullish'
        elif strength < -0.3:
            direction = 'bearish'
        else:
            direction = 'neutral'
        
        return {
            'strength': strength,
            'direction': direction,
            'bullish_signals': bullish_signals,
            'bearish_signals': bearish_signals,
            'signals': signals
        }


# Convenience instance
technical_indicators = TechnicalIndicators()

