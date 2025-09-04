# -*- coding: utf-8 -*-
"""
HTTP功能测试脚本 - 验证HTTP分发器的基本功能
"""

import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def test_http_dispatcher():
    """测试HTTP分发器基本功能"""
    print("🔍 测试HTTP分发器...")
    
    try:
        from src.http_dispatcher import HttpDispatcher
        
        # 创建HTTP分发器
        dispatcher = HttpDispatcher(
            base_url="http://127.0.0.1:5001",
            timeout=5
        )
        
        print("✅ HTTP分发器创建成功")
        print(f"   基础URL: {dispatcher.base_url}")
        print(f"   超时设置: {dispatcher.timeout}秒")
        
        # 测试统计信息
        stats = dispatcher.get_stats()
        print(f"   初始统计: {stats}")
        
        return True
        
    except Exception as e:
        print(f"❌ HTTP分发器测试失败: {e}")
        return False

def test_dispatch_function():
    """测试dispatch函数"""
    print("\n🔍 测试dispatch函数...")
    
    try:
        from src.http_dispatcher import dispatch
        
        # 测试dispatch函数
        test_file = "test_file.csv"
        result = dispatch(test_file, "http://127.0.0.1:5001", 5)
        
        print(f"✅ dispatch函数测试完成，结果: {result}")
        return True
        
    except Exception as e:
        print(f"❌ dispatch函数测试失败: {e}")
        return False

def test_imports():
    """测试模块导入"""
    print("\n🔍 测试模块导入...")
    
    try:
        import requests
        print("✅ requests模块导入成功")
        
        from src.http_dispatcher import HttpDispatcher
        print("✅ HttpDispatcher类导入成功")
        
        from src.http_dispatcher import dispatch
        print("✅ dispatch函数导入成功")
        
        return True
        
    except ImportError as e:
        print(f"❌ 模块导入失败: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 HTTP功能测试开始")
    print("=" * 50)
    
    tests = [
        ("模块导入", test_imports),
        ("HTTP分发器", test_http_dispatcher),
        ("dispatch函数", test_dispatch_function),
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
        print("🎉 所有HTTP功能测试通过！")
        return 0
    else:
        print("⚠️  部分测试失败，请检查相关配置")
        return 1

if __name__ == "__main__":
    exit(main())

