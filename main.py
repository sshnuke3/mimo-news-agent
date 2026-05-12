"""
main.py - Mimo-News-Agent 主入口
"""
import os
import sys
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.mimo_client import MimoClient
from agents.orchestrator import Orchestrator


def main():
    print("🤖 Mimo-News-Agent 启动中...\n")
    
    # 加载配置
    api_key = os.getenv("MIMO_API_KEY")
    if not api_key:
        print("❌ 错误：未设置 MIMO_API_KEY 环境变量")
        print("\n请按以下步骤设置：")
        print("1. 复制 .env.example 为 .env")
        print("2. 在 .env 中填入你的小米 MiMo API Key")
        print("3. 运行: source .env && python main.py")
        print("\n或者直接设置环境变量：")
        print("   export MIMO_API_KEY='你的API Key'")
        print("   python main.py")
        sys.exit(1)
    
    # 初始化客户端和协调者
    client = MimoClient(api_key=api_key)
    orchestrator = Orchestrator(client)
    
    # 运行每日报告
    date = datetime.now().strftime("%Y-%m-%d")
    report = orchestrator.run_daily(date)
    
    print("\n📋 报告预览：")
    print("-" * 40)
    print(report.overview[:200] + "...")
    print("-" * 40)


if __name__ == "__main__":
    main()