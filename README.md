# Mimo-News-Agent

> 基于小米 MiMo 大模型的多智能体 AI 资讯分析系统

## 概述

一个生产级别的多智能体系统，自动抓取、筛选、分析和生成 AI 行业资讯报告。系统由多个专业化 Agent 协同工作，模拟真实编辑团队的工作流程。

## 核心特性

- **多 Agent 协作**：4 个专业化 Agent 流水线作业
- **智能筛选**：根据影响力、相关性、去重多维度过滤
- **情感分析**：自动评估资讯情绪（正面/中性/负面）
- **热度预测**：基于多个维度预测资讯传播潜力
- **多格式输出**：支持 Markdown、HTML、JSON 格式
- **定时任务**：支持 Crontab 定时运行

## Agent 架构

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Fetcher    │───▶│  Filter     │───▶│  Analyzer   │───▶│  Writer     │
│  Agent       │    │  Agent      │    │  Agent      │    │  Agent      │
│  抓取资讯    │    │  筛选去重   │    │  深度分析   │    │  生成报告   │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
                                                                          │
                                                                          ▼
                                                             ┌─────────────────┐
                                                             │  Orchestrator   │
                                                             │  主编/协调者    │
                                                             └─────────────────┘
```

### Agent 职责

| Agent | 角色 | 能力 |
|-------|------|------|
| Fetcher | 信息采集员 | 爬虫、API调用、去重 |
| Filter | 内容审核员 | 相关性过滤、质量评估 |
| Analyzer | 分析师 | 情感分析、热度预测、关联挖掘 |
| Writer | 编辑 | 摘要撰写、格式排版、标题生成 |

## 技术栈

- Python 3.10+
- 小米 MiMo V2.5 API（核心推理）
- SQLite（本地缓存）
- APScheduler（定时任务）
- Rich（终端UI）
- Pydantic（数据验证）

## 目录结构

```
mimo-news-agent/
├── agents/
│   ├── __init__.py
│   ├── base.py           # Agent 基类
│   ├── orchestrator.py    # 主编（协调者）
│   ├── fetcher.py         # 采集员
│   ├── filter.py          # 审核员
│   ├── analyzer.py        # 分析师
│   └── writer.py          # 编辑
├── core/
│   ├── __init__.py
│   ├── config.py          # 配置管理
│   ├── mimo_client.py     # MiMo API 客户端
│   ├── cache.py           # 缓存管理
│   └── models.py          # Pydantic 数据模型
├── tools/
│   ├── __init__.py
│   ├── search.py          # 搜索工具
│   └── scrape.py          # 爬虫工具
├── output/
│   └── .gitkeep
├── logs/
│   └── .gitkeep
├── main.py                # 入口
├── scheduler.py           # 定时任务
├── requirements.txt
├── config.yaml
└── README.md
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 复制配置
cp config.yaml.example config.yaml
# 编辑 config.yaml 填入你的 MiMo API Key

# 运行单次报告生成
python main.py

# 启动定时任务（每天早8点）
python scheduler.py
```

## 输出示例

```bash
$ python main.py

🤖 Mimo-News-Agent 启动
📅 2026-05-12

[1/4] 📰 Fetcher Agent 正在抓取资讯...
       └─ 获取 47 条原始资讯，去重后 31 条

[2/4] 🔍 Filter Agent 正在筛选...
       └─ 质量评估通过 12 条，进入下一阶段

[3/4] 🧠 Analyzer Agent 正在分析...
       └─ 完成情感分析、热度预测、关联挖掘

[4/4] ✍️ Writer Agent 正在撰写...
       └─ 生成 Markdown 报告

✅ 报告已保存至 output/AI日报_20260512.md
📊 耗时: 23.7 秒
```

## API 调用策略

```python
# 不同 Agent 调用不同模型
FETCHER_MODEL = "MiMo-V2.5-Lite"      # 快速处理，高并发
FILTER_MODEL = "MiMo-V2.5-Pro"        # 精准筛选
ANALYZER_MODEL = "MiMo-V2.5-Pro"     # 深度推理
WRITER_MODEL = "MiMo-V2.5-Pro"       # 高质量输出
```

## 扩展指南

### 添加新的数据源

在 `tools/search.py` 中添加新的搜索函数：

```python
def search_techcrunch(query: str) -> List[dict]:
    # 实现爬虫逻辑
    ...
```

### 自定义分析维度

在 `core/models.py` 中扩展 `AnalysisResult`：

```python
class AnalysisResult(BaseModel):
    sentiment: float
    heat_score: float
    relevance: float
    novelty: float      # 新增：创新度评估
    controversy: float  # 新增：争议性评估
```

## 许可证

MIT

## 作者

lobster_assistant 🦞