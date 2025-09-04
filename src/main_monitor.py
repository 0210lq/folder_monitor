# -*- coding: utf-8 -*-
"""
文件夹监听器主程序 - 支持多路径监听和MD5检查
"""

import time
import threading
from watchdog.observers import Observer
import os
import logging
from pathlib import Path
from .config_manager import config_manager
from .event_handler import FolderChangeHandler
from .http_dispatcher import HttpDispatcher


class MultiPathFolderMonitor:
    """多路径文件夹监听器"""
    
    def __init__(self, custom_logic_callback=None, http_config=None):
        """
        初始化监听器
        
        Args:
            custom_logic_callback: 自定义逻辑回调函数，接收event参数
            http_config: HTTP配置字典，包含base_url和timeout等
        """
        self.observers = []
        self.is_monitoring = False
        self.event_processor_thread = None
        self.pending_events = {}
        self.event_lock = threading.Lock()
        self.stop_after_event_timer = None
        self.restart_count = 0
        self.custom_logic_callback = custom_logic_callback
        
        # 先设置日志
        try:
            self.setup_logging()
        except Exception as e:
            print(f"❌ 日志设置失败: {e}")
            raise
        
        # 初始化HTTP分发器
        if http_config:
            self.http_dispatcher = HttpDispatcher(
                base_url=http_config.get('base_url', 'http://127.0.0.1:5001'),
                timeout=http_config.get('timeout', 5)
            )
            self.logger.info(f"🌐 HTTP分发器已初始化: {self.http_dispatcher.base_url}")
        else:
            self.http_dispatcher = None
        
        # 加载配置
        try:
            if not config_manager.validate_config():
                raise ValueError("配置文件验证失败")
        except Exception as e:
            print(f"❌ 配置加载失败: {e}")
            raise
    
    def setup_logging(self):
        """设置日志"""
        log_config = config_manager.get_logging_config()
        log_level = getattr(logging, log_config.get('level', 'INFO'))
        log_format = log_config.get('format', '%(asctime)s - %(levelname)s - %(message)s')
        log_file = log_config.get('file', 'monitor.log')
        
        # 创建日志目录（如果不存在）
        log_path = Path(log_file)
        log_dir = log_path.parent
        if log_dir != Path('.'):
            log_dir.mkdir(parents=True, exist_ok=True)
        
        logging.basicConfig(
            level=log_level,
            format=log_format,
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
    
    def should_process_event(self, event) -> bool:
        """
        判断是否应该处理该事件
        
        Args:
            event: 文件系统事件
            
        Returns:
            bool: 是否应该处理
        """
        if event.is_directory:
            return False
        
        # 检查事件类型
        event_type = event.event_type
        if not config_manager.should_listen_event_type(event_type):
            return False
        
        # 检查文件类型
        if not config_manager.is_file_type_watched(event.src_path):
            return False
        
        # 检查是否在忽略的文件夹中
        folder_path = str(Path(event.src_path).parent)
        if config_manager.is_folder_ignored(folder_path):
            return False
        
        # 检查文件MD5是否发生变化
        if not config_manager.has_file_changed(event.src_path):
            return False
        
        return True
    
    def delayed_event_processor(self):
        """延迟事件处理器 - 避免频繁触发"""
        settings = config_manager.get_monitor_settings()
        event_delay = settings.get('event_delay', 0.5)
        
        while self.is_monitoring:
            time.sleep(event_delay)
            
            with self.event_lock:
                # 使用更安全的方式处理事件
                if self.pending_events:
                    events_to_process = list(self.pending_events.values())
                    self.pending_events.clear()
                    
                    # 处理累积的事件
                    for event_info in events_to_process:
                        self.process_single_event(event_info)
    
    def process_single_event(self, event):
        """
        处理单个事件
        
        Args:
            event: 文件系统事件
        """
        self.logger.info(f"=== 检测到文件夹变化 ===")
        self.logger.info(f"变化类型: {event.event_type}")
        self.logger.info(f"影响路径: {event.src_path}")
        
        try:
            # 发送HTTP通知（如果启用）
            self.send_http_notification(event)
            
            # 执行自定义逻辑
            self.execute_custom_logic(event)
            
            # 更新文件MD5缓存
            config_manager.update_file_md5_cache(event.src_path)
            
            # 启动停止计时器
            self.start_stop_timer()
            
        except Exception as e:
            self.logger.error(f"处理事件失败: {e}")
    
    def send_http_notification(self, event):
        """
        发送HTTP通知
        
        Args:
            event: 文件系统事件
        """
        if not self.http_dispatcher:
            return
        
        try:
            file_path = event.src_path
            event_type = event.event_type
            
            # 检查是否应该发送HTTP通知
            if self.should_send_http_notification(event):
                self.logger.info("📤 发送HTTP通知...")
                
                # 获取文件所在文件夹的HTTP目标URL
                folder_path = str(Path(file_path).parent)
                target_url = config_manager.get_folder_http_target(folder_path)
                
                # 使用现有的HTTP分发器，临时修改base_url
                original_base_url = self.http_dispatcher.base_url
                self.http_dispatcher.base_url = target_url
                
                self.logger.info(f"🌐 使用目标URL: {target_url}")
                
                # 发送CSV端点通知
                success = self.http_dispatcher.dispatch_csv(file_path)
                if success:
                    self.logger.info("✅ HTTP通知发送成功")
                else:
                    self.logger.warning("⚠️  HTTP通知发送失败")
                
                # 发送文件事件通知（可选）
                if config_manager.get_http_config().get('send_event_notifications', False):
                    self.http_dispatcher.dispatch_file_event(file_path, event_type)
                
                # 恢复原始base_url
                self.http_dispatcher.base_url = original_base_url
            else:
                self.logger.debug("⏭️  跳过HTTP通知发送")
                
        except Exception as e:
            self.logger.error(f"❌ HTTP通知发送失败: {e}")
    
    def should_send_http_notification(self, event) -> bool:
        """
        判断是否应该发送HTTP通知
        
        Args:
            event: 文件系统事件
            
        Returns:
            bool: 是否应该发送通知
        """
        if not self.http_dispatcher:
            return False
        
        # 获取HTTP配置
        http_config = config_manager.get_http_config()
        
        # 检查是否启用HTTP通知
        if not http_config.get('enabled', False):
            return False
        
        # 检查文件类型过滤
        if http_config.get('enable_file_filter', False):
            file_ext = Path(event.src_path).suffix.lower()
            watched_extensions = http_config.get('watched_extensions', ['.csv', '.xlsx', '.xls'])
            if file_ext not in watched_extensions:
                return False
        
        # 检查事件类型过滤
        if http_config.get('enable_event_filter', False):
            allowed_events = http_config.get('allowed_events', ['created', 'modified'])
            if event.event_type not in allowed_events:
                return False
        
        # 去重逻辑：避免短时间内对同一文件发送多次通知
        if hasattr(self, '_recent_notifications'):
            current_time = time.time()
            file_path = event.src_path
            
            # 清理超过5秒的旧记录
            self._recent_notifications = {
                k: v for k, v in self._recent_notifications.items() 
                if current_time - v < 5.0
            }
            
            # 如果5秒内已经发送过通知，则跳过
            if file_path in self._recent_notifications:
                self.logger.debug(f"⏭️  跳过重复通知: {file_path} (5秒内已发送)")
                return False
            
            # 记录本次通知
            self._recent_notifications[file_path] = current_time
        else:
            # 初始化通知记录字典
            self._recent_notifications = {event.src_path: time.time()}
        
        return True
    
    def execute_custom_logic(self, event):
        """
        执行自定义逻辑
        
        Args:
            event: 文件系统事件
        """
        self.logger.info("正在执行自定义逻辑...")
        
        if self.custom_logic_callback:
            try:
                self.custom_logic_callback(event)
                self.logger.info("✅ 自定义逻辑执行完成")
            except Exception as e:
                self.logger.error(f"执行自定义逻辑失败: {e}")
        else:
            self.logger.info("⚠️  未设置自定义逻辑回调函数")
    
    def start_stop_timer(self):
        """启动停止计时器"""
        settings = config_manager.get_monitor_settings()
        stop_after_event = settings.get('stop_after_event', 30)
        
        # 如果设置为0，表示持续监听，不启动停止计时器
        if stop_after_event <= 0:
            self.logger.info("🔄 持续监听模式 - 不会自动停止")
            return
        
        if self.stop_after_event_timer:
            self.stop_after_event_timer.cancel()
        
        self.stop_after_event_timer = threading.Timer(
            stop_after_event, 
            self.stop_monitoring
        )
        self.stop_after_event_timer.start()
        
        self.logger.info(f"⏰ {stop_after_event}秒后将停止监听")
    
    def on_folder_change(self, event):
        """
        文件夹发生变化时执行的函数
        
        Args:
            event: 文件系统事件
        """
        if not self.should_process_event(event):
            return
        
        # 使用事件路径作为键，避免重复处理相同文件
        event_key = event.src_path
        
        with self.event_lock:
            self.pending_events[event_key] = event
    
    def start_monitoring(self):
        """启动监听"""
        if self.is_monitoring:
            self.logger.warning("监听器已在运行中")
            return
        
        self.is_monitoring = True
        
        # 启动延迟事件处理器线程
        self.event_processor_thread = threading.Thread(
            target=self.delayed_event_processor, 
            daemon=True
        )
        self.event_processor_thread.start()
        
        # 获取监听配置
        folders = config_manager.get_monitor_folders()
        settings = config_manager.get_monitor_settings()
        
        # 为每个文件夹创建观察者
        for folder_info in folders:
            folder_path = folder_info['path']
            folder_name = folder_info['name']
            
            if not os.path.exists(folder_path):
                self.logger.warning(f"监听文件夹不存在，正在创建: {folder_path}")
                os.makedirs(folder_path, exist_ok=True)
            
            # 创建事件处理器
            event_handler = FolderChangeHandler(self)
            
            # 创建观察者
            observer = Observer()
            observer.schedule(
                event_handler,
                path=folder_path,
                recursive=settings.get('listen_subfolders', True)
            )
            
            # 启动观察者
            observer.start()
            self.observers.append(observer)
            
            self.logger.info(f"✅ 开始监听文件夹: {folder_name}")
            self.logger.info(f"📁 路径: {os.path.abspath(folder_path)}")
        
        self.logger.info("🎯 多路径文件夹监听已启动")
        self.logger.info(f"📊 监听文件夹数量: {len(folders)}")
        self.logger.info(f"🔍 子文件夹监听: {'是' if settings.get('listen_subfolders') else '否'}")
        self.logger.info(f"⏱️  事件延迟: {settings.get('event_delay')}秒")
        self.logger.info(f"⏹️  按 Ctrl+C 停止监听\n")
    
    def stop_monitoring(self):
        """停止监听"""
        if not self.is_monitoring:
            return
        
        self.logger.info("🛑 正在停止监听...")
        self.is_monitoring = False
        
        # 停止所有观察者
        for observer in self.observers:
            observer.stop()
            observer.join()
        
        self.observers.clear()
        
        # 取消停止计时器
        if self.stop_after_event_timer:
            self.stop_after_event_timer.cancel()
            self.stop_after_event_timer = None
        
        self.logger.info("✅ 监听已停止")
        
        # 检查是否需要自动重启
        self.check_auto_restart()
    
    def check_auto_restart(self):
        """检查是否需要自动重启"""
        execution_config = config_manager.get_execution_config()
        auto_restart = execution_config.get('auto_restart', True)
        max_restart_count = execution_config.get('max_restart_count', 10)
        restart_interval = execution_config.get('restart_interval', 60)
        
        if not auto_restart:
            return
        
        if max_restart_count > 0 and self.restart_count >= max_restart_count:
            self.logger.warning(f"已达到最大重启次数: {max_restart_count}")
            return
        
        self.restart_count += 1
        self.logger.info(f"🔄 {restart_interval}秒后自动重启监听 (第{self.restart_count}次)")
        
        # 启动重启计时器
        restart_timer = threading.Timer(restart_interval, self.restart_monitoring)
        restart_timer.start()
    
    def restart_monitoring(self):
        """重启监听"""
        self.logger.info("🔄 正在重启监听...")
        self.start_monitoring()
    
    def run(self):
        """运行监听器"""
        try:
            self.start_monitoring()
            
            # 获取配置中的休眠间隔
            settings = config_manager.get_monitor_settings()
            # 优先使用持续监听专用的休眠间隔，如果没有则使用monitor_interval
            sleep_interval = settings.get('continuous_sleep_interval', 
                                       settings.get('monitor_interval', 1))
            
            self.logger.info(f"💤 持续监听模式 - 休眠间隔: {sleep_interval}秒")
            
            # 保持程序运行
            while self.is_monitoring:
                # 在持续监听模式下，使用配置的休眠间隔
                time.sleep(sleep_interval)
                
        except KeyboardInterrupt:
            self.logger.info("\n🛑 收到停止信号")
            self.stop_monitoring()
        except Exception as e:
            self.logger.error(f"监听器运行出错: {e}")
            self.stop_monitoring()


def main():
    """主函数 - 使用默认配置运行"""
    try:
        # 打印配置摘要
        config_manager.print_config_summary()
        
        # 获取HTTP配置
        http_config = config_manager.get_http_config()
        
        # 创建并运行监听器
        monitor = MultiPathFolderMonitor(http_config=http_config)
        monitor.run()
        
    except Exception as e:
        print(f"程序启动失败: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
