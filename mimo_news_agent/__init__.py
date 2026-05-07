"""
mimo-news-agent - AI News Analysis Agent based on Xiaomi MiMo
"""
from .mimo_client import MiMoClient
from .web_scraper import WebScraper
from .news_agent import NewsAnalysisAgent

__version__ = "0.1.0"
__all__ = ["MiMoClient", "WebScraper", "NewsAnalysisAgent"]
