"""
Main trading engine that coordinates all components.
"""
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime
from loguru import logger
import pandas as pd

from core.exchange import exchange_manager, ExchangeManager
from core.risk_manager import RiskManager
from analysis.sentiment import sentiment_analyzer
from analysis.indicators import technical_indicators
from strategies.base_strategy import BaseStrategy, Signal
from models.database import Trade, TradeStatus, OrderSide
from sqlalchemy.orm import Session


class TradingEngine:
    """Main trading engine coordinating all bot activities."""
    
    def __init__(
        self,
        exchange_manager: ExchangeManager,
        risk_manager: RiskManager,
        db_session: Session,
        config: Dict[str, Any] = None
    ):
        self.exchange_manager = exchange_manager
        self.risk_manager = risk_manager
        self.db = db_session
        self.config = config or {}
        
        # Active strategies
        self.strategies: Dict[str, BaseStrategy] = {}
        
        # Trading state
        self.is_running = False
        self.is_paper_trading = self.config.get('paper_trading', True)
        self.default_exchange = self.config.get('default_exchange', 'binance')
        
        # Performance tracking
        self.signals_generated = 0
        self.trades_executed = 0
        self.last_update = datetime.utcnow()
    
    def add_strategy(self, strategy: BaseStrategy, trading_pairs: List[str]):
        """Add a trading strategy."""
        self.strategies[strategy.name] = {
            'strategy': strategy,
            'pairs': trading_pairs,
            'enabled': True
        }
        logger.info(f"✅ Added strategy: {strategy.name} for {trading_pairs}")
    
    def remove_strategy(self, strategy_name: str):
        """Remove a trading strategy."""
        if strategy_name in self.strategies:
            del self.strategies[strategy_name]
            logger.info(f"❌ Removed strategy: {strategy_name}")
    
    async def analyze_symbol(
        self,
        symbol: str,
        strategy: BaseStrategy,
        timeframe: str = '1h'
    ) -> Optional[Signal]:
        """
        Analyze a symbol with a strategy.
        
        Args:
            symbol: Trading pair (e.g., 'BTC/USDT')
            strategy: Strategy to use
            timeframe: Candlestick timeframe
            
        Returns:
            Trading signal or None
        """
        try:
            # Fetch market data
            market_data = await self.exchange_manager.fetch_ohlcv(
                self.default_exchange,
                symbol,
                timeframe=timeframe,
                limit=200
            )
            
            # Add technical indicators
            market_data = technical_indicators.add_all_indicators(market_data)
            
            # Get sentiment if enabled
            sentiment_score = None
            sentiment_breakdown = None
            
            if self.config.get('enable_sentiment_analysis', True):
                base_symbol = symbol.split('/')[0]  # Get BTC from BTC/USDT
                sentiment_data = await sentiment_analyzer.get_combined_sentiment(
                    base_symbol,
                    hours_back=24
                )
                sentiment_score = sentiment_data.get('combined_score', 0.0)
                sentiment_breakdown = sentiment_data.get('breakdown', {})
            
            # Analyze with strategy
            signal = await strategy.analyze(
                market_data,
                sentiment_score=sentiment_score,
                additional_data={'sentiment_breakdown': sentiment_breakdown}
            )
            
            self.signals_generated += 1
            strategy.log_signal(signal)
            
            return signal
            
        except Exception as e:
            logger.error(f"Error analyzing {symbol}: {e}")
            return None
    
    async def execute_signal(
        self,
        signal: Signal,
        symbol: str,
        strategy_name: str,
        account_balance: float
    ) -> Optional[Dict[str, Any]]:
        """
        Execute a trading signal.
        
        Args:
            signal: Trading signal
            symbol: Trading pair
            strategy_name: Name of strategy generating signal
            account_balance: Current account balance
            
        Returns:
            Trade result or None
        """
        if signal.action == 'hold':
            return None
        
        # Check if can open position
        can_trade, reason = self.risk_manager.can_open_position(
            symbol,
            signal.action,
            account_balance
        )
        
        if not can_trade:
            logger.warning(f"⚠️ Cannot open position: {reason}")
            return None
        
        # Calculate position size
        volatility = signal.indicators.get('atr', 0) / signal.price * 100 if signal.price > 0 else None
        quantity = self.risk_manager.calculate_position_size(
            signal.confidence,
            account_balance,
            signal.price,
            volatility
        )
        
        # Calculate stop loss and take profit
        atr = signal.indicators.get('atr')
        stop_loss = self.risk_manager.calculate_stop_loss(
            signal.price,
            signal.action,
            atr
        )
        take_profit = self.risk_manager.calculate_take_profit(
            signal.price,
            signal.action
        )
        
        # Execute trade (paper or live)
        if self.is_paper_trading:
            trade_result = self._execute_paper_trade(
                symbol=symbol,
                side=signal.action,
                price=signal.price,
                quantity=quantity,
                stop_loss=stop_loss,
                take_profit=take_profit,
                signal=signal,
                strategy_name=strategy_name
            )
        else:
            trade_result = await self._execute_live_trade(
                symbol=symbol,
                side=signal.action,
                price=signal.price,
                quantity=quantity,
                stop_loss=stop_loss,
                take_profit=take_profit,
                signal=signal,
                strategy_name=strategy_name
            )
        
        if trade_result:
            self.trades_executed += 1
            
            # Open position in risk manager
            self.risk_manager.open_position(
                symbol=symbol,
                side=signal.action,
                entry_price=signal.price,
                quantity=quantity,
                stop_loss=stop_loss,
                take_profit=take_profit
            )
        
        return trade_result
    
    def _execute_paper_trade(
        self,
        symbol: str,
        side: str,
        price: float,
        quantity: float,
        stop_loss: float,
        take_profit: float,
        signal: Signal,
        strategy_name: str
    ) -> Dict[str, Any]:
        """Execute a paper trade (simulation)."""
        
        # Create trade record in database
        trade = Trade(
            user_id=1,  # Default user for now
            strategy_id=1,  # Will be properly linked later
            exchange=self.default_exchange,
            symbol=symbol,
            side=OrderSide.BUY if side == 'buy' else OrderSide.SELL,
            status=TradeStatus.OPEN,
            entry_price=price,
            quantity=quantity,
            stop_loss_price=stop_loss,
            take_profit_price=take_profit,
            entry_reason=signal.reason,
            sentiment_score=signal.indicators.get('sentiment_score'),
            indicators=signal.indicators,
            is_paper_trade=True,
            entry_time=datetime.utcnow()
        )
        
        self.db.add(trade)
        self.db.commit()
        
        logger.info(
            f"📝 PAPER TRADE: {side.upper()} {quantity:.6f} {symbol} @ {price:.2f} "
            f"(SL: {stop_loss:.2f}, TP: {take_profit:.2f})"
        )
        
        return {
            'trade_id': trade.id,
            'symbol': symbol,
            'side': side,
            'price': price,
            'quantity': quantity,
            'stop_loss': stop_loss,
            'take_profit': take_profit,
            'is_paper_trade': True
        }
    
    async def _execute_live_trade(
        self,
        symbol: str,
        side: str,
        price: float,
        quantity: float,
        stop_loss: float,
        take_profit: float,
        signal: Signal,
        strategy_name: str
    ) -> Optional[Dict[str, Any]]:
        """Execute a live trade on the exchange."""
        
        try:
            # Create market order
            order = await self.exchange_manager.create_order(
                exchange_name=self.default_exchange,
                symbol=symbol,
                order_type='market',
                side=side,
                amount=quantity
            )
            
            # Create trade record
            trade = Trade(
                user_id=1,
                strategy_id=1,
                exchange=self.default_exchange,
                symbol=symbol,
                side=OrderSide.BUY if side == 'buy' else OrderSide.SELL,
                status=TradeStatus.OPEN,
                entry_price=order.get('price', price),
                quantity=quantity,
                stop_loss_price=stop_loss,
                take_profit_price=take_profit,
                entry_order_id=order['id'],
                entry_reason=signal.reason,
                sentiment_score=signal.indicators.get('sentiment_score'),
                indicators=signal.indicators,
                is_paper_trade=False,
                entry_time=datetime.utcnow()
            )
            
            self.db.add(trade)
            self.db.commit()
            
            logger.info(
                f"✅ LIVE TRADE: {side.upper()} {quantity:.6f} {symbol} @ {order.get('price', price):.2f}"
            )
            
            return {
                'trade_id': trade.id,
                'order_id': order['id'],
                'symbol': symbol,
                'side': side,
                'price': order.get('price', price),
                'quantity': quantity,
                'stop_loss': stop_loss,
                'take_profit': take_profit,
                'is_paper_trade': False
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to execute live trade: {e}")
            return None
    
    async def update_positions(self):
        """Update all open positions and check for exits."""
        
        # Get current prices for all symbols with open positions
        current_prices = {}
        
        for symbol in self.risk_manager.positions.keys():
            try:
                ticker = await self.exchange_manager.fetch_ticker(
                    self.default_exchange,
                    symbol
                )
                current_prices[symbol] = ticker['last']
            except Exception as e:
                logger.error(f"Error fetching price for {symbol}: {e}")
        
        # Update positions in risk manager
        closed_positions = self.risk_manager.update_positions(current_prices)
        
        # Update database records
        for result in closed_positions:
            if result['success']:
                self._update_closed_trade(result['trade_record'])
    
    def _update_closed_trade(self, trade_record: Dict[str, Any]):
        """Update database record for closed trade."""
        
        # Find trade in database by symbol
        trade = self.db.query(Trade).filter(
            Trade.symbol == trade_record['symbol'],
            Trade.status == TradeStatus.OPEN
        ).first()
        
        if trade:
            trade.status = TradeStatus.CLOSED
            trade.exit_price = trade_record['exit_price']
            trade.exit_time = trade_record['exit_time']
            trade.profit_loss = trade_record['pnl']
            trade.profit_loss_pct = trade_record['pnl_pct']
            trade.exit_reason = trade_record['reason']
            
            self.db.commit()
    
    async def run_trading_loop(self, interval_seconds: int = 60):
        """
        Main trading loop.
        
        Args:
            interval_seconds: How often to check for signals
        """
        self.is_running = True
        logger.info("🚀 Trading engine started")
        
        while self.is_running:
            try:
                # Get account balance
                balance_data = await self.exchange_manager.fetch_balance(self.default_exchange)
                account_balance = balance_data.get('total', {}).get('USDT', 10000)  # Default for paper trading
                
                # Update risk manager portfolio value
                self.risk_manager.portfolio_value = account_balance
                if self.risk_manager.peak_portfolio_value == 0:
                    self.risk_manager.peak_portfolio_value = account_balance
                
                # Check each strategy
                for strategy_name, strategy_info in self.strategies.items():
                    if not strategy_info['enabled']:
                        continue
                    
                    strategy = strategy_info['strategy']
                    
                    # Analyze each trading pair
                    for symbol in strategy_info['pairs']:
                        signal = await self.analyze_symbol(symbol, strategy)
                        
                        if signal and signal.action in ['buy', 'sell']:
                            # Execute if signal is strong enough
                            if signal.confidence >= 0.6:
                                await self.execute_signal(
                                    signal,
                                    symbol,
                                    strategy_name,
                                    account_balance
                                )
                
                # Update open positions
                await self.update_positions()
                
                # Log status
                self.last_update = datetime.utcnow()
                logger.info(
                    f"💹 Status: {len(self.risk_manager.positions)} open positions, "
                    f"P&L: ${self.risk_manager.total_pnl:.2f}"
                )
                
                # Wait before next iteration
                await asyncio.sleep(interval_seconds)
                
            except Exception as e:
                logger.error(f"Error in trading loop: {e}")
                await asyncio.sleep(interval_seconds)
        
        logger.info("⏹️ Trading engine stopped")
    
    def stop(self):
        """Stop the trading engine."""
        self.is_running = False
    
    def get_status(self) -> Dict[str, Any]:
        """Get current engine status."""
        return {
            'is_running': self.is_running,
            'is_paper_trading': self.is_paper_trading,
            'active_strategies': len([s for s in self.strategies.values() if s['enabled']]),
            'open_positions': len(self.risk_manager.positions),
            'signals_generated': self.signals_generated,
            'trades_executed': self.trades_executed,
            'performance': self.risk_manager.get_performance_metrics(),
            'last_update': self.last_update.isoformat()
        }

