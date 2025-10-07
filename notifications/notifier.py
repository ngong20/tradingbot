"""
Multi-channel notification system (Telegram, Discord, Email, SMS).
"""
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod
from loguru import logger
import asyncio

# Telegram
try:
    from telegram import Bot
    from telegram.error import TelegramError
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False

# Discord
import aiohttp

# Email
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

# SMS (Twilio)
try:
    from twilio.rest import Client as TwilioClient
    TWILIO_AVAILABLE = True
except ImportError:
    TWILIO_AVAILABLE = False

from config.settings import settings


class NotificationChannel(ABC):
    """Base class for notification channels."""
    
    @abstractmethod
    async def send(self, message: str, subject: Optional[str] = None) -> bool:
        """Send a notification."""
        pass


class TelegramNotifier(NotificationChannel):
    """Telegram notification channel."""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot = None
        if TELEGRAM_AVAILABLE and bot_token and chat_id:
            self.bot = Bot(token=bot_token)
            self.chat_id = chat_id
    
    async def send(self, message: str, subject: Optional[str] = None) -> bool:
        """Send Telegram message."""
        if not self.bot:
            return False
        
        try:
            full_message = f"*{subject}*\n\n{message}" if subject else message
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=full_message,
                parse_mode='Markdown'
            )
            return True
        except Exception as e:
            logger.error(f"Telegram notification failed: {e}")
            return False


class DiscordNotifier(NotificationChannel):
    """Discord webhook notification channel."""
    
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
    
    async def send(self, message: str, subject: Optional[str] = None) -> bool:
        """Send Discord webhook message."""
        if not self.webhook_url:
            return False
        
        try:
            embed = {
                "title": subject or "Trading Bot Notification",
                "description": message,
                "color": 3447003,  # Blue
                "timestamp": asyncio.get_event_loop().time()
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.webhook_url,
                    json={"embeds": [embed]}
                ) as response:
                    return response.status == 204
        
        except Exception as e:
            logger.error(f"Discord notification failed: {e}")
            return False


class EmailNotifier(NotificationChannel):
    """Email notification channel via SendGrid."""
    
    def __init__(self, api_key: str, from_email: str):
        self.client = None
        if api_key and from_email:
            self.client = SendGridAPIClient(api_key)
            self.from_email = from_email
    
    async def send(
        self,
        message: str,
        subject: Optional[str] = None,
        to_email: Optional[str] = None
    ) -> bool:
        """Send email notification."""
        if not self.client or not to_email:
            return False
        
        try:
            mail = Mail(
                from_email=self.from_email,
                to_emails=to_email,
                subject=subject or "Trading Bot Alert",
                html_content=f"<pre>{message}</pre>"
            )
            
            response = self.client.send(mail)
            return response.status_code == 202
        
        except Exception as e:
            logger.error(f"Email notification failed: {e}")
            return False


class SMSNotifier(NotificationChannel):
    """SMS notification channel via Twilio."""
    
    def __init__(self, account_sid: str, auth_token: str, from_number: str):
        self.client = None
        if TWILIO_AVAILABLE and account_sid and auth_token and from_number:
            self.client = TwilioClient(account_sid, auth_token)
            self.from_number = from_number
    
    async def send(
        self,
        message: str,
        subject: Optional[str] = None,
        to_number: Optional[str] = None
    ) -> bool:
        """Send SMS notification."""
        if not self.client or not to_number:
            return False
        
        try:
            # SMS messages should be brief
            sms_message = f"{subject}: {message[:100]}" if subject else message[:160]
            
            self.client.messages.create(
                body=sms_message,
                from_=self.from_number,
                to=to_number
            )
            return True
        
        except Exception as e:
            logger.error(f"SMS notification failed: {e}")
            return False


class NotificationManager:
    """Manages multi-channel notifications."""
    
    def __init__(self):
        self.channels: Dict[str, NotificationChannel] = {}
        self._initialize_channels()
    
    def _initialize_channels(self):
        """Initialize available notification channels from settings."""
        
        # Telegram
        if settings.telegram_bot_token and settings.telegram_chat_id:
            self.channels['telegram'] = TelegramNotifier(
                settings.telegram_bot_token,
                settings.telegram_chat_id
            )
            logger.info("✅ Telegram notifications enabled")
        
        # Discord
        if settings.discord_webhook_url:
            self.channels['discord'] = DiscordNotifier(
                settings.discord_webhook_url
            )
            logger.info("✅ Discord notifications enabled")
        
        # Email
        if settings.sendgrid_api_key and settings.smtp_from_email:
            self.channels['email'] = EmailNotifier(
                settings.sendgrid_api_key,
                settings.smtp_from_email
            )
            logger.info("✅ Email notifications enabled")
        
        # SMS
        if settings.twilio_account_sid and settings.twilio_auth_token:
            self.channels['sms'] = SMSNotifier(
                settings.twilio_account_sid,
                settings.twilio_auth_token,
                settings.twilio_from_number
            )
            logger.info("✅ SMS notifications enabled")
    
    async def send(
        self,
        message: str,
        subject: Optional[str] = None,
        channels: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, bool]:
        """
        Send notification to specified channels.
        
        Args:
            message: Notification message
            subject: Notification subject/title
            channels: List of channels to use (default: all enabled)
            **kwargs: Channel-specific arguments (e.g., to_email, to_number)
            
        Returns:
            Dictionary of channel: success status
        """
        if channels is None:
            channels = list(self.channels.keys())
        
        results = {}
        
        for channel_name in channels:
            if channel_name not in self.channels:
                results[channel_name] = False
                continue
            
            channel = self.channels[channel_name]
            
            # Pass channel-specific kwargs
            channel_kwargs = {'subject': subject}
            if channel_name == 'email' and 'to_email' in kwargs:
                channel_kwargs['to_email'] = kwargs['to_email']
            elif channel_name == 'sms' and 'to_number' in kwargs:
                channel_kwargs['to_number'] = kwargs['to_number']
            
            success = await channel.send(message, **channel_kwargs)
            results[channel_name] = success
        
        return results
    
    async def notify_trade_opened(self, trade_info: Dict[str, Any]):
        """Notify about a new trade."""
        message = (
            f"🟢 **Trade Opened**\n"
            f"Symbol: {trade_info['symbol']}\n"
            f"Side: {trade_info['side'].upper()}\n"
            f"Price: ${trade_info['price']:.2f}\n"
            f"Quantity: {trade_info['quantity']:.6f}\n"
            f"Stop Loss: ${trade_info.get('stop_loss', 'N/A')}\n"
            f"Take Profit: ${trade_info.get('take_profit', 'N/A')}\n"
            f"Reason: {trade_info.get('reason', 'N/A')}"
        )
        
        await self.send(message, subject="Trade Opened")
    
    async def notify_trade_closed(self, trade_info: Dict[str, Any]):
        """Notify about a closed trade."""
        pnl = trade_info.get('pnl', 0)
        pnl_pct = trade_info.get('pnl_pct', 0)
        emoji = "🟢" if pnl > 0 else "🔴"
        
        message = (
            f"{emoji} **Trade Closed**\n"
            f"Symbol: {trade_info['symbol']}\n"
            f"Side: {trade_info['side'].upper()}\n"
            f"Entry: ${trade_info.get('entry_price', 0):.2f}\n"
            f"Exit: ${trade_info.get('exit_price', 0):.2f}\n"
            f"P&L: ${pnl:.2f} ({pnl_pct:+.2f}%)\n"
            f"Reason: {trade_info.get('exit_reason', 'N/A')}"
        )
        
        await self.send(message, subject="Trade Closed")
    
    async def notify_risk_alert(self, alert_type: str, details: str):
        """Notify about risk management alerts."""
        message = (
            f"⚠️ **Risk Alert**\n"
            f"Type: {alert_type}\n"
            f"Details: {details}"
        )
        
        await self.send(message, subject="Risk Alert", channels=['telegram', 'email'])
    
    async def notify_error(self, error_type: str, error_message: str):
        """Notify about system errors."""
        message = (
            f"❌ **System Error**\n"
            f"Type: {error_type}\n"
            f"Message: {error_message}"
        )
        
        await self.send(message, subject="System Error")
    
    async def notify_daily_summary(self, summary: Dict[str, Any]):
        """Send daily performance summary."""
        message = (
            f"📊 **Daily Summary**\n"
            f"Total Trades: {summary.get('total_trades', 0)}\n"
            f"Win Rate: {summary.get('win_rate', 0):.2f}%\n"
            f"Total P&L: ${summary.get('total_pnl', 0):.2f}\n"
            f"Best Trade: ${summary.get('max_win', 0):.2f}\n"
            f"Worst Trade: ${summary.get('max_loss', 0):.2f}"
        )
        
        await self.send(message, subject="Daily Performance Summary")


# Global notification manager instance
notification_manager = NotificationManager()

