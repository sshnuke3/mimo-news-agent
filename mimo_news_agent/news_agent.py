"""
AI News Analysis Agent
Multi-step reasoning agent for news analysis and report generation
"""
import json
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.tree import Tree
from rich.syntax import Syntax
from .mimo_client import MiMoClient
from .web_scraper import WebScraper


console = Console()


class NewsAnalysisAgent:
    """
    An AI agent that:
    1. Fetches news articles from URLs
    2. Analyzes content using Xiaomi MiMo model
    3. Generates structured analysis reports
    4. Performs multi-step reasoning for complex topics
    """

    SYSTEM_PROMPT = """你是一个专业的新闻分析智能体，专门用于深度分析新闻内容和行业动态。

你的工作流程：
1. 信息获取 - 从多个来源收集信息
2. 事实提取 - 识别核心事实、数据和事件
3. 背景分析 - 分析相关背景和上下文
4. 影响评估 - 评估对行业/社会的影响
5. 趋势预测 - 预判未来发展趋势
6. 观点综合 - 提供独立、客观的分析结论

分析要求：
- 结构化输出，使用清晰的标题和要点
- 引用具体数据和来源
- 区分事实和观点
- 指出潜在的偏见或局限性
- 提供可操作的洞察和建议

你将分析一系列新闻文章，请提供专业、深入的分析。"""

    def __init__(
        self,
        mimo_client: Optional[MiMoClient] = None,
        scraper: Optional[WebScraper] = None,
    ):
        self.mimo = mimo_client or MiMoClient()
        self.scraper = scraper or WebScraper()

    def analyze_urls(self, urls: list[str], verbose: bool = True) -> dict:
        """
        Main entry point: fetch URLs and analyze their content.

        Args:
            urls: List of news article URLs
            verbose: Print detailed progress

        Returns:
            Comprehensive analysis report
        """
        if verbose:
            console.print(Panel.fit(
                "[bold cyan]🔍 AI News Analysis Agent[/bold cyan]\n"
                f"Target: {len(urls)} articles",
                border_style="cyan",
            ))

        # Step 1: Fetch content from all URLs
        if verbose:
            console.print("\n[bold]Step 1: Fetching articles...[/bold]")

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Fetching...", total=len(urls))
            articles = []
            for url in urls:
                result = self.scraper.fetch(url)
                articles.append(result)
                progress.update(task, advance=1)

        # Filter successful fetches
        successful = [a for a in articles if a.get("success")]
        failed = [a for a in articles if not a.get("success")]

        if verbose:
            console.print(f"✓ Fetched {len(successful)}/{len(urls)} articles successfully")

        if not successful:
            return {
                "success": False,
                "error": "Failed to fetch any articles",
                "failed_urls": [a["url"] for a in failed],
            }

        # Step 2: Prepare content for analysis
        if verbose:
            console.print("\n[bold]Step 2: Preparing content...[/bold]")

        content_blocks = []
        for article in successful:
            block = f"""来源: {article.get('source', 'Unknown')}
标题: {article.get('title', 'No title')}
日期: {article.get('date', 'Unknown'}
内容:
{article.get('content', '')[:3000]}
---
"""
            content_blocks.append(block)

        combined_content = "\n".join(content_blocks)

        # Step 3: Multi-step analysis
        if verbose:
            console.print("\n[bold]Step 3: Deep analysis with MiMo...[/bold]")

        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
            progress.add_task("Analyzing...", total=None)

            # Run multiple analysis perspectives
            analyses = {}

            # News summary analysis
            analyses["summary"] = self.mimo.analyze(
                combined_content,
                task="news_summary"
            )

            # Sentiment analysis
            analyses["sentiment"] = self.mimo.analyze(
                combined_content,
                task="sentiment"
            )

            # Cross-article comparison
            analyses["comparison"] = self.mimo.chat(
                [{"role": "user", "content": f"""请对比分析以下多篇新闻，找出它们的共同主题、差异点和相互关系。

内容：
{combined_content[:8000]}

请输出：
1. 共同主题
2. 各文章的核心观点差异
3. 事件之间的关联性
4. 整体行业/领域趋势"""}],
                system_prompt="你是一个专业的对比分析专家。",
            )

            # Industry impact assessment
            analyses["impact"] = self.mimo.chat(
                [{"role": "user", "content": f"""评估以下新闻对相关行业和社会的潜在影响。

内容：
{combined_content[:8000]}

请分析：
1. 短期影响（1-6个月）
2. 中期影响（1-3年）
3. 长期影响（3年以上）
4. 主要利益相关方
5. 风险和机遇"""}],
                system_prompt="你是一个行业研究专家。",
            )

            # Key insights and predictions
            analyses["insights"] = self.mimo.agent_reasoning(
                objective="从以下新闻中提取关键洞察，预测未来发展趋势，并提出可操作的建议",
                context=combined_content[:8000],
            )

        # Step 4: Generate final report
        if verbose:
            console.print("\n[bold]Step 4: Generating report...[/bold]")

        final_report = self._generate_report(
            articles=successful,
            analyses=analyses,
            failed=failed,
        )

        return final_report

    def _generate_report(self, articles: list[dict], analyses: dict, failed: list[dict]) -> dict:
        """Generate a structured final report"""

        # Overall summary using MiMo
        report_prompt = f"""请基于以下多个维度的分析结果，生成一份完整的中文分析报告。

分析维度结果：

【新闻摘要分析】
{analyses.get('summary', '')[:3000]}

【情感分析】
{analyses.get('sentiment', '')[:2000]}

【对比分析】
{analyses.get('comparison', '')[:2000]}

【影响评估】
{analyses.get('impact', '')[:2000]}

【关键洞察】
{analyses.get('insights', {}).get('reasoning', '')[:2000]}

请生成一份结构清晰、专业深入的分析报告，包含：
1. 执行摘要
2. 核心发现
3. 深度分析
4. 趋势预判
5. 结论与建议
"""

        final_report_text = self.mimo.chat(
            [{"role": "user", "content": report_prompt}],
            system_prompt="你是一个专业的行业分析师，擅长生成清晰、深入、有价值的分析报告。",
            max_tokens=4096,
        )

        return {
            "success": True,
            "articles_analyzed": len(articles),
            "articles": [
                {
                    "title": a.get("title", ""),
                    "source": a.get("source", ""),
                    "date": a.get("date", ""),
                    "url": a.get("url", ""),
                }
                for a in articles
            ],
            "failed_urls": [f["url"] for f in failed],
            "analyses": analyses,
            "final_report": final_report_text,
        }

    def print_report(self, report: dict):
        """Print report to console with rich formatting"""
        if not report.get("success"):
            console.print(f"[bold red]Error:[/bold red] {report.get('error', 'Unknown error')}")
            return

        # Header
        console.print(Panel.fit(
            f"[bold cyan]📊 Analysis Report[/bold cyan]\n"
            f"Articles analyzed: {report['articles_analyzed']}",
            border_style="cyan",
        ))

        # Article list
        tree = Tree("[bold]📰 Articles Analyzed[/bold]")
        for i, article in enumerate(report["articles"], 1):
            tree.add(f"[{i}] {article['title']}")
            tree.add(f"    Source: {article['source']} | Date: {article['date']}")

        console.print(tree)

        # Final report
        console.print("\n[bold cyan]📝 Final Analysis Report[/bold cyan]")
        console.print(Panel(report["final_report"], border_style="cyan", padding=(1, 1)))

        # Failed URLs
        if report.get("failed_urls"):
            console.print(f"\n[bold yellow]⚠️ Failed to fetch:[/bold yellow]")
            for url in report["failed_urls"]:
                console.print(f"  - {url}")

    def interactive_mode(self):
        """Run agent in interactive mode"""
        console.print(Panel.fit(
            "[bold cyan]🤖 AI News Analysis Agent - Interactive Mode[/bold cyan]\n"
            "Enter news URLs (one per line), or 'done' to finish, 'quit' to exit",
            border_style="cyan",
        ))

        urls = []
        while True:
            user_input = console.input("\n[bold green]>[/bold green] ")
            if user_input.lower() in ("quit", "exit", "q"):
                break
            if user_input.lower() in ("done", "finish", ""):
                if urls:
                    break
                console.print("[yellow]Please enter at least one URL[/yellow]")
                continue

            url = user_input.strip()
            if url:
                urls.append(url)
                console.print(f"  Added: {url} ({len(urls)} total)")

        if urls:
            report = self.analyze_urls(urls)
            self.print_report(report)
