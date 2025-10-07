"""
AI-Adaptive strategy - uses machine learning to adapt to market conditions.
"""
from typing import Dict, List, Optional, Any
import pandas as pd
import numpy as np
from strategies.base_strategy import BaseStrategy, Signal

try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False


class AIAdaptiveStrategy(BaseStrategy):
    """
    AI-powered strategy that learns from market patterns.
    Uses Random Forest to predict price movements.
    """
    
    def __init__(self, parameters: Dict[str, Any] = None):
        default_params = {
            'lookback_period': 50,
            'prediction_threshold': 0.6,  # Minimum probability to act
            'retrain_frequency': 100,  # Retrain every N candles
            'features': [
                'rsi', 'macd', 'macd_signal', 'bb_position',
                'volume_ratio', 'price_change', 'volatility'
            ]
        }
        params = {**default_params, **(parameters or {})}
        super().__init__('AIAdaptive', params)
        
        self.model = None
        self.scaler = None
        self.training_data = []
        self.candles_since_training = 0
        
        if SKLEARN_AVAILABLE:
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
            self.scaler = StandardScaler()
    
    async def analyze(
        self,
        market_data: pd.DataFrame,
        sentiment_score: Optional[float] = None,
        additional_data: Optional[Dict] = None
    ) -> Signal:
        """Analyze market using AI predictions."""
        
        if not SKLEARN_AVAILABLE:
            return Signal(
                'hold', 0.0,
                'Scikit-learn not available for AI strategy',
                market_data['close'].iloc[-1],
                {}
            )
        
        if len(market_data) < self.parameters['lookback_period']:
            return Signal(
                'hold', 0.0,
                'Insufficient data for AI analysis',
                market_data['close'].iloc[-1],
                {}
            )
        
        current = market_data.iloc[-1]
        close = current['close']
        
        # Extract features
        features = self._extract_features(market_data, sentiment_score)
        
        if features is None:
            return Signal('hold', 0.0, 'Could not extract features', close, {})
        
        # Train model if needed
        if self.model is None or self.candles_since_training >= self.parameters['retrain_frequency']:
            self._train_model(market_data)
            self.candles_since_training = 0
        
        self.candles_since_training += 1
        
        # Make prediction
        if self.model is not None and hasattr(self.model, 'classes_'):
            try:
                features_scaled = self.scaler.transform([features])
                prediction_proba = self.model.predict_proba(features_scaled)[0]
                
                # Classes: [0=down, 1=neutral, 2=up]
                prob_down = prediction_proba[0] if len(prediction_proba) > 0 else 0
                prob_neutral = prediction_proba[1] if len(prediction_proba) > 1 else 0
                prob_up = prediction_proba[2] if len(prediction_proba) > 2 else 0
                
                indicators = {
                    'prob_up': prob_up,
                    'prob_down': prob_down,
                    'prob_neutral': prob_neutral,
                    'features': dict(zip(self.parameters['features'], features)),
                    'price': close
                }
                
                # Strong buy signal
                if prob_up > self.parameters['prediction_threshold']:
                    confidence = prob_up
                    reason = f"AI predicts upward movement (probability: {prob_up:.2f})"
                    return Signal('buy', confidence, reason, close, indicators)
                
                # Strong sell signal
                if prob_down > self.parameters['prediction_threshold']:
                    confidence = prob_down
                    reason = f"AI predicts downward movement (probability: {prob_down:.2f})"
                    return Signal('sell', confidence, reason, close, indicators)
                
                # Weak signals
                if prob_up > 0.5:
                    return Signal(
                        'buy', prob_up * 0.7,
                        f"AI leans bullish but uncertain (probability: {prob_up:.2f})",
                        close, indicators
                    )
                
                if prob_down > 0.5:
                    return Signal(
                        'sell', prob_down * 0.7,
                        f"AI leans bearish but uncertain (probability: {prob_down:.2f})",
                        close, indicators
                    )
                
                return Signal(
                    'hold', 0.5,
                    f"AI uncertain (neutral probability: {prob_neutral:.2f})",
                    close, indicators
                )
                
            except Exception as e:
                return Signal('hold', 0.0, f'AI prediction error: {str(e)}', close, {})
        
        return Signal('hold', 0.0, 'AI model not trained', close, {})
    
    def _extract_features(
        self,
        market_data: pd.DataFrame,
        sentiment_score: Optional[float] = None
    ) -> Optional[List[float]]:
        """Extract features for AI model."""
        try:
            current = market_data.iloc[-1]
            
            # RSI
            rsi = current.get('rsi', 50)
            
            # MACD
            macd = current.get('macd', 0)
            macd_signal = current.get('macd_signal', 0)
            
            # Bollinger Bands position
            bb_upper = current.get('bb_upper', current['close'] * 1.02)
            bb_lower = current.get('bb_lower', current['close'] * 0.98)
            bb_position = (current['close'] - bb_lower) / (bb_upper - bb_lower) if bb_upper != bb_lower else 0.5
            
            # Volume ratio
            volume_sma = current.get('volume_sma', current['volume'])
            volume_ratio = current['volume'] / volume_sma if volume_sma > 0 else 1.0
            
            # Price change
            if len(market_data) >= 2:
                price_change = (current['close'] - market_data.iloc[-2]['close']) / market_data.iloc[-2]['close']
            else:
                price_change = 0
            
            # Volatility (ATR ratio)
            atr = current.get('atr', 0)
            volatility = atr / current['close'] if current['close'] > 0 else 0
            
            features = [
                rsi / 100,  # Normalize to 0-1
                macd,
                macd_signal,
                bb_position,
                volume_ratio,
                price_change,
                volatility
            ]
            
            # Add sentiment if available
            if sentiment_score is not None:
                features.append((sentiment_score + 1) / 2)  # Normalize -1,1 to 0,1
            
            return features
            
        except Exception as e:
            return None
    
    def _train_model(self, market_data: pd.DataFrame):
        """Train the AI model on historical data."""
        try:
            if len(market_data) < self.parameters['lookback_period']:
                return
            
            X = []
            y = []
            
            # Create training data
            for i in range(self.parameters['lookback_period'], len(market_data) - 1):
                historical_data = market_data.iloc[:i+1]
                features = self._extract_features(historical_data)
                
                if features is None:
                    continue
                
                # Label: price movement in next candle
                current_price = market_data.iloc[i]['close']
                next_price = market_data.iloc[i + 1]['close']
                price_change = (next_price - current_price) / current_price
                
                # Classify: 0=down, 1=neutral, 2=up
                if price_change > 0.002:  # > 0.2% up
                    label = 2
                elif price_change < -0.002:  # < -0.2% down
                    label = 0
                else:
                    label = 1
                
                X.append(features)
                y.append(label)
            
            if len(X) >= 30:  # Minimum training samples
                # Scale features
                X_scaled = self.scaler.fit_transform(X)
                
                # Train model
                self.model.fit(X_scaled, y)
                
        except Exception as e:
            pass  # Silent fail, will retry next time
    
    def get_entry_conditions(self) -> List[str]:
        return [
            f"AI prediction probability > {self.parameters['prediction_threshold']}",
            "Model trained on recent market data",
            "Combines technical indicators and sentiment"
        ]
    
    def get_exit_conditions(self) -> List[str]:
        return [
            "AI prediction reverses",
            "Standard risk management rules apply"
        ]

