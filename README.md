# 文件夹监听器 (Folder Monitor)

一个功能强大的Python文件夹监听器，支持多路径监听、HTTP通知、文件变化检测等功能。

## 🚀 主要特性

- **多路径监听**: 同时监听多个文件夹的变化
- **HTTP通知系统**: 实时向本地服务器发送文件变化通知
- **动态URL配置**: 每个文件夹可配置不同的HTTP目标URL
- **智能去重**: 避免短时间内重复发送相同文件的通知
- **持续监听**: 支持持续运行模式，无需自动重启
- **事件过滤**: 支持文件类型和事件类型过滤
- **MD5检测**: 精确检测文件内容变化
- **日志记录**: 完整的运行日志和错误记录

## 📁 项目结构

```
folder_monitor/
├── .gitignore              # Git忽略文件
├── run.py                  # 启动脚本（推荐）
├── setup.py                # 安装配置
├── requirements.txt         # 依赖包列表
├── src/                    # 源代码目录
│   ├── main_monitor.py     # 主监听器类
│   ├── config_manager.py   # 配置管理器
│   ├── event_handler.py    # 事件处理器
│   └── http_dispatcher.py  # HTTP分发器
├── config/                  # 配置文件目录
│   └── monitor_config.yaml # 主配置文件
├── tests/                   # 测试程序目录
│   ├── README.md           # 测试说明
│   ├── test_startup.py     # 启动测试
│   ├── test_http.py        # HTTP功能测试
│   ├── simple_test_server.py # 简单测试服务器
│   └── test_server.py      # Flask测试服务器
├── docs/                    # 文档目录
│   ├── README.md           # 文档说明
│   ├── FIXES_SUMMARY.md    # 修复记录
│   └── PROJECT_SUMMARY.md  # 项目总结
├── examples/                # 示例文件目录
├── logs/                    # 日志文件目录
│   └── README.md           # 日志说明
└── README.md               # 项目说明文档
```

## 🛠️ 安装和使用

### 1. 安装依赖
```bash
pip install -r requirements.txt
```

### 2. 配置监听
编辑 `config/monitor_config.yaml` 文件，配置要监听的文件夹和HTTP目标：

```yaml
monitor:
  folders:
    - path: "D:/your_folder"
      name: "文件夹描述"
      enabled: true
      http_target: "http://127.0.0.1:5001/csv"  # 可选的特定URL

http:
  enabled: true
  base_url: "http://127.0.0.1:5001"  # 默认URL
  timeout: 5
```

### 3. 启动监听器
```bash
# 方式1：使用启动脚本（推荐）
python run.py

# 方式2：直接运行主程序
python src/main_monitor.py
```

## 🧪 测试

### 启动测试服务器
```bash
# 简单版本（推荐）
python tests/simple_test_server.py

# Flask版本（需要安装Flask）
python tests/test_server.py
```

### 运行测试
```bash
# 启动测试
python tests/test_startup.py

# HTTP功能测试
python tests/test_http.py
```

## ⚙️ 配置说明

### 监听设置
- `listen_subfolders`: 是否监听子文件夹
- `monitor_interval`: 监听间隔（秒）
- `event_delay`: 事件处理延迟（秒）
- `stop_after_event`: 停止时间（0表示持续监听）
- `continuous_sleep_interval`: 持续监听模式下的休眠间隔

### HTTP配置
- `enabled`: 是否启用HTTP通知
- `base_url`: 默认目标服务器URL
- `timeout`: 请求超时时间
- `watched_extensions`: 监听的文件类型
- `allowed_events`: 允许的事件类型

### 事件配置
- `listen_types`: 监听的事件类型（created, modified等）
- `ignore_types`: 忽略的事件类型
- `check_md5`: 是否检查文件MD5变化

## 🔧 高级功能

### 多URL配置
每个文件夹可以配置不同的HTTP目标URL：

```yaml
monitor:
  folders:
    - path: "D:/configs"
      http_target: "http://127.0.0.1:5001/config"
    - path: "D:/data"
      http_target: "http://127.0.0.1:5001/data"
    - path: "D:/csv_files"
      http_target: "http://127.0.0.1:5001/csv"
```

### 持续监听模式
设置 `stop_after_event: 0` 实现持续监听：

```yaml
monitor:
  settings:
    stop_after_event: 0  # 持续监听
    continuous_sleep_interval: 5  # 5秒休眠间隔
```

## 📊 监控和日志

### 日志文件
- 程序运行日志保存在 `logs/monitor.log`
- 包含文件变化、HTTP通知、错误信息等

### HTTP通知
- 支持CSV、文件事件、配置、数据等不同类型的通知
- 自动去重，避免重复通知
- 完善的错误处理和重试机制

## 🚨 故障排除

### 常见问题
1. **模块导入错误**: 确保在项目根目录运行程序
2. **配置文件错误**: 检查YAML语法和路径配置
3. **HTTP请求失败**: 确认目标服务器正在运行
4. **权限问题**: 检查文件夹访问权限

### 调试模式
设置日志级别为DEBUG获取更详细的信息：

```yaml
logging:
  level: "DEBUG"
```

## 🤝 贡献

欢迎提交Issue和Pull Request来改进这个项目！

## 📄 许可证

本项目采用MIT许可证。

## 📞 支持

如果遇到问题，请：
1. 查看日志文件 `logs/monitor.log`
2. 检查配置文件语法
3. 运行测试程序验证功能
4. 提交Issue描述问题
