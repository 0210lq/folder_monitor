#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件夹监听器启动脚本 - 简化版本
"""

import sys
from pathlib import Path

def main():
    """主启动函数"""
    print("🚀 启动文件夹监听器...")
    
    # 检查Python版本
    if sys.version_info < (3, 6):
        print("❌ 需要Python 3.6或更高版本")
        return 1
    
    # 添加项目根目录到Python路径
    project_root = Path(__file__).parent
    sys.path.insert(0, str(project_root))
    
    # 启动监听器
    try:
        from src.main_monitor import main as start_monitor
        return start_monitor()
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        return 1

if __name__ == "__main__":
    exit(main())
