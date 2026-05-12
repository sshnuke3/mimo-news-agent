"""
agents/orchestrator.py - 主编/协调者
"""
from typing import List, Optional
from datetime import datetime
from agents.base import BaseAgent
from agents.fetcher import FetcherAgent
from agents.filter import FilterAgent
from agents.analyzer import AnalyzerAgent
from agents.writer import WriterAgent
from core.models import NewsReport


class Orchestrator(BaseAgent):
    """主编协调者 - 负责整个工作流的调度和监控"""
    
    def __init__(self, client):
        super().__init__(
            name="Orchestrator",
            role="新闻主编",
            rules=[
                "统筹整个新闻生产流水线",
                "监控每个Agent的执行效率和错误率",
                "在关键节点进行质量把控",
                "协调各Agent之间的数据传递",
                "确保最终报告的质量和时效性"
            ],
            client=client,
            model="MiMo-V2.5-Pro",
            temperature=0.3
        )
        
        # 子Agent
        self.fetcher = FetcherAgent(client)
        self.filter = FilterAgent(client)
        self.analyzer = AnalyzerAgent(client)
        self.writer = WriterAgent(client)
        
        # 统计
        self.start_time = None
        self.agent_stats = {}
    
    def run_daily(self, date: str = None) -> NewsReport:
        """运行每日新闻生成流程"""
        self.start_time = datetime.now()
        date = date or datetime.now().strftime("%Y-%m-%d")
        
        print(f"\n{'='*50}")
        print(f"🤖 Mimo-News-Agent 启动")
        print(f"📅 {date}")
        print(f"{'='*50}\n")
        
        # Step 1: 抓取
        print(f"[1/4] 📰 Fetcher Agent 正在抓取资讯...")
        raw_news = self.fetcher.fetch_news(count=30)
        print(f"       └─ 获取 {len(raw_news)} 条原始资讯\n")
        
        # Step 2: 筛选
        print(f"[2/4] 🔍 Filter Agent 正在筛选...")
        passed, rejected = self.filter.filter_news(raw_news)
        print(f"       └─ 质量评估通过 {len(passed)} 条\n")
        
        if not passed:
            print("⚠️ 没有通过筛选的资讯，报告生成终止")
            # 返回空报告
            return NewsReport(
                date=date,
                title=f"🤖 AI 资讯日报 | {date}",
                overview="今日无符合标准的AI资讯。",
                items=[],
                top_stories=[],
                market_mood="📊 市场情绪：数据不足"
            )
        
        # Step 3: 分析
        print(f"[3/4] 🧠 Analyzer Agent 正在分析...")
        analysis_results = self.analyzer.analyze_batch(passed)
        overview = self.analyzer.generate_overview(analysis_results)
        print(f"       └─ 完成情感分析、热度预测\n")
        
        # Step 4: 撰写
        print(f"[4/4] ✍️ Writer Agent 正在撰写...")
        report = self.writer.write_report(analysis_results, overview, date)
        output_path = self.writer.export_markdown(report)
        print(f"       └─ 生成 Markdown 报告\n")
        
        # 统计
        elapsed = (datetime.now() - self.start_time).total_seconds()
        
        print(f"{'='*50}")
        print(f"✅ 报告已保存至 {output_path}")
        print(f"📊 总耗时: {elapsed:.1f} 秒")
        print(f"{'='*50}\n")
        
        # 打印各Agent统计
        self._print_stats()
        
        return report
    
    def _print_stats(self):
        """打印各Agent统计"""
        print("📈 Agent 运行统计：")
        for agent in [self.fetcher, self.filter, self.analyzer, self.writer]:
            stats = agent.get_stats()
            print(f"  - {stats['name']}: {stats['calls']}次调用, "
                  f"成功率 {stats['success_rate']:.0%}, "
                  f"预估tokens {stats['tokens_estimate']:,}")
        print()
    
    def get_system_status(self) -> dict:
        """获取系统状态"""
        return {
            "uptime": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0,
            "agents": {
                "fetcher": self.fetcher.get_stats(),
                "filter": self.filter.get_stats(),
                "analyzer": self.analyzer.get_stats(),
                "writer": self.writer.get_stats()
            }
        }