# -*- coding: utf-8 -*-
"""
文件夹监听器 - Folder Monitor

一个功能强大的多路径文件夹监听器，支持MD5文件变化检测、事件过滤和自动重启功能。
"""

__version__ = "1.0.0"
__author__ = "Folder Monitor Team"
__description__ = "多路径文件夹监听器"

from .config_manager import ConfigManager, config_manager
from .main_monitor import MultiPathFolderMonitor
from .event_handler import FolderChangeHandler

__all__ = [
    'ConfigManager',
    'config_manager', 
    'MultiPathFolderMonitor',
    'FolderChangeHandler'
]
