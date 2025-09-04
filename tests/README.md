# 测试程序归档

本目录包含所有测试相关的程序文件。

## 测试文件说明

### 核心测试
- `test_startup.py` - 程序启动测试，验证模块导入和配置加载
- `test_http.py` - HTTP功能测试，验证请求发送功能

### HTTP服务器测试
- `simple_test_server.py` - 简单HTTP测试服务器（使用Python内置模块）
- `test_server.py` - Flask版本HTTP测试服务器（功能更完整）

## 使用方法

### 1. 启动测试服务器
```bash
# 简单版本（推荐，无需额外依赖）
python tests/simple_test_server.py

# Flask版本（需要安装Flask）
python tests/test_server.py
```

### 2. 运行启动测试
```bash
python tests/test_startup.py
```

### 3. 运行HTTP功能测试
```bash
python tests/test_http.py
```

## 测试服务器端点

- `GET /` - 主页，显示服务器状态和请求记录
- `GET /health` - 健康检查
- `POST /csv` - 接收CSV文件通知
- `POST /file-event` - 接收文件事件通知
- `POST /config` - 接收配置相关通知
- `POST /data` - 接收数据相关通知
- `GET /stats` - 获取请求统计
- `GET /requests` - 获取所有请求记录
- `POST /clear` - 清空请求记录

## 注意事项

1. 测试服务器默认运行在 `http://127.0.0.1:5001`
2. 测试完成后记得停止测试服务器（Ctrl+C）
3. 这些文件主要用于开发和测试，生产环境请使用正式的HTTP服务
