"""
Xiaomi MiMo API Client
Supports OpenAI-compatible API format
"""
import os
import json
from typing import Optional
from openai import OpenAI


class MiMoClient:
    """Client for Xiaomi MiMo API"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "mimo-v2.5-pro",
        max_tokens: int = 4096,
        temperature: float = 0.7,
        timeout: int = 60,
    ):
        self.api_key = api_key or os.getenv("MIMO_API_KEY") or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or os.getenv("MIMO_BASE_URL") or os.getenv("OPENAI_BASE_URL") or "https://api.mimoapi.com/v1"
        self.model = model or os.getenv("MIMO_MODEL") or "mimo-v2.5-pro"
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.timeout = timeout

        if not self.api_key:
            raise ValueError("API key is required. Set MIMO_API_KEY or OPENAI_API_KEY environment variable.")

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout,
        )

    def chat(
        self,
        messages: list[dict],
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs,
    ) -> str:
        """
        Send a chat request to MiMo model.

        Args:
            messages: List of message dicts with 'role' and 'content'
            system_prompt: Optional system prompt to prepend
            max_tokens: Override max tokens
            temperature: Override temperature

        Returns:
            Response content as string
        """
        if system_prompt:
            full_messages = [{"role": "system", "content": system_prompt}] + messages
        else:
            full_messages = messages

        response = self.client.chat.completions.create(
            model=self.model,
            messages=full_messages,
            max_tokens=max_tokens or self.max_tokens,
            temperature=temperature if temperature is not None else self.temperature,
            **kwargs,
        )

        return response.choices[0].message.content

    def analyze(self, content: str, task: str = "general") -> str:
        """
        Analyze content with the model.

        Args:
            content: Content to analyze
            task: Type of analysis task

        Returns:
            Analysis result
        """
        prompts = {
            "news_summary": f"""你是一个专业的新闻分析助手。请对以下新闻内容进行深度分析，包括：
1. 新闻要点总结（3-5个核心点）
2. 关键人物和事件
3. 行业影响分析
4. 可能的未来发展趋势
5. 独立观点评述

新闻内容：
{content}

请用结构化的方式输出分析结果。""",

            "sentiment": f"""你是一个情感分析专家。请分析以下内容的情感倾向和情绪强度。

分析维度：
1. 整体情感（正面/负面/中性）
2. 情感强度（1-10分）
3. 主要情感关键词
4. 可能的情感来源

内容：
{content}

请用JSON格式输出分析结果。""",

            "comparison": f"""你是一个对比分析专家。请对比分析以下两篇内容，找出异同点。

内容：
{content}

请从多个维度进行对比分析，包括观点、事实、数据、立场等。""",

            "general": f"""你是一个专业的新闻分析助手。请对以下内容进行深度分析和总结。

内容：
{content}

请包含：要点总结、关键洞察、潜在影响。""",
        }

        prompt = prompts.get(task, prompts["general"])
        return self.chat([{"role": "user", "content": prompt}])

    def batch_analyze(self, contents: list[str], task: str = "news_summary") -> list[dict]:
        """
        Analyze multiple pieces of content in batch.

        Args:
            contents: List of content strings
            task: Analysis task type

        Returns:
            List of analysis results
        """
        results = []
        for i, content in enumerate(contents):
            try:
                result = self.analyze(content, task)
                results.append({
                    "index": i,
                    "success": True,
                    "result": result,
                })
            except Exception as e:
                results.append({
                    "index": i,
                    "success": False,
                    "error": str(e),
                })
        return results

    def agent_reasoning(self, objective: str, context: str, max_steps: int = 5) -> dict:
        """
        Perform multi-step agent reasoning.

        Args:
            objective: The goal to achieve
            context: Background context and information
            max_steps: Maximum reasoning steps

        Returns:
            Reasoning trace and final conclusion
        """
        system_prompt = f"""你是一个专业的AI分析智能体。你的任务是帮助用户完成复杂的分析和决策。

工作流程：
1. 理解目标和背景
2. 分解问题为子问题
3. 逐步推理分析
4. 综合得出结论
5. 提供可执行的建议

当前任务：
目标：{objective}

背景信息：
{context}

请进行深度推理分析，输出你的思考过程和最终结论。"""

        messages = [{"role": "user", "content": f"请帮我分析：{objective}"}]

        reasoning = self.chat(
            messages,
            system_prompt=system_prompt,
            max_tokens=4096,
        )

        return {
            "objective": objective,
            "reasoning": reasoning,
            "steps": min(max_steps, 5),
        }
