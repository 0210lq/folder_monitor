# -*- coding: utf-8 -*-
"""
简单HTTP测试服务器 - 用于接收文件夹监听器发送的请求
"""

import json
import time
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 存储接收到的请求
received_requests = []
request_count = 0

class TestHTTPRequestHandler(BaseHTTPRequestHandler):
    """HTTP请求处理器"""
    
    def log_message(self, format, *args):
        """自定义日志格式"""
        logger.info(f"{self.client_address[0]} - {format % args}")
    
    def do_GET(self):
        """处理GET请求"""
        if self.path == '/health':
            self.send_health_response()
        elif self.path == '/stats':
            self.send_stats_response()
        elif self.path == '/':
            self.send_home_response()
        else:
            self.send_not_found_response()
    
    def do_POST(self):
        """处理POST请求"""
        global request_count
        
        try:
            # 读取请求体
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            
            # 解析JSON数据
            if post_data:
                data = json.loads(post_data.decode('utf-8'))
            else:
                data = {}
            
            # 根据路径处理不同的请求
            if self.path == '/csv':
                self.handle_csv_request(data)
            elif self.path == '/file-event':
                self.handle_file_event_request(data)
            else:
                self.send_not_found_response()
                
        except Exception as e:
            logger.error(f"❌ 处理POST请求失败: {e}")
            self.send_error_response(str(e))
    
    def handle_csv_request(self, data):
        """处理CSV请求"""
        global request_count
        request_count += 1
        
        file_path = data.get('file', 'Unknown')
        timestamp = datetime.now().isoformat()
        
        request_info = {
            'id': request_count,
            'endpoint': '/csv',
            'method': 'POST',
            'timestamp': timestamp,
            'file_path': file_path,
            'data': data
        }
        
        received_requests.append(request_info)
        
        logger.info(f"📥 收到CSV通知 - 文件: {file_path}")
        
        # 发送成功响应
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        
        response = {
            'status': 'success',
            'message': f'CSV文件已接收: {file_path}',
            'timestamp': timestamp
        }
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
    
    def handle_file_event_request(self, data):
        """处理文件事件请求"""
        global request_count
        request_count += 1
        
        file_path = data.get('file', 'Unknown')
        event_type = data.get('event_type', 'unknown')
        timestamp = datetime.now().isoformat()
        
        request_info = {
            'id': request_count,
            'endpoint': '/file-event',
            'method': 'POST',
            'timestamp': timestamp,
            'file_path': file_path,
            'event_type': event_type,
            'data': data
        }
        
        received_requests.append(request_info)
        
        logger.info(f"📥 收到文件事件通知 - 文件: {file_path}, 事件: {event_type}")
        
        # 发送成功响应
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        
        response = {
            'status': 'success',
            'message': f'文件事件已接收: {file_path} ({event_type})',
            'timestamp': timestamp
        }
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
    
    def send_health_response(self):
        """发送健康检查响应"""
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        
        response = {
            'status': 'healthy',
            'timestamp': datetime.now().isoformat(),
            'uptime': time.time()
        }
        self.wfile.write(json.dumps(response).encode('utf-8'))
    
    def send_stats_response(self):
        """发送统计信息响应"""
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        
        response = {
            'total_requests': request_count,
            'received_requests': len(received_requests),
            'timestamp': datetime.now().isoformat()
        }
        self.wfile.write(json.dumps(response).encode('utf-8'))
    
    def send_home_response(self):
        """发送首页响应"""
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>文件夹监听器测试服务器</title>
            <meta charset="utf-8">
        </head>
        <body>
            <h1>🚀 文件夹监听器测试服务器</h1>
            <p>服务器运行正常</p>
            <p>总请求数: {request_count}</p>
            <p>接收到的请求数: {len(received_requests)}</p>
            <p><a href="/stats">查看统计</a></p>
        </body>
        </html>
        """
        self.wfile.write(html.encode('utf-8'))
    
    def send_not_found_response(self):
        """发送404响应"""
        self.send_response(404)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        
        response = {
            'error': 'Not Found',
            'message': '请求的端点不存在'
        }
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))
    
    def send_error_response(self, error_message):
        """发送错误响应"""
        self.send_response(500)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        
        response = {
            'error': 'Internal Server Error',
            'message': error_message
        }
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))


def run_server(host='127.0.0.1', port=5001):
    """运行测试服务器"""
    server_address = (host, port)
    httpd = HTTPServer(server_address, TestHTTPRequestHandler)
    
    logger.info(f"🚀 测试服务器启动在 http://{host}:{port}")
    logger.info("按 Ctrl+C 停止服务器")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("🛑 收到停止信号，正在关闭服务器...")
        httpd.shutdown()
        logger.info("✅ 服务器已关闭")


if __name__ == "__main__":
    run_server()

