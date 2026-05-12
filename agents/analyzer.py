"""
agents/analyzer.py - 分析师 Agent
"""
from typing import List
from agents.base import BaseAgent
from core.models import FilterResult, AnalysisResult


class AnalyzerAgent(BaseAgent):
    """分析师 - 负责深度分析和洞察挖掘"""
    
    def __init__(self, client, model: str = "MiMo-V2.5-Pro"):
        super().__init__(
            name="Analyzer",
            role="AI行业资深分析师",
            rules=[
                "分析资讯的情感倾向（正面/中性/负面）",
                "预测资讯的传播热度潜力",
                "挖掘资讯背后的深层含义和关联",
                "识别重要的行业趋势和信号",
                "提炼对从业者的关键启示"
            ],
            client=client,
            model=model,
            temperature=0.6
        )
    
    def analyze_batch(self, filter_results: List[FilterResult]) -> List[AnalysisResult]:
        """批量分析资讯"""
        self.log(f"开始深度分析 {len(filter_results)} 条资讯...")
        
        results = []
        for fr in filter_results:
            result = self._analyze_single(fr)
            results.append(result)
        
        self.log(f"分析完成，生成 {len(results)} 条分析结果")
        return results
    
    def _analyze_single(self, filter_result: FilterResult) -> AnalysisResult:
        """分析单条资讯"""
        news = filter_result.news
        
        task = f"""作为AI行业分析师，请对以下资讯进行深度分析：

标题：{news.title}
来源：{news.source}
原始摘要：{news.summary}

请从以下维度进行分析：

1. **情感分析**：判断文章整体情感倾向（正面/中性/负面），并说明原因
2. **热度预测**：评估这条资讯的传播潜力（0-1），考虑因素包括：话题新鲜度、受众范围、情绪共鸣点
3. **关键主题**：提取2-4个核心主题标签
4. **一句话总结**：用一句话概括这条资讯最重要的信息
5. **核心洞察**：提炼1-2条对AI从业者有价值的洞察或警示

请用中文回答，格式清晰。"""

        response = self.run(task)
        
        # 解析结果（简化版）
        sentiment = "neutral"
        sentiment_score = 0.0
        
        if "正面" in response:
            sentiment = "positive"
            sentiment_score = 0.6
        elif "负面" in response:
            sentiment = "negative"
            sentiment_score = -0.4
        
        # 提取主题标签（简化）
        topics = []
        for keyword in ["开源", "安全", "商业化", "芯片", "模型", "融资", "发布", "合作"]:
            if keyword in news.title or keyword in news.summary:
                topics.append(keyword)
        
        return AnalysisResult(
            news=news,
            sentiment=sentiment,
            sentiment_score=sentiment_score,
            heat_score=0.7,
            key_topics=topics[:4] if topics else ["AI"],
            summary=news.summary,
            insights=[s.strip() for s in response.split('\n') if s.strip()][:3],
            relevance_to_ai=filter_result.relevance_score
        )
    
    def generate_overview(self, analysis_results: List[AnalysisResult]) -> str:
        """生成整体概览"""
        if not analysis_results:
            return "今日无重要资讯。"
        
        total = len(analysis_results)
        positive = sum(1 for r in analysis_results if r.sentiment == "positive")
        negative = sum(1 for r in analysis_results if r.sentiment == "negative")
        
        # 找出最热门的资讯
        hot_news = sorted(analysis_results, key=lambda x: x.heat_score, reverse=True)[:3]
        
        task = f"""基于以下{len(analysis_results)}条AI资讯，生成一份整体概览：

1. 今日资讯整体情绪：正面{positive}条，负面{negative}条，中性{total-positive-negative}条
2. 最热门的三条资讯：
{chr(10).join([f"   - {n.title}: {n.summary}" for n in hot_news])}

请用2-3段话总结今日AI行业整体态势，语气专业、中立。"""

        return self.run(task)