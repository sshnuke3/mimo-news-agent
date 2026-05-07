#!/usr/bin/env python3
"""
mimo-news-agent CLI
AI News Analysis Agent - Powered by Xiaomi MiMo

Usage:
    python main.py --urls "url1" "url2" ...
    python main.py --interactive
    python main.py --version
"""
import os
import sys
import json
import click
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from mimo_news_agent import MiMoClient, WebScraper, NewsAnalysisAgent
from rich.console import Console

console = Console()


@click.command()
@click.option(
    "--urls",
    "-u",
    type=str,
    multiple=True,
    help="News article URLs to analyze (can specify multiple)",
)
@click.option(
    "--interactive",
    "-i",
    is_flag=True,
    help="Run in interactive mode",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    help="Save report to JSON file",
)
@click.option(
    "--api-key",
    type=str,
    help="MiMo API key (or set MIMO_API_KEY env var)",
)
@click.option(
    "--model",
    type=str,
    default="mimo-v2.5-pro",
    help="MiMo model to use",
)
@click.version_option(version="0.1.0")
def cli(urls, interactive, output, api_key, model):
    """
    AI News Analysis Agent - Powered by Xiaomi MiMo

    Examples:

        \b
        # Analyze multiple news URLs
        mimo-news -u "https://example.com/article1" "https://example.com/article2"

        \b
        # Interactive mode
        mimo-news --interactive

        \b
        # Save report to file
        mimo-news -u "URL" -o report.json
    """
    # Check API key
    api_key = api_key or os.getenv("MIMO_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        console.print("[bold red]Error:[/bold red] API key required.")
        console.print("Set MIMO_API_KEY environment variable or use --api-key option.")
        console.print("\nGet your API key at: https://platform.xiaomimimo.com")
        sys.exit(1)

    # Initialize clients
    mimo_client = MiMoClient(api_key=api_key, model=model)
    scraper = WebScraper()
    agent = NewsAnalysisAgent(mimo_client=mimo_client, scraper=scraper)

    # Interactive mode
    if interactive:
        agent.interactive_mode()
        return

    # URL analysis mode
    if not urls:
        console.print("[bold yellow]No URLs provided.[/bold yellow]")
        console.print("Use --interactive for interactive mode or --urls to specify URLs.")
        console.print("\nExample:")
        console.print("  mimo-news -u \"https://news.example.com/article1\"")
        sys.exit(1)

    # Analyze URLs
    try:
        report = agent.analyze_urls(list(urls))

        if output:
            # Save to JSON
            with open(output, "w", encoding="utf-8") as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            console.print(f"\n[bold green]✓[/bold green] Report saved to: {output}")

        # Print to console
        agent.print_report(report)

    except KeyboardInterrupt:
        console.print("\n[yellow]Interrupted by user[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[bold red]Error:[/bold red] {str(e)}")
        if os.getenv("DEBUG"):
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    cli()
