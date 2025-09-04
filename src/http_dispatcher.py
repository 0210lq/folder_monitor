# -*- coding: utf-8 -*-
"""
HTTP请求处理器 - 向本地服务器发送文件变化通知
"""

import requests
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import time


class HttpDispatcher:
    """HTTP请求分发器"""
    
    def __init__(self, base_url: str = "http://127.0.0.1:5001", timeout: int = 5):
        """
        初始化HTTP分发器
        
        Args:
            base_url: 目标服务器基础URL
            timeout: 请求超时时间（秒）
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.logger = logging.getLogger(__name__)
        
        # 请求统计
        self.request_count = 0
        self.success_count = 0
        self.failure_count = 0
        self.last_request_time = None
    
    def dispatch_csv(self, file_path: str, endpoint: str = "") -> bool:
        """
        向CSV端点发送文件路径
        
        Args:
            file_path: 文件路径
            endpoint: API端点（可选，如果base_url已包含完整路径则留空）
            
        Returns:
            bool: 请求是否成功
        """
        # 如果base_url已经包含完整路径，则不添加endpoint
        if endpoint:
            url = f"{self.base_url}{endpoint}"
        else:
            url = self.base_url
        payload = {'file': str(file_path)}
        
        try:
            self.logger.info(f"📤 发送HTTP请求到: {url}")
            self.logger.info(f"📁 文件路径: {file_path}")
            
            response = requests.post(
                url,
                json=payload,
                timeout=self.timeout
            )
            
            # 更新统计信息
            self.request_count += 1
            self.last_request_time = time.time()
            
            if response.status_code == 200:
                self.success_count += 1
                self.logger.info(f"✅ HTTP请求成功: {response.status_code}")
                self.logger.debug(f"响应内容: {response.text}")
                return True
            else:
                self.failure_count += 1
                self.logger.warning(f"⚠️  HTTP请求失败: {response.status_code}")
                self.logger.warning(f"响应内容: {response.text}")
                return False
                
        except requests.exceptions.Timeout:
            self.failure_count += 1
            self.logger.error(f"❌ HTTP请求超时: {url}")
            return False
            
        except requests.exceptions.ConnectionError:
            self.failure_count += 1
            self.logger.error(f"❌ 连接失败: {url}")
            self.logger.error("请检查目标服务器是否正在运行")
            return False
            
        except requests.exceptions.RequestException as e:
            self.failure_count += 1
            self.logger.error(f"❌ HTTP请求异常: {e}")
            return False
            
        except Exception as e:
            self.failure_count += 1
            self.logger.error(f"❌ 未知错误: {e}")
            return False
    
    def dispatch_file_event(self, file_path: str, event_type: str = "modified") -> bool:
        """
        发送文件事件通知
        
        Args:
            file_path: 文件路径
            event_type: 事件类型 (created, modified, deleted, moved)
            
        Returns:
            bool: 请求是否成功
        """
        url = f"{self.base_url}/file-event"
        payload = {
            'file': str(file_path),
            'event_type': event_type,
            'timestamp': time.time()
        }
        
        try:
            self.logger.info(f"📤 发送文件事件通知: {event_type}")
            self.logger.info(f"📁 文件路径: {file_path}")
            
            response = requests.post(
                url,
                json=payload,
                timeout=self.timeout
            )
            
            self.request_count += 1
            self.last_request_time = time.time()
            
            if response.status_code == 200:
                self.success_count += 1
                self.logger.info(f"✅ 事件通知发送成功: {response.status_code}")
                return True
            else:
                self.failure_count += 1
                self.logger.warning(f"⚠️  事件通知发送失败: {response.status_code}")
                return False
                
        except Exception as e:
            self.failure_count += 1
            self.logger.error(f"❌ 事件通知发送异常: {e}")
            return False
    
    def test_connection(self) -> bool:
        """
        测试与目标服务器的连接
        
        Returns:
            bool: 连接是否成功
        """
        try:
            response = requests.get(
                f"{self.base_url}/health",
                timeout=self.timeout
            )
            if response.status_code == 200:
                self.logger.info(f"✅ 服务器连接测试成功: {self.base_url}")
                return True
            else:
                self.logger.warning(f"⚠️  服务器响应异常: {response.status_code}")
                return False
        except Exception as e:
            self.logger.error(f"❌ 服务器连接测试失败: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取请求统计信息
        
        Returns:
            Dict: 统计信息
        """
        success_rate = 0
        if self.request_count > 0:
            success_rate = (self.success_count / self.request_count) * 100
        
        return {
            'total_requests': self.request_count,
            'successful_requests': self.success_count,
            'failed_requests': self.failure_count,
            'success_rate': round(success_rate, 2),
            'last_request_time': self.last_request_time,
            'base_url': self.base_url,
            'timeout': self.timeout
        }
    
    def print_stats(self):
        """打印统计信息"""
        stats = self.get_stats()
        print("\n=== HTTP请求统计 ===")
        print(f"📊 总请求数: {stats['total_requests']}")
        print(f"✅ 成功请求: {stats['successful_requests']}")
        print(f"❌ 失败请求: {stats['failed_requests']}")
        print(f"📈 成功率: {stats['success_rate']}%")
        print(f"🌐 目标服务器: {stats['base_url']}")
        print(f"⏱️  超时设置: {stats['timeout']}秒")
        if stats['last_request_time']:
            print(f"🕐 最后请求: {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stats['last_request_time']))}")
        print("=" * 30)


# 便捷函数
def dispatch(path: str, base_url: str = "http://127.0.0.1:5001", timeout: int = 5) -> bool:
    """
    便捷函数：向本地服务器发送CSV文件路径
    
    Args:
        path: 文件路径
        base_url: 目标服务器URL
        timeout: 请求超时时间
        
    Returns:
        bool: 请求是否成功
    """
    dispatcher = HttpDispatcher(base_url, timeout)
    return dispatcher.dispatch_csv(str(path))


if __name__ == "__main__":
    # 测试HTTP分发器
    import logging
    logging.basicConfig(level=logging.INFO)
    
    dispatcher = HttpDispatcher()
    
    # 测试连接
    if dispatcher.test_connection():
        # 测试发送请求
        test_file = Path("test.csv")
        success = dispatcher.dispatch_csv(str(test_file))
        print(f"测试请求结果: {'成功' if success else '失败'}")
    
    # 显示统计信息
    dispatcher.print_stats()
