"""
Exchange integration using CCXT for multi-exchange support.
"""
import ccxt
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import pandas as pd
from loguru import logger

from config.settings import settings
from core.security import decrypt_api_key


class ExchangeManager:
    """Manages connections to multiple cryptocurrency exchanges."""
    
    def __init__(self):
        self.exchanges: Dict[str, ccxt.Exchange] = {}
        
    def add_exchange(
        self,
        exchange_name: str,
        api_key: str,
        api_secret: str,
        passphrase: Optional[str] = None,
        testnet: bool = True
    ) -> ccxt.Exchange:
        """
        Add and configure an exchange connection.
        
        Args:
            exchange_name: Name of exchange (binance, coinbase, kraken, etc.)
            api_key: API key (encrypted in storage, decrypted here)
            api_secret: API secret (encrypted in storage, decrypted here)
            passphrase: Passphrase for exchanges that require it (e.g., Coinbase)
            testnet: Use testnet/sandbox mode
            
        Returns:
            Configured exchange instance
        """
        try:
            # Get exchange class
            exchange_class = getattr(ccxt, exchange_name.lower())
            
            # Configure exchange
            config = {
                'apiKey': api_key,
                'secret': api_secret,
                'enableRateLimit': True,
                'options': {
                    'defaultType': 'spot',  # spot, future, swap
                }
            }
            
            # Add passphrase if needed (Coinbase, etc.)
            if passphrase:
                config['password'] = passphrase
            
            # Enable testnet if supported
            if testnet:
                if exchange_name.lower() == 'binance':
                    config['options']['defaultType'] = 'future'
                    exchange = exchange_class(config)
                    exchange.set_sandbox_mode(True)
                elif hasattr(exchange_class, 'set_sandbox_mode'):
                    exchange = exchange_class(config)
                    exchange.set_sandbox_mode(True)
                else:
                    exchange = exchange_class(config)
            else:
                exchange = exchange_class(config)
            
            # Load markets
            exchange.load_markets()
            
            self.exchanges[exchange_name] = exchange
            logger.info(f"✅ Connected to {exchange_name} ({'testnet' if testnet else 'live'})")
            
            return exchange
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to {exchange_name}: {e}")
            raise
    
    def get_exchange(self, exchange_name: str) -> ccxt.Exchange:
        """Get configured exchange instance."""
        if exchange_name not in self.exchanges:
            raise ValueError(f"Exchange {exchange_name} not configured")
        return self.exchanges[exchange_name]
    
    async def fetch_ticker(self, exchange_name: str, symbol: str) -> Dict[str, Any]:
        """Fetch current ticker data for a symbol."""
        exchange = self.get_exchange(exchange_name)
        return exchange.fetch_ticker(symbol)
    
    async def fetch_ohlcv(
        self,
        exchange_name: str,
        symbol: str,
        timeframe: str = '1h',
        limit: int = 100
    ) -> pd.DataFrame:
        """
        Fetch OHLCV (candlestick) data.
        
        Args:
            exchange_name: Exchange to fetch from
            symbol: Trading pair (e.g., 'BTC/USDT')
            timeframe: Timeframe (1m, 5m, 15m, 1h, 4h, 1d, etc.)
            limit: Number of candles to fetch
            
        Returns:
            DataFrame with columns: timestamp, open, high, low, close, volume
        """
        exchange = self.get_exchange(exchange_name)
        
        try:
            ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            
            df = pd.DataFrame(
                ohlcv,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching OHLCV for {symbol} on {exchange_name}: {e}")
            raise
    
    async def fetch_order_book(
        self,
        exchange_name: str,
        symbol: str,
        limit: int = 20
    ) -> Dict[str, Any]:
        """Fetch order book data."""
        exchange = self.get_exchange(exchange_name)
        return exchange.fetch_order_book(symbol, limit=limit)
    
    async def create_order(
        self,
        exchange_name: str,
        symbol: str,
        order_type: str,
        side: str,
        amount: float,
        price: Optional[float] = None,
        params: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Create an order on the exchange.
        
        Args:
            exchange_name: Exchange to place order on
            symbol: Trading pair
            order_type: 'market' or 'limit'
            side: 'buy' or 'sell'
            amount: Amount to trade
            price: Price (required for limit orders)
            params: Additional parameters (stop loss, take profit, etc.)
            
        Returns:
            Order details
        """
        exchange = self.get_exchange(exchange_name)
        
        try:
            if order_type == 'market':
                order = exchange.create_market_order(symbol, side, amount, params or {})
            elif order_type == 'limit':
                if price is None:
                    raise ValueError("Price required for limit orders")
                order = exchange.create_limit_order(symbol, side, amount, price, params or {})
            else:
                raise ValueError(f"Unsupported order type: {order_type}")
            
            logger.info(f"✅ Order created: {order['id']} - {side} {amount} {symbol} @ {price or 'market'}")
            return order
            
        except Exception as e:
            logger.error(f"❌ Failed to create order: {e}")
            raise
    
    async def cancel_order(
        self,
        exchange_name: str,
        order_id: str,
        symbol: str
    ) -> Dict[str, Any]:
        """Cancel an order."""
        exchange = self.get_exchange(exchange_name)
        return exchange.cancel_order(order_id, symbol)
    
    async def fetch_balance(self, exchange_name: str) -> Dict[str, Any]:
        """Fetch account balance."""
        exchange = self.get_exchange(exchange_name)
        return exchange.fetch_balance()
    
    async def fetch_open_orders(
        self,
        exchange_name: str,
        symbol: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Fetch open orders."""
        exchange = self.get_exchange(exchange_name)
        return exchange.fetch_open_orders(symbol)
    
    async def fetch_order(
        self,
        exchange_name: str,
        order_id: str,
        symbol: str
    ) -> Dict[str, Any]:
        """Fetch order details."""
        exchange = self.get_exchange(exchange_name)
        return exchange.fetch_order(order_id, symbol)
    
    async def detect_arbitrage_opportunities(
        self,
        symbol: str,
        min_profit_pct: float = 0.5
    ) -> List[Dict[str, Any]]:
        """
        Detect arbitrage opportunities across exchanges.
        
        Args:
            symbol: Trading pair to check
            min_profit_pct: Minimum profit percentage to report
            
        Returns:
            List of arbitrage opportunities
        """
        opportunities = []
        
        try:
            # Fetch prices from all exchanges
            prices = {}
            for exchange_name in self.exchanges.keys():
                try:
                    ticker = await self.fetch_ticker(exchange_name, symbol)
                    prices[exchange_name] = {
                        'bid': ticker['bid'],
                        'ask': ticker['ask'],
                        'last': ticker['last']
                    }
                except Exception as e:
                    logger.warning(f"Could not fetch {symbol} from {exchange_name}: {e}")
                    continue
            
            # Find opportunities
            for buy_exchange in prices:
                for sell_exchange in prices:
                    if buy_exchange == sell_exchange:
                        continue
                    
                    buy_price = prices[buy_exchange]['ask']
                    sell_price = prices[sell_exchange]['bid']
                    
                    if sell_price > buy_price:
                        profit_pct = ((sell_price - buy_price) / buy_price) * 100
                        
                        if profit_pct >= min_profit_pct:
                            opportunities.append({
                                'symbol': symbol,
                                'buy_exchange': buy_exchange,
                                'sell_exchange': sell_exchange,
                                'buy_price': buy_price,
                                'sell_price': sell_price,
                                'profit_pct': profit_pct,
                                'timestamp': datetime.utcnow()
                            })
            
            return sorted(opportunities, key=lambda x: x['profit_pct'], reverse=True)
            
        except Exception as e:
            logger.error(f"Error detecting arbitrage: {e}")
            return []


# Global exchange manager instance
exchange_manager = ExchangeManager()


def initialize_default_exchanges():
    """Initialize exchanges from settings."""
    
    # Binance
    if settings.binance_api_key and settings.binance_api_secret:
        exchange_manager.add_exchange(
            'binance',
            settings.binance_api_key,
            settings.binance_api_secret,
            testnet=settings.binance_testnet
        )
    
    # Coinbase Pro
    if settings.coinbase_api_key and settings.coinbase_api_secret:
        exchange_manager.add_exchange(
            'coinbasepro',
            settings.coinbase_api_key,
            settings.coinbase_api_secret,
            passphrase=settings.coinbase_passphrase,
            testnet=False  # Coinbase doesn't have testnet
        )
    
    # Kraken
    if settings.kraken_api_key and settings.kraken_api_secret:
        exchange_manager.add_exchange(
            'kraken',
            settings.kraken_api_key,
            settings.kraken_api_secret,
            testnet=False
        )
    
    # Bybit
    if settings.bybit_api_key and settings.bybit_api_secret:
        exchange_manager.add_exchange(
            'bybit',
            settings.bybit_api_key,
            settings.bybit_api_secret,
            testnet=True
        )
    
    logger.info(f"✅ Initialized {len(exchange_manager.exchanges)} exchange(s)")

