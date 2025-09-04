# -*- coding: utf-8 -*-
"""
事件处理器 - 处理文件系统事件
"""

from watchdog.events import FileSystemEventHandler


class FolderChangeHandler(FileSystemEventHandler):
    """自定义文件系统事件处理器"""
    
    def __init__(self, monitor):
        """
        初始化事件处理器
        
        Args:
            monitor: 监听器实例
        """
        self.monitor = monitor
    
    def on_modified(self, event):
        """文件/文件夹被修改时触发"""
        # 统一处理所有事件，让监听器决定是否处理
        self.monitor.on_folder_change(event)
    
    def on_created(self, event):
        """文件/文件夹被创建时触发"""
        self.monitor.on_folder_change(event)
    
    def on_deleted(self, event):
        """文件/文件夹被删除时触发"""
        # 删除事件也应该被处理，让监听器决定是否忽略
        self.monitor.on_folder_change(event)
    
    def on_moved(self, event):
        """文件/文件夹被移动时触发"""
        # 移动事件也应该被处理，让监听器决定是否忽略
        self.monitor.on_folder_change(event)
