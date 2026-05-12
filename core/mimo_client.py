"""
core/mimo_client.py - 小米 MiMo API 客户端
"""
import os
import json
import time
import requests
from typing import List, Dict, Optional, Any
from functools import wraps


def retry_on_failure(max_retries: int = 3, delay: float = 1.0):
    """失败重试装饰器"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for i in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if i == max_retries - 1:
                        raise
                    time.sleep(delay * (i + 1))
            return None
        return wrapper
    return decorator


class MimoClient:
    """小米 MiMo API 客户端"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.mimimo.com/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    @retry_on_failure(max_retries=3, delay=1.0)
    def chat(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """
        通用聊天接口
        
        Args:
            model: 模型名称
            messages: 消息列表 [{"role": "user", "content": "..."}]
            temperature: 温度参数
            max_tokens: 最大 token 数
        
        Returns:
            模型生成的文本
        """
        url = f"{self.base_url}/chat/completions"
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            **kwargs
        }
        
        response = requests.post(url, headers=self.headers, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        
        if "choices" not in result or not result["choices"]:
            return "API 返回格式异常"
        
        return result["choices"][0]["message"]["content"].strip()
    
    @retry_on_failure(max_retries=3, delay=1.0)
    def batch_chat(self, model: str, prompts: List[str], **kwargs) -> List[str]:
        """
        批量处理（串行）
        
        Args:
            model: 模型名称
            prompts: 提示词列表
        
        Returns:
            生成的文本列表
        """
        results = []
        for prompt in prompts:
            try:
                response = self.chat(model, [{"role": "user", "content": prompt}], **kwargs)
                results.append(response)
            except Exception as e:
                results.append(f"[错误] {str(e)}")
        return results
    
    def build_system_prompt(self, role: str, rules: List[str]) -> str:
        """构建系统提示词"""
        prompt_parts = [
            f"你是 {role}，专门负责以下工作：",
            ""
        ]
        for i, rule in enumerate(rules, 1):
            prompt_parts.append(f"{i}. {rule}")
        prompt_parts.extend([
            "",
            "请按照上述要求严格工作，输出专业、准确的结果。"
        ])
        return "\n".join(prompt_parts)
    
    def estimate_tokens(self, text: str) -> int:
        """粗略估算 token 数（中文约每字2token，英文约每词1.3token）"""
        chinese_chars = sum(1 for c in text if '\u4e00' <= c <= '\u9fff')
        other_chars = len(text) - chinese_chars
        return int(chinese_chars * 2 + other_chars / 1.3)


class ModelRouter:
    """模型路由器 - 根据任务类型选择模型"""
    
    MODELS = {
        "fast": "MiMo-V2.5-Lite",
        "balanced": "MiMo-V2.5",
        "pro": "MiMo-V2.5-Pro",
        "max": "MiMo-V2.5-Max"
    }
    
    def __init__(self, client: MimoClient):
        self.client = client
    
    def route(self, task_type: str) -> str:
        """根据任务类型返回模型"""
        return self.MODELS.get(task_type, self.MODELS["balanced"])
    
    def get_model_for_agent(self, agent_name: str) -> str:
        """根据 Agent 类型返回模型"""
        routes = {
            "fetcher": "fast",
            "filter": "balanced", 
            "analyzer": "pro",
            "writer": "pro",
            "orchestrator": "pro"
        }
        return self.route(routes.get(agent_name, "balanced"))