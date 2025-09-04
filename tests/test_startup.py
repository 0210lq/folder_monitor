# -*- coding: utf-8 -*-
"""
启动测试脚本 - 验证程序是否能正常初始化
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def test_imports():
    """测试模块导入"""
    print("🔍 测试模块导入...")
    
    try:
        from src.config_manager import config_manager
        print("✅ 配置管理器导入成功")
        
        from src.http_dispatcher import HttpDispatcher
        print("✅ HTTP分发器导入成功")
        
        from src.main_monitor import MultiPathFolderMonitor
        print("✅ 主监听器导入成功")
        
        return True
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        return False

def test_config_loading():
    """测试配置加载"""
    print("\n🔍 测试配置加载...")
    
    try:
        from src.config_manager import config_manager
        
        # 测试配置加载
        if config_manager.config_data:
            print("✅ 配置文件加载成功")
            print(f"   监听文件夹数量: {len(config_manager.get_monitor_folders())}")
            print(f"   HTTP配置: {config_manager.get_http_config()}")
            return True
        else:
            print("❌ 配置文件未加载")
            return False
            
    except Exception as e:
        print(f"❌ 配置加载失败: {e}")
        return False

def test_monitor_creation():
    """测试监听器创建"""
    print("\n🔍 测试监听器创建...")
    
    try:
        from src.config_manager import config_manager
        from src.main_monitor import MultiPathFolderMonitor
        
        # 获取HTTP配置
        http_config = config_manager.get_http_config()
        
        # 创建监听器（不启动）
        monitor = MultiPathFolderMonitor(http_config=http_config)
        print("✅ 监听器创建成功")
        
        # 检查属性
        if hasattr(monitor, 'logger'):
            print("✅ logger属性存在")
        else:
            print("❌ logger属性不存在")
            
        if hasattr(monitor, 'http_dispatcher'):
            print("✅ http_dispatcher属性存在")
        else:
            print("❌ http_dispatcher属性不存在")
            
        return True
        
    except Exception as e:
        print(f"❌ 监听器创建失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 启动测试开始")
    print("=" * 50)
    
    tests = [
        ("模块导入", test_imports),
        ("配置加载", test_config_loading),
        ("监听器创建", test_monitor_creation),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} 测试通过")
            else:
                print(f"❌ {test_name} 测试失败")
        except Exception as e:
            print(f"❌ {test_name} 测试异常: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 测试结果: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有测试通过！程序应该能够正常启动")
        return 0
    else:
        print("⚠️  部分测试失败，请检查相关配置")
        return 1

if __name__ == "__main__":
    exit(main())

