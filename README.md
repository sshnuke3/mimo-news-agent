# 🤖 mimo-news-agent

> AI News Analysis Agent - Powered by Xiaomi MiMo Large Language Model

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

A multi-step reasoning AI agent that fetches news articles from URLs, analyzes content using Xiaomi's MiMo model, and generates structured analysis reports.

## ✨ Features

- 📰 **Web Scraping** - Fetches articles from multiple news sources (WeChat, news sites, blogs)
- 🧠 **Multi-step Reasoning** - Uses Xiaomi MiMo for deep analytical reasoning
- 📊 **Multi-dimensional Analysis** - Summary, sentiment, comparison, impact assessment
- 📝 **Report Generation** - Generates structured Chinese-language analysis reports
- ⚡ **Batch Processing** - Analyzes multiple URLs in one go
- 🎯 **Agent Workflow** - Sophisticated reasoning agent with explicit thought process

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -e .
```

### 2. Configure API Key

**Option A: Environment Variable**
```bash
export MIMO_API_KEY=your_api_key_here
```

**Option B: .env File**
```bash
cp .env.example .env
# Edit .env and add your API key
```

**Get your MiMo API Key:**
- Apply for free credits: https://100t.xiaomimimo.com
- API Platform: https://platform.xiaomimimo.com

### 3. Run

```bash
# Analyze multiple URLs
python main.py -u "https://news.example.com/article1" "https://news.example.com/article2"

# Interactive mode
python main.py --interactive

# Save report to file
python main.py -u "URL" -o report.json
```

## 📖 Usage Examples

### Python API

```python
from mimo_news_agent import MiMoClient, WebScraper, NewsAnalysisAgent

# Initialize
mimo = MiMoClient(api_key="your_api_key")
scraper = WebScraper()
agent = NewsAnalysisAgent(mimo_client=mimo, scraper=scraper)

# Analyze URLs
urls = [
    "https://mp.weixin.qq.com/s/example1",
    "https://mp.weixin.qq.com/s/example2",
]
report = agent.analyze_urls(urls)

# Print or save
agent.print_report(report)
```

### CLI

```bash
# Single URL
python main.py -u "https://mp.weixin.qq.com/s/xxx"

# Multiple URLs
python main.py -u "url1" "url2" "url3"

# Interactive mode
python main.py -i

# Custom model
python main.py -u "url" --model mimo-v2.5-flash

# Save output
python main.py -u "url" -o analysis.json
```

## 🏗️ Project Structure

```
mimo-news-agent/
├── main.py                      # CLI entry point
├── mimo_news_agent/
│   ├── __init__.py
│   ├── mimo_client.py          # MiMo API client (OpenAI-compatible)
│   ├── web_scraper.py          # Web content fetcher
│   └── news_agent.py           # Main analysis agent
├── requirements.txt
├── pyproject.toml
├── .env.example
└── README.md
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MIMO_API_KEY` | Xiaomi MiMo API key | Required |
| `MIMO_BASE_URL` | API base URL | `https://api.mimoapi.com/v1` |
| `MIMO_MODEL` | Model to use | `mimo-v2.5-pro` |
| `MAX_TOKENS` | Max response tokens | `4096` |
| `TEMPERATURE` | Sampling temperature | `0.7` |

### Available Models

- `mimo-v2.5-pro` - Flagship reasoning model (recommended)
- `mimo-v2.5-flash` - Lightweight fast model

## 🤝 How It Works

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│  URLs Input │───►│ Web Scraper  │───►│  Articles   │
└─────────────┘    └──────────────┘    └──────┬──────┘
                                              │
                                              ▼
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│ Final Report│◄───│ MiMo Model   │◄───│ Content +   │
└─────────────┘    └──────────────┘    │ Analysis    │
                      │               └─────────────┘
                      │
                      ▼
              ┌─────────────────┐
              │ Multi-step      │
              │ Reasoning:      │
              │ - Summary       │
              │ - Sentiment     │
              │ - Comparison    │
              │ - Impact        │
              │ - Insights      │
              └─────────────────┘
```

## 🎯 Analysis Dimensions

1. **News Summary** - Core points, key figures, events
2. **Sentiment Analysis** - Emotional tone and intensity
3. **Comparison** - Cross-article themes and differences
4. **Impact Assessment** - Short/medium/long-term effects
5. **Key Insights** - Trends and actionable recommendations

## 📄 License

MIT License - See [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- [Xiaomi MiMo](https://mimo.xiaomimimo.com/) - The powerful LLM model powering this agent
- [OpenAI](https://openai.com/) - For the OpenAI-compatible API format
