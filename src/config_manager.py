# -*- coding: utf-8 -*-
"""
配置管理器 - 负责读取和管理YAML配置文件
"""

import os
import yaml
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional


class ConfigManager:
    """配置管理器类"""
    
    def __init__(self, config_file: str = None):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径，如果为None则使用默认路径
        """
        if config_file is None:
            # 尝试多个可能的配置文件路径
            possible_paths = [
                Path("config/monitor_config.yaml"),  # 当前工作目录
                Path(__file__).parent.parent / "config" / "monitor_config.yaml",  # 相对于源码
                Path.cwd() / "config" / "monitor_config.yaml",  # 当前工作目录
            ]
            
            # 找到第一个存在的配置文件
            for path in possible_paths:
                if path.exists():
                    config_file = path
                    break
            else:
                # 如果都找不到，使用默认路径
                config_file = Path("config/monitor_config.yaml")
        
        self.config_file = Path(config_file)
        self.config_data = {}
        self.file_md5_cache = {}  # 文件MD5缓存
        self.load_config()
    
    def load_config(self) -> bool:
        """
        加载配置文件
        
        Returns:
            bool: 是否成功加载配置
        """
        try:
            if not self.config_file.exists():
                print(f"配置文件不存在: {self.config_file}")
                return False
            
            with open(self.config_file, 'r', encoding='utf-8') as f:
                try:
                    self.config_data = yaml.safe_load(f)
                except yaml.YAMLError as e:
                    print(f"❌ YAML配置文件格式错误: {e}")
                    print(f"请检查配置文件 {self.config_file} 的语法")
                    return False
            
            # 验证配置数据结构
            if not isinstance(self.config_data, dict):
                print("❌ 配置文件格式错误：根节点必须是字典")
                return False
            
            print(f"✅ 配置文件加载成功: {self.config_file}")
            return True
            
        except UnicodeDecodeError as e:
            print(f"❌ 配置文件编码错误: {e}")
            print("请确保配置文件使用UTF-8编码")
            return False
        except PermissionError as e:
            print(f"❌ 配置文件权限错误: {e}")
            print("请检查文件读取权限")
            return False
        except Exception as e:
            print(f"❌ 配置文件加载失败: {e}")
            return False
    
    def reload_config(self) -> bool:
        """
        重新加载配置文件
        
        Returns:
            bool: 是否成功重新加载
        """
        return self.load_config()
    
    def get_monitor_folders(self) -> List[Dict[str, Any]]:
        """
        获取所有启用的监听文件夹
        
        Returns:
            List[Dict]: 监听文件夹列表
        """
        folders = self.config_data.get('monitor', {}).get('folders', [])
        return [folder for folder in folders if folder.get('enabled', True)]
    
    def get_monitor_settings(self) -> Dict[str, Any]:
        """
        获取监听设置
        
        Returns:
            Dict: 监听设置
        """
        return self.config_data.get('monitor', {}).get('settings', {})
    
    def get_event_config(self) -> Dict[str, Any]:
        """
        获取事件配置
        
        Returns:
            Dict: 事件配置
        """
        return self.config_data.get('events', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """
        获取日志配置
        
        Returns:
            Dict: 日志配置
        """
        return self.config_data.get('logging', {})
    
    def get_execution_config(self) -> Dict[str, Any]:
        """
        获取执行配置
        
        Returns:
            Dict: 执行配置
        """
        return self.config_data.get('execution', {})
    
    def get_http_config(self) -> Dict[str, Any]:
        """
        获取HTTP配置
        
        Returns:
            Dict: HTTP配置
        """
        return self.config_data.get('http', {})
    
    def get_folder_paths(self) -> List[str]:
        """
        获取所有启用的监听文件夹路径
        
        Returns:
            List[str]: 文件夹路径列表
        """
        folders = self.get_monitor_folders()
        return [folder['path'] for folder in folders]
    
    def get_folder_http_target(self, folder_path: str) -> str:
        """
        获取指定文件夹的HTTP目标URL
        
        Args:
            folder_path: 文件夹路径
            
        Returns:
            str: HTTP目标URL，如果没有配置则返回默认URL
        """
        folders = self.get_monitor_folders()
        for folder in folders:
            if folder['path'] == folder_path:
                # 如果文件夹配置了特定的http_target，使用它
                if 'http_target' in folder:
                    return folder['http_target']
                break
        
        # 否则使用默认的base_url
        http_config = self.get_http_config()
        return http_config.get('base_url', 'http://127.0.0.1:5001')
    
    def is_file_type_watched(self, file_path: str) -> bool:
        """
        检查文件类型是否被监听
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 是否被监听
        """
        settings = self.get_monitor_settings()
        if not settings.get('enable_file_filter', False):
            return True
        
        file_ext = Path(file_path).suffix.lower()
        watched_extensions = settings.get('watched_extensions', [])
        return file_ext in watched_extensions
    
    def is_folder_ignored(self, folder_path: str) -> bool:
        """
        检查文件夹是否被忽略
        
        Args:
            folder_path: 文件夹路径
            
        Returns:
            bool: 是否被忽略
        """
        settings = self.get_monitor_settings()
        ignored_folders = settings.get('ignored_folders', [])
        
        folder_name = Path(folder_path).name
        return folder_name in ignored_folders
    
    def should_listen_event_type(self, event_type: str) -> bool:
        """
        检查是否应该监听指定的事件类型
        
        Args:
            event_type: 事件类型
            
        Returns:
            bool: 是否应该监听
        """
        event_config = self.get_event_config()
        listen_types = event_config.get('listen_types', [])
        return event_type in listen_types
    
    def get_file_md5(self, file_path: str) -> Optional[str]:
        """
        获取文件的MD5值
        
        Args:
            file_path: 文件路径
            
        Returns:
            Optional[str]: 文件的MD5值，如果文件不存在则返回None
        """
        try:
            if not os.path.exists(file_path) or not os.access(file_path, os.R_OK):
                return None
            
            with open(file_path, 'rb') as f:
                md5_hash = hashlib.md5()
                # 分块读取大文件
                for chunk in iter(lambda: f.read(4096), b""):
                    md5_hash.update(chunk)
                return md5_hash.hexdigest()
                
        except Exception as e:
            print(f"计算文件MD5失败 {file_path}: {e}")
            return None
    
    def has_file_changed(self, file_path: str) -> bool:
        """
        检查文件是否发生变化（通过MD5比较）
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 文件是否发生变化
        """
        event_config = self.get_event_config()
        if not event_config.get('check_md5', False):
            # 如果不检查MD5，基于文件存在性和基本属性判断
            if not os.path.exists(file_path):
                return False
            # 对于新文件或修改事件，认为发生了变化
            return True
        
        current_md5 = self.get_file_md5(file_path)
        if current_md5 is None:
            return False  # 文件不存在
        
        previous_md5 = self.file_md5_cache.get(file_path)
        
        if previous_md5 is None:
            # 首次检查，记录MD5
            self.file_md5_cache[file_path] = current_md5
            return True
        
        if current_md5 != previous_md5:
            # MD5发生变化，更新缓存
            self.file_md5_cache[file_path] = current_md5
            return True
        
        return False
    
    def update_file_md5_cache(self, file_path: str):
        """
        更新文件的MD5缓存
        
        Args:
            file_path: 文件路径
        """
        current_md5 = self.get_file_md5(file_path)
        if current_md5:
            self.file_md5_cache[file_path] = current_md5
    
    def clear_md5_cache(self):
        """清空MD5缓存"""
        self.file_md5_cache.clear()
    
    def validate_config(self) -> bool:
        """
        验证配置文件的完整性
        
        Returns:
            bool: 配置是否有效
        """
        try:
            # 检查必需的配置项
            required_sections = ['monitor', 'events', 'logging', 'execution', 'http']
            for section in required_sections:
                if section not in self.config_data:
                    print(f"❌ 配置文件缺少必需的配置节: {section}")
                    return False
            
            # 检查监听文件夹配置
            folders = self.get_monitor_folders()
            if not folders:
                print("❌ 没有配置启用的监听文件夹")
                return False
            
            # 检查文件夹路径是否存在
            missing_folders = []
            for folder in folders:
                path = folder.get('path')
                if not path:
                    print("❌ 监听文件夹配置缺少路径")
                    return False
                
                if not os.path.exists(path):
                    missing_folders.append(path)
                    print(f"⚠️  监听文件夹不存在: {path}")
            
            # 如果有文件夹不存在，阻止启动
            if missing_folders:
                print("❌ 存在不存在的监听文件夹，程序无法启动")
                print("请检查以下路径:")
                for folder in missing_folders:
                    print(f"  - {folder}")
                return False
            
            print("✅ 配置文件验证通过")
            return True
            
        except Exception as e:
            print(f"❌ 配置文件验证失败: {e}")
            return False
    
    def print_config_summary(self):
        """打印配置摘要"""
        print("\n=== 配置摘要 ===")
        
        # 监听文件夹
        folders = self.get_monitor_folders()
        print(f"📁 监听文件夹数量: {len(folders)}")
        for folder in folders:
            status = "✅" if folder.get('enabled', True) else "❌"
            folder_info = f"  {status} {folder['name']}: {folder['path']}"
            
            # 显示HTTP目标URL（如果配置了）
            if 'http_target' in folder:
                folder_info += f" → {folder['http_target']}"
            
            print(folder_info)
        
        # 监听设置
        settings = self.get_monitor_settings()
        print(f"\n⚙️  监听设置:")
        print(f"  子文件夹监听: {'是' if settings.get('listen_subfolders') else '否'}")
        print(f"  监听间隔: {settings.get('monitor_interval')}秒")
        print(f"  事件延迟: {settings.get('event_delay')}秒")
        print(f"  停止时间: {settings.get('stop_after_event')}秒")
        
        # 事件配置
        event_config = self.get_event_config()
        print(f"\n📋 事件配置:")
        print(f"  监听事件: {', '.join(event_config.get('listen_types', []))}")
        print(f"  忽略事件: {', '.join(event_config.get('ignore_types', []))}")
        print(f"  MD5检查: {'是' if event_config.get('check_md5') else '否'}")
        
        # HTTP配置
        http_config = self.get_http_config()
        print(f"\n🌐 HTTP配置:")
        print(f"  启用状态: {'是' if http_config.get('enabled') else '否'}")
        print(f"  目标服务器: {http_config.get('base_url', '未配置')}")
        print(f"  超时设置: {http_config.get('timeout', 5)}秒")
        print(f"  文件过滤: {'是' if http_config.get('enable_file_filter') else '否'}")
        print(f"  事件过滤: {'是' if http_config.get('enable_event_filter') else '否'}")
        
        print("=" * 30)


# 全局配置管理器实例
config_manager = ConfigManager()


if __name__ == "__main__":
    # 测试配置管理器
    config_manager.print_config_summary()
    config_manager.validate_config()
