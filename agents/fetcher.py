"""
agents/fetcher.py - 资讯采集 Agent
"""
from typing import List, Dict
from agents.base import BaseAgent
from core.models import RawNews


class FetcherAgent(BaseAgent):
    """信息采集员 - 负责抓取和去重"""
    
    def __init__(self, client, model: str = "MiMo-V2.5-Lite"):
        super().__init__(
            name="Fetcher",
            role="专业资讯采集员",
            rules=[
                "从多个数据源收集 AI 行业最新资讯",
                "确保标题、来源、链接、摘要信息完整",
                "过滤明显的广告和软文",
                "去除重复或高度相似的内容",
                "对资讯进行初步质量打分"
            ],
            client=client,
            model=model,
            temperature=0.3
        )
    
    def fetch_news(self, query: str = "AI人工智能 最新资讯", count: int = 30) -> List[RawNews]:
        """
        抓取 AI 资讯
        
        Args:
            query: 搜索关键词
            count: 目标数量
        
        Returns:
            去重后的原始资讯列表
        """
        self.log(f"开始抓取资讯，关键词: {query}")
        
        # 模拟数据，实际项目中接入真实数据源
        mock_news = self._generate_mock_news(count)
        
        # 去重
        seen_titles = set()
        unique_news = []
        for news in mock_news:
            title_key = news["title"][:20]
            if title_key not in seen_titles:
                seen_titles.add(title_key)
                unique_news.append(news)
        
        self.log(f"抓取完成，原始 {count} 条，去重后 {len(unique_news)} 条")
        
        return [
            RawNews(
                id=f"news_{i}",
                title=n["title"],
                source=n["source"],
                url=n["url"],
                summary=n["summary"],
                published_at=n.get("published_at")
            )
            for i, n in enumerate(unique_news)
        ]
    
    def _generate_mock_news(self, count: int) -> List[Dict]:
        """生成模拟资讯数据"""
        sources = ["DoNews", "36kr", "TechCrunch", "VentureBeat", "The Verge", "Reuters", "MIT Tech Review"]
        
        templates = [
            ("小米发布MiMo-V2.5新版本", "小米宣布其MiMo大模型新版本在多项基准测试中刷新纪录", "小米"),
            ("OpenAI推出新推理模型", "OpenAI发布新一代推理模型，在数学和编程能力上显著提升", "OpenAI"),
            ("谷歌发布Gemini 3.0", "谷歌正式发布Gemini 3.0，多模态能力实现重大突破", "谷歌"),
            ("Anthropic扩展Claude功能", "Anthropic为Claude系列增加多项新功能，聚焦企业应用", "Anthropic"),
            ("英伟达AI芯片新进展", "英伟达宣布新一代AI训练芯片已完成量产准备", "英伟达"),
            ("微软推出AI开发工具", "微软发布新一代AI辅助编程工具，集成Copilot最新能力", "微软"),
            ("Meta开源新模型", "Meta宣布开源其最新大模型权重，性能对标GPT-4", "Meta"),
            ("AI创业投资热潮", "2026年Q1全球AI创业投资再创新高，达280亿美元", "Bloomberg"),
        ]
        
        news_list = []
        for i in range(count):
            title_tpl, summary, source = templates[i % len(templates)]
            news_list.append({
                "title": f"{title_tpl} #{i+1}",
                "source": sources[i % len(sources)],
                "url": f"https://example.com/news/{i+1}",
                "summary": summary,
                "published_at": None
            })
        
        return news_list