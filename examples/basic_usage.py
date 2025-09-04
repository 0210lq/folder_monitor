# -*- coding: utf-8 -*-
"""
基本使用示例 - 展示如何使用文件夹监听器
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.main_monitor import MultiPathFolderMonitor
from examples.custom_logic_example import example_custom_logic, advanced_custom_logic


def basic_monitor_example():
    """基本监听器使用示例"""
    print("🚀 启动基本监听器示例...")
    
    try:
        # 创建监听器实例，不传入自定义逻辑
        monitor = MultiPathFolderMonitor()
        
        # 启动监听
        monitor.run()
        
    except KeyboardInterrupt:
        print("\n🛑 用户停止监听")
    except Exception as e:
        print(f"❌ 监听器运行出错: {e}")


def custom_logic_monitor_example():
    """使用自定义逻辑的监听器示例"""
    print("🚀 启动自定义逻辑监听器示例...")
    
    try:
        # 创建监听器实例，传入自定义逻辑回调函数
        monitor = MultiPathFolderMonitor(custom_logic_callback=example_custom_logic)
        
        # 启动监听
        monitor.run()
        
    except KeyboardInterrupt:
        print("\n🛑 用户停止监听")
    except Exception as e:
        print(f"❌ 监听器运行出错: {e}")


def advanced_monitor_example():
    """高级监听器使用示例"""
    print("🚀 启动高级监听器示例...")
    
    try:
        # 创建监听器实例，传入高级自定义逻辑
        monitor = MultiPathFolderMonitor(custom_logic_callback=advanced_custom_logic)
        
        # 启动监听
        monitor.run()
        
    except KeyboardInterrupt:
        print("\n🛑 用户停止监听")
    except Exception as e:
        print(f"❌ 监听器运行出错: {e}")


def monitor_with_lambda():
    """使用Lambda函数的监听器示例"""
    print("🚀 启动Lambda函数监听器示例...")
    
    # 定义Lambda函数作为自定义逻辑
    lambda_logic = lambda event: print(f"🔍 Lambda函数检测到文件变化: {event.src_path}")
    
    try:
        # 创建监听器实例，传入Lambda函数
        monitor = MultiPathFolderMonitor(custom_logic_callback=lambda_logic)
        
        # 启动监听
        monitor.run()
        
    except KeyboardInterrupt:
        print("\n🛑 用户停止监听")
    except Exception as e:
        print(f"❌ 监听器运行出错: {e}")


def main():
    """主函数 - 选择运行不同的示例"""
    print("=== 文件夹监听器使用示例 ===\n")
    print("请选择要运行的示例:")
    print("1. 基本监听器 (无自定义逻辑)")
    print("2. 自定义逻辑监听器 (使用示例函数)")
    print("3. 高级监听器 (使用高级示例函数)")
    print("4. Lambda函数监听器 (使用Lambda函数)")
    print("5. 退出")
    
    while True:
        try:
            choice = input("\n请输入选择 (1-5): ").strip()
            
            if choice == '1':
                basic_monitor_example()
                break
            elif choice == '2':
                custom_logic_monitor_example()
                break
            elif choice == '3':
                advanced_monitor_example()
                break
            elif choice == '4':
                monitor_with_lambda()
                break
            elif choice == '5':
                print("👋 再见!")
                break
            else:
                print("❌ 无效选择，请输入1-5之间的数字")
                
        except KeyboardInterrupt:
            print("\n👋 再见!")
            break
        except Exception as e:
            print(f"❌ 发生错误: {e}")


if __name__ == "__main__":
    main()
