"""
core/models.py - 数据模型定义
"""
from datetime import datetime
from typing import List, Optional, Literal
from pydantic import BaseModel, Field


class RawNews(BaseModel):
    """原始资讯"""
    id: str
    title: str
    source: str
    url: str
    summary: str
    published_at: Optional[str] = None
    fetched_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class FilterResult(BaseModel):
    """筛选结果"""
    news: RawNews
    quality_score: float = Field(ge=0.0, le=1.0)
    relevance_score: float = Field(ge=0.0, le=1.0)
    reasons: List[str] = []


class AnalysisResult(BaseModel):
    """分析结果"""
    news: RawNews
    sentiment: Literal["positive", "neutral", "negative"] = "neutral"
    sentiment_score: float = Field(ge=-1.0, le=1.0)
    heat_score: float = Field(ge=0.0, le=1.0)
    key_topics: List[str] = []
    summary: str = ""
    insights: List[str] = []
    relevance_to_ai: float = Field(ge=0.0, le=1.0)


class NewsReport(BaseModel):
    """最终报告"""
    date: str
    title: str
    overview: str
    items: List[ReportItem]
    top_stories: List[str]
    market_mood: str
    generated_at: str = Field(default_factory=lambda: datetime.now().isoformat())


class ReportItem(BaseModel):
    """报告条目"""
    rank: int
    title: str
    source: str
    summary: str
    sentiment: str
    key_takeaway: str
    tags: List[str] = []


class AgentConfig(BaseModel):
    """Agent配置"""
    name: str
    model: str
    temperature: float = 0.7
    max_tokens: int = 2000


class SystemConfig(BaseModel):
    """系统配置"""
    mimo_api_key: str
    mimo_api_base: str = "https://api.mimimo.com/v1"
    fetcher_model: str = "MiMo-V2.5-Lite"
    analyzer_model: str = "MiMo-V2.5-Pro"
    writer_model: str = "MiMo-V2.5-Pro"
    max_news_count: int = 50
    quality_threshold: float = 0.6
    relevance_threshold: float = 0.5