"""
agents/writer.py - 编辑 Agent
"""
from typing import List
from datetime import datetime
from agents.base import BaseAgent
from core.models import AnalysisResult, NewsReport, ReportItem


class WriterAgent(BaseAgent):
    """编辑 - 负责撰写和排版"""
    
    def __init__(self, client, model: str = "MiMo-V2.5-Pro"):
        super().__init__(
            name="Writer",
            role="专业科技内容编辑",
            rules=[
                "撰写简洁有力的标题和导语",
                "确保内容准确、表达清晰",
                "适当使用emoji增加可读性",
                "合理控制每条资讯的篇幅",
                "按重要性和热度排序"
            ],
            client=client,
            model=model,
            temperature=0.5
        )
    
    def write_report(
        self,
        analysis_results: List[AnalysisResult],
        overview: str,
        date: str = None
    ) -> NewsReport:
        """生成最终报告"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        self.log(f"开始撰写报告，包含 {len(analysis_results)} 条资讯...")
        
        # 排序
        sorted_results = sorted(
            analysis_results,
            key=lambda x: (x.heat_score, x.relevance_to_ai),
            reverse=True
        )
        
        # 生成报告条目
        items = []
        for i, ar in enumerate(sorted_results, 1):
            item = self._write_single_item(i, ar)
            items.append(item)
        
        # 提取头条
        top_stories = [item.title for item in items[:5]]
        
        # 判断市场情绪
        sentiments = [r.sentiment for r in sorted_results]
        market_mood = self._judge_mood(sentiments)
        
        report = NewsReport(
            date=date,
            title=f"🤖 AI 资讯日报 | {date}",
            overview=overview,
            items=items,
            top_stories=top_stories,
            market_mood=market_mood
        )
        
        self.log(f"报告撰写完成，共 {len(items)} 条内容")
        return report
    
    def _write_single_item(self, rank: int, ar: AnalysisResult) -> ReportItem:
        """撰写单条内容"""
        news = ar.news
        
        task = f"""为以下AI资讯撰写报告条目：

标题：{news.title}
来源：{news.source} {f"| {news.published_at}" if news.published_at else ""}
摘要：{news.summary}
情感：{ar.sentiment} | 热度：{ar.heat_score:.0%} | 主题：{', '.join(ar.key_topics)}

请撰写报告条目，要求：
1. 小标题：简洁有力，吸引眼球（10-20字）
2. 核心摘要：2-3句话概括最重要信息
3. 关键要点：1句话提炼对读者的价值
4. 标签：2-4个相关标签

格式：
### 标题
**来源** | 热度: XX%

[摘要内容]

💡 关键要点：...

标签：#tag1 #tag2"""

        response = self.run(task)
        
        # 简单解析
        title = news.title
        summary = news.summary
        key_takeaway = ar.insights[0] if ar.insights else summary[:50]
        
        return ReportItem(
            rank=rank,
            title=title,
            source=news.source,
            summary=summary,
            sentiment=ar.sentiment,
            key_takeaway=key_takeaway,
            tags=ar.key_topics[:4]
        )
    
    def _judge_mood(self, sentiments: List[str]) -> str:
        """判断市场情绪"""
        pos = sentiments.count("positive")
        neg = sentiments.count("negative")
        total = len(sentiments)
        
        if total == 0:
            return "📊 市场情绪：中性"
        
        ratio = pos / total
        
        if ratio > 0.6:
            return "🟢 市场情绪：乐观"
        elif ratio < 0.3:
            return "🔴 市场情绪：谨慎"
        else:
            return "🟡 市场情绪：中性"
    
    def export_markdown(self, report: NewsReport, output_path: str = None) -> str:
        """导出为 Markdown 格式"""
        if output_path is None:
            output_path = f"output/AI日报_{report.date.replace('-', '')}.md"
        
        lines = [
            f"# {report.title}",
            "",
            "---",
            "",
            report.overview,
            "",
            "---",
            "",
            "## 📰 今日要点",
            ""
        ]
        
        # 头条列表
        for i, story in enumerate(report.top_stories, 1):
            lines.append(f"{i}. {story}")
        
        lines.extend([
            "",
            "---",
            "",
            f"## 📈 完整报导 | {report.market_mood}",
            ""
        ])
        
        # 内容条目
        for item in report.items:
            sentiment_icon = {"positive": "🟢", "negative": "🔴", "neutral": "🟡"}.get(item.sentiment, "")
            
            lines.extend([
                f"### {sentiment_icon} {item.title}",
                f"**来源**：{item.source}",
                "",
                item.summary,
                "",
                f"💡 *{item.key_takeaway}*",
                ""
            ])
            
            if item.tags:
                lines.append(f"标签：{' '.join(f'`{t}`' for t in item.tags)}")
            
            lines.append("")
        
        # 页脚
        lines.extend([
            "---",
            "",
            f"*报告生成时间：{report.generated_at}*",
            "",
            "🦞 **Mimo-News-Agent** | 基于小米 MiMo 大模型"
        ])
        
        content = "\n".join(lines)
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)
        
        self.log(f"报告已保存至 {output_path}")
        return output_path