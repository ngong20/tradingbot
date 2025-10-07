"""
Sentiment analysis from news, social media, and other sources.
"""
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
import asyncio
from loguru import logger
import re

# Sentiment analysis
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# News API
try:
    from newsapi import NewsApiClient
except ImportError:
    NewsApiClient = None

# Twitter/X API
try:
    import tweepy
except ImportError:
    tweepy = None

# Reddit API
try:
    import praw
except ImportError:
    praw = None

from config.settings import settings


class SentimentAnalyzer:
    """Analyzes sentiment from multiple sources."""
    
    def __init__(self):
        self.vader = SentimentIntensityAnalyzer()
        
        # Initialize APIs if credentials available
        self.news_client = None
        if settings.news_api_key and NewsApiClient:
            self.news_client = NewsApiClient(api_key=settings.news_api_key)
        
        self.twitter_client = None
        if settings.twitter_bearer_token and tweepy:
            self.twitter_client = tweepy.Client(
                bearer_token=settings.twitter_bearer_token
            )
        
        self.reddit_client = None
        if settings.reddit_client_id and praw:
            self.reddit_client = praw.Reddit(
                client_id=settings.reddit_client_id,
                client_secret=settings.reddit_client_secret,
                user_agent=settings.reddit_user_agent
            )
    
    def analyze_text(self, text: str) -> float:
        """
        Analyze sentiment of text using VADER.
        
        Args:
            text: Text to analyze
            
        Returns:
            Sentiment score from -1.0 (very negative) to 1.0 (very positive)
        """
        scores = self.vader.polarity_scores(text)
        return scores['compound']
    
    async def get_news_sentiment(
        self,
        symbol: str,
        hours_back: int = 24
    ) -> Dict[str, Any]:
        """
        Get sentiment from news articles.
        
        Args:
            symbol: Cryptocurrency symbol (BTC, ETH, etc.)
            hours_back: How many hours back to search
            
        Returns:
            Dictionary with sentiment score and articles
        """
        if not self.news_client:
            logger.warning("News API not configured")
            return {'score': 0.0, 'articles': [], 'count': 0}
        
        try:
            # Search for news
            search_terms = self._get_search_terms(symbol)
            from_date = (datetime.now() - timedelta(hours=hours_back)).isoformat()
            
            articles_list = []
            for term in search_terms:
                try:
                    response = self.news_client.get_everything(
                        q=term,
                        from_param=from_date,
                        language='en',
                        sort_by='relevancy',
                        page_size=10
                    )
                    if response and response.get('articles'):
                        articles_list.extend(response['articles'])
                except Exception as e:
                    logger.warning(f"Error fetching news for {term}: {e}")
            
            # Analyze sentiment
            sentiments = []
            for article in articles_list:
                title = article.get('title', '')
                description = article.get('description', '')
                text = f"{title}. {description}"
                
                if text.strip():
                    score = self.analyze_text(text)
                    sentiments.append(score)
            
            avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0.0
            
            return {
                'score': avg_sentiment,
                'articles': articles_list[:10],  # Top 10
                'count': len(sentiments),
                'source': 'news'
            }
            
        except Exception as e:
            logger.error(f"Error getting news sentiment: {e}")
            return {'score': 0.0, 'articles': [], 'count': 0}
    
    async def get_twitter_sentiment(
        self,
        symbol: str,
        hours_back: int = 24,
        max_tweets: int = 100
    ) -> Dict[str, Any]:
        """
        Get sentiment from Twitter/X posts.
        
        Args:
            symbol: Cryptocurrency symbol
            hours_back: How many hours back to search
            max_tweets: Maximum tweets to analyze
            
        Returns:
            Dictionary with sentiment score and tweets
        """
        if not self.twitter_client:
            logger.warning("Twitter API not configured")
            return {'score': 0.0, 'tweets': [], 'count': 0}
        
        try:
            # Search for tweets
            search_terms = self._get_search_terms(symbol)
            query = ' OR '.join(search_terms) + ' -is:retweet lang:en'
            
            start_time = datetime.utcnow() - timedelta(hours=hours_back)
            
            tweets = self.twitter_client.search_recent_tweets(
                query=query,
                start_time=start_time,
                max_results=min(max_tweets, 100),
                tweet_fields=['created_at', 'public_metrics']
            )
            
            # Analyze sentiment
            sentiments = []
            tweet_list = []
            
            if tweets.data:
                for tweet in tweets.data:
                    score = self.analyze_text(tweet.text)
                    sentiments.append(score)
                    tweet_list.append({
                        'text': tweet.text,
                        'sentiment': score,
                        'created_at': tweet.created_at
                    })
            
            avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0.0
            
            return {
                'score': avg_sentiment,
                'tweets': tweet_list[:20],  # Top 20
                'count': len(sentiments),
                'source': 'twitter'
            }
            
        except Exception as e:
            logger.error(f"Error getting Twitter sentiment: {e}")
            return {'score': 0.0, 'tweets': [], 'count': 0}
    
    async def get_reddit_sentiment(
        self,
        symbol: str,
        hours_back: int = 24,
        max_posts: int = 50
    ) -> Dict[str, Any]:
        """
        Get sentiment from Reddit posts.
        
        Args:
            symbol: Cryptocurrency symbol
            hours_back: How many hours back to search
            max_posts: Maximum posts to analyze
            
        Returns:
            Dictionary with sentiment score and posts
        """
        if not self.reddit_client:
            logger.warning("Reddit API not configured")
            return {'score': 0.0, 'posts': [], 'count': 0}
        
        try:
            # Relevant subreddits
            subreddits = ['cryptocurrency', 'bitcoin', 'ethtrader', 'cryptomarkets']
            search_terms = self._get_search_terms(symbol)
            
            sentiments = []
            posts_list = []
            
            cutoff_time = datetime.utcnow().timestamp() - (hours_back * 3600)
            
            for subreddit_name in subreddits:
                try:
                    subreddit = self.reddit_client.subreddit(subreddit_name)
                    
                    for term in search_terms:
                        for post in subreddit.search(term, limit=max_posts // len(subreddits)):
                            if post.created_utc < cutoff_time:
                                continue
                            
                            text = f"{post.title}. {post.selftext}"
                            score = self.analyze_text(text)
                            sentiments.append(score)
                            
                            posts_list.append({
                                'title': post.title,
                                'text': post.selftext[:200],  # First 200 chars
                                'sentiment': score,
                                'subreddit': subreddit_name,
                                'score': post.score,
                                'created_at': datetime.fromtimestamp(post.created_utc)
                            })
                            
                            if len(posts_list) >= max_posts:
                                break
                        
                        if len(posts_list) >= max_posts:
                            break
                except Exception as e:
                    logger.warning(f"Error fetching from r/{subreddit_name}: {e}")
            
            avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0.0
            
            return {
                'score': avg_sentiment,
                'posts': posts_list[:20],  # Top 20
                'count': len(sentiments),
                'source': 'reddit'
            }
            
        except Exception as e:
            logger.error(f"Error getting Reddit sentiment: {e}")
            return {'score': 0.0, 'posts': [], 'count': 0}
    
    async def get_combined_sentiment(
        self,
        symbol: str,
        hours_back: int = 24
    ) -> Dict[str, Any]:
        """
        Get combined sentiment from all sources.
        
        Args:
            symbol: Cryptocurrency symbol
            hours_back: How many hours back to search
            
        Returns:
            Dictionary with aggregated sentiment and breakdown by source
        """
        # Fetch from all sources in parallel
        results = await asyncio.gather(
            self.get_news_sentiment(symbol, hours_back),
            self.get_twitter_sentiment(symbol, hours_back),
            self.get_reddit_sentiment(symbol, hours_back),
            return_exceptions=True
        )
        
        news_sentiment = results[0] if not isinstance(results[0], Exception) else {'score': 0.0, 'count': 0}
        twitter_sentiment = results[1] if not isinstance(results[1], Exception) else {'score': 0.0, 'count': 0}
        reddit_sentiment = results[2] if not isinstance(results[2], Exception) else {'score': 0.0, 'count': 0}
        
        # Weighted average (more weight to sources with more data)
        total_count = (
            news_sentiment['count'] +
            twitter_sentiment['count'] +
            reddit_sentiment['count']
        )
        
        if total_count > 0:
            combined_score = (
                (news_sentiment['score'] * news_sentiment['count']) +
                (twitter_sentiment['score'] * twitter_sentiment['count']) +
                (reddit_sentiment['score'] * reddit_sentiment['count'])
            ) / total_count
        else:
            combined_score = 0.0
        
        return {
            'symbol': symbol,
            'combined_score': combined_score,
            'breakdown': {
                'news': news_sentiment,
                'twitter': twitter_sentiment,
                'reddit': reddit_sentiment
            },
            'total_sources': total_count,
            'timestamp': datetime.utcnow(),
            'interpretation': self._interpret_sentiment(combined_score)
        }
    
    def _get_search_terms(self, symbol: str) -> List[str]:
        """Get relevant search terms for a cryptocurrency."""
        symbol = symbol.upper()
        
        term_map = {
            'BTC': ['Bitcoin', 'BTC', '$BTC'],
            'ETH': ['Ethereum', 'ETH', '$ETH'],
            'SOL': ['Solana', 'SOL', '$SOL'],
            'ADA': ['Cardano', 'ADA', '$ADA'],
            'XRP': ['Ripple', 'XRP', '$XRP'],
            'DOGE': ['Dogecoin', 'DOGE', '$DOGE'],
            'MATIC': ['Polygon', 'MATIC', '$MATIC'],
            'DOT': ['Polkadot', 'DOT', '$DOT'],
            'AVAX': ['Avalanche', 'AVAX', '$AVAX'],
            'LINK': ['Chainlink', 'LINK', '$LINK'],
        }
        
        return term_map.get(symbol, [symbol, f'${symbol}'])
    
    def _interpret_sentiment(self, score: float) -> str:
        """Convert sentiment score to interpretation."""
        if score >= 0.5:
            return "Very Bullish"
        elif score >= 0.2:
            return "Bullish"
        elif score >= -0.2:
            return "Neutral"
        elif score >= -0.5:
            return "Bearish"
        else:
            return "Very Bearish"


# Global sentiment analyzer instance
sentiment_analyzer = SentimentAnalyzer()

