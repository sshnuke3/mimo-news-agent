"""
scheduler.py - 定时任务调度器
"""
import os
import sys
from datetime import datetime
import time

# 简单的定时器实现（生产环境建议使用 APScheduler）
DAILY_HOUR = 8  # 每天早上8点运行


def should_run_today(last_run_file: str = ".last_run") -> bool:
    """检查今天是否需要运行"""
    if not os.path.exists(last_run_file):
        return True
    
    with open(last_run_file, "r") as f:
        last_run = f.read().strip()
    
    today = datetime.now().strftime("%Y-%m-%d")
    return last_run != today


def update_last_run(last_run_file: str = ".last_run"):
    """更新最后运行时间"""
    with open(last_run_file, "w") as f:
        f.write(datetime.now().strftime("%Y-%m-%d"))


def wait_until_target_hour():
    """等待到目标时间"""
    now = datetime.now()
    target = now.replace(hour=DAILY_HOUR, minute=0, second=0, microsecond=0)
    
    if now > target:
        # 已经过了目标时间，明天再运行
        return False
    
    seconds_until = (target - now).total_seconds()
    print(f"⏰ 定时任务：等待 {seconds_until:.0f} 秒，直到 {DAILY_HOUR}:00 运行")
    time.sleep(seconds_until)
    return True


def main():
    print(f"🕐 定时任务调度器启动 (每日 {DAILY_HOUR}:00 运行)")
    print("-" * 40)
    
    while True:
        if should_run_today():
            if wait_until_target_hour():
                # 运行任务
                os.system(f"{sys.executable} main.py")
                update_last_run()
        else:
            print(f"✅ 今日已运行，明日 {DAILY_HOUR}:00 再见")
        
        # 检查是否需要退出（每小时检查一次）
        time.sleep(3600)


if __name__ == "__main__":
    print("提示：按 Ctrl+C 退出调度器\n")
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 调度器已退出")
        sys.exit(0)