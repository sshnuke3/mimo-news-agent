"""
agents/base.py - Agent 基类
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from datetime import datetime
import json

from core.mimo_client import MimoClient
from core.models import AgentConfig


class BaseAgent(ABC):
    """所有 Agent 的基类"""
    
    def __init__(
        self,
        name: str,
        role: str,
        rules: List[str],
        client: MimoClient,
        model: str = "MiMo-V2.5-Pro",
        temperature: float = 0.7
    ):
        self.name = name
        self.role = role
        self.rules = rules
        self.client = client
        self.model = model
        self.temperature = temperature
        
        # 运行时统计
        self.call_count = 0
        self.total_tokens = 0
        self.errors = 0
    
    def build_prompt(self, task: str, context: Optional[Dict[str, Any]] = None) -> str:
        """构建提示词"""
        system_prompt = self.client.build_system_prompt(self.role, self.rules)
        
        user_prompt = f"【任务】\n{task}\n"
        
        if context:
            user_prompt += "\n【上下文】\n"
            for key, value in context.items():
                user_prompt += f"- {key}: {value}\n"
        
        return f"{system_prompt}\n\n{user_prompt}"
    
    def run(self, task: str, context: Optional[Dict[str, Any]] = None) -> str:
        """运行 Agent"""
        self.call_count += 1
        
        prompt = self.build_prompt(task, context)
        
        try:
            result = self.client.chat(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=self.temperature,
                max_tokens=3000
            )
            self.total_tokens += self.client.estimate_tokens(prompt + result)
            return result
        except Exception as e:
            self.errors += 1
            return f"[{self.name} 错误] {str(e)}"
    
    def run_batch(self, tasks: List[str], context: Optional[Dict[str, Any]] = None) -> List[str]:
        """批量运行"""
        return [self.run(task, context) for task in tasks]
    
    def get_stats(self) -> Dict[str, Any]:
        """获取运行统计"""
        return {
            "name": self.name,
            "calls": self.call_count,
            "tokens_estimate": self.total_tokens,
            "errors": self.errors,
            "success_rate": (self.call_count - self.errors) / max(self.call_count, 1)
        }
    
    def log(self, message: str, level: str = "INFO"):
        """日志输出"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] [{level}] {self.name}: {message}")