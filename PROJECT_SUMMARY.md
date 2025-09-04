# 文件夹监听器项目总结

## 🎯 项目概述

这是一个完全独立的文件夹监听器项目，从原有的监听估值表项目中提取出来，形成了自己的完整项目结构。

## 📁 项目结构

```
folder_monitor/
├── src/                        # 源代码目录
│   ├── __init__.py            # 包初始化文件
│   ├── config_manager.py      # 配置管理器
│   ├── main_monitor.py        # 监听器核心
│   └── event_handler.py       # 事件处理器
├── config/                     # 配置文件目录
│   ├── monitor_config.yaml    # 主配置文件
│   └── monitor_config_template.yaml  # 配置模板
├── examples/                   # 示例代码
│   ├── custom_logic_example.py # 自定义逻辑示例
│   └── basic_usage.py         # 基本使用示例
├── tests/                      # 测试文件
│   └── test_monitor.py
├── requirements.txt            # 依赖包列表
├── setup.py                   # 安装脚本
├── start_monitor.py           # 启动脚本
├── README.md                  # 项目说明文档
└── PROJECT_SUMMARY.md         # 项目总结文档
```

## ✨ 主要特性

### 1. **模块化设计**
- `config_manager.py`: 负责配置文件的读取、验证和管理
- `main_monitor.py`: 监听器核心逻辑，支持多路径监听
- `event_handler.py`: 事件处理器，处理文件系统事件

### 2. **配置管理**
- 使用YAML格式配置文件
- 支持多路径监听配置
- 可配置的事件过滤和文件类型过滤
- MD5文件变化检测配置

### 3. **事件处理**
- 支持文件创建和修改事件
- 忽略文件删除和移动事件
- 事件去重和延迟处理
- 自定义逻辑回调函数支持

### 4. **高级功能**
- MD5文件变化检测
- 自动停止和重启
- 多路径同时监听
- 详细的日志记录

## 🔧 使用方法

### 基本使用
```python
from src.main_monitor import MultiPathFolderMonitor

# 创建监听器实例
monitor = MultiPathFolderMonitor()
monitor.run()
```

### 使用自定义逻辑
```python
def my_custom_logic(event):
    print(f"文件 {event.src_path} 发生变化")

# 创建监听器实例并传入自定义逻辑
monitor = MultiPathFolderMonitor(custom_logic_callback=my_custom_logic)
monitor.run()
```

### 命令行使用
```bash
# 安装依赖
pip install -r requirements.txt

# 配置监听路径
cp config/monitor_config_template.yaml config/monitor_config.yaml
# 编辑配置文件

# 启动监听器
python start_monitor.py
# 或者
python -m src.main_monitor
```

## 📋 配置说明

### 监听配置
```yaml
monitor:
  folders:
    - path: "D:/your_project/config_path"
      name: "配置路径监听"
      enabled: true
  settings:
    listen_subfolders: true
    monitor_interval: 1
    event_delay: 0.5
    stop_after_event: 30
```

### 事件配置
```yaml
events:
  listen_types: ["created", "modified"]
  ignore_types: ["deleted", "moved"]
  check_md5: true
  md5_check_interval: 5
```

## 🚀 安装和部署

### 开发环境安装
```bash
git clone <repository_url>
cd folder_monitor
pip install -r requirements.txt
```

### 生产环境安装
```bash
pip install -e .
# 或者
python setup.py install
```

### 作为包使用
```bash
# 安装后可以直接使用命令
folder-monitor
```

## 🧪 测试

运行测试：
```bash
cd folder_monitor
python -m pytest tests/
# 或者
python tests/test_monitor.py
```

## 📝 开发说明

### 代码结构
- 所有核心功能都在 `src/` 目录下
- 配置文件在 `config/` 目录下
- 示例代码在 `examples/` 目录下
- 测试文件在 `tests/` 目录下

### 扩展功能
- 可以通过继承 `MultiPathFolderMonitor` 类来扩展功能
- 可以通过自定义逻辑回调函数来实现业务逻辑
- 可以通过修改配置文件来调整监听行为

### 依赖管理
- 核心依赖：`watchdog`, `PyYAML`
- 开发依赖：`pytest`, `black`, `flake8` 等

## 🔄 与原项目的关系

这个项目是从原有的监听估值表项目中提取出来的监听模块，主要变化：

1. **独立化**: 完全独立，不依赖原项目的其他模块
2. **模块化**: 代码结构更清晰，职责分离
3. **通用化**: 移除了业务相关的代码，提供通用的监听功能
4. **可扩展**: 通过回调函数支持自定义业务逻辑

## 📄 许可证

本项目遵循MIT许可证，可以自由使用、修改和分发。

## 🤝 贡献

欢迎提交问题报告、功能请求和代码贡献！

## 📞 联系方式

如有问题或建议，请通过以下方式联系：
- 提交GitHub Issue
- 发送邮件到项目维护者
