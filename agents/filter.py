"""
agents/filter.py - 内容审核 Agent
"""
from typing import List, Tuple
from agents.base import BaseAgent
from core.models import RawNews, FilterResult


class FilterAgent(BaseAgent):
    """内容审核员 - 负责质量和相关性评估"""
    
    def __init__(self, client, model: str = "MiMo-V2.5-Pro"):
        super().__init__(
            name="Filter",
            role="内容审核专员",
            rules=[
                "评估每条资讯的内容质量（信息量、完整性、可信度）",
                "评估资讯与AI领域的相关性",
                "判断是否为原创报道还是转载",
                "识别标题党或夸大内容",
                "输出质量分数和相关性分数（0-1之间）"
            ],
            client=client,
            model=model,
            temperature=0.3
        )
    
    def filter_news(
        self,
        news_list: List[RawNews],
        quality_threshold: float = 0.6,
        relevance_threshold: float = 0.5
    ) -> Tuple[List[FilterResult], List[FilterResult]]:
        """
        筛选资讯
        
        Args:
            news_list: 原始资讯列表
            quality_threshold: 质量阈值
            relevance_threshold: 相关性阈值
        
        Returns:
            (通过列表, 淘汰列表)
        """
        self.log(f"开始筛选 {len(news_list)} 条资讯...")
        
        passed = []
        rejected = []
        
        for news in news_list:
            result = self._evaluate_single(news)
            
            if result.quality_score >= quality_threshold and result.relevance_score >= relevance_threshold:
                passed.append(result)
            else:
                rejected.append(result)
        
        self.log(f"筛选完成，通过 {len(passed)} 条，淘汰 {len(rejected)} 条")
        
        return passed, rejected
    
    def _evaluate_single(self, news: RawNews) -> FilterResult:
        """评估单条资讯"""
        task = f"""请评估以下AI资讯的质量和相关性：

标题：{news.title}
来源：{news.source}
摘要：{news.summary}

请给出：
1. 质量分数（0-1）：评估信息完整性、可信度、原创性
2. 相关性分数（0-1）：评估与AI人工智能领域的相关程度
3. 简要说明评估理由

请用以下格式回答：
质量分数: X.XX
相关性分数: X.XX
评估理由: ..."""

        response = self.run(task)
        
        # 简单解析结果
        try:
            lines = response.split('\n')
            quality = 0.8
            relevance = 0.8
            
            for line in lines:
                if '质量分数' in line:
                    score = line.split(':')[-1].strip()
                    quality = float(score)
                elif '相关性分数' in line:
                    score = line.split(':')[-1].strip()
                    relevance = float(score)
            
            return FilterResult(
                news=news,
                quality_score=min(quality, 1.0),
                relevance_score=min(relevance, 1.0),
                reasons=[response[:100]]
            )
        except:
            return FilterResult(
                news=news,
                quality_score=0.5,
                relevance_score=0.5,
                reasons=["解析失败，使用默认值"]
            )