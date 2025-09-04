# -*- coding: utf-8 -*-
"""
文件夹监听器安装脚本
"""

from setuptools import setup, find_packages
from pathlib import Path

# 读取README文件
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

setup(
    name="folder-monitor",
    version="1.0.0",
    author="Folder Monitor Team",
    author_email="your.email@example.com",
    description="一个功能强大的多路径文件夹监听器，支持MD5文件变化检测和HTTP通知",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/folder-monitor",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: System :: Monitoring",
        "Topic :: Utilities",
    ],
    python_requires=">=3.6",
    install_requires=[
        "watchdog>=2.1.9",
        "PyYAML>=6.0",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.8",
        ],
    },
    entry_points={
        "console_scripts": [
            "folder-monitor=src.main_monitor:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["config/*.yaml", "config/*.yml"],
    },
    keywords="file monitoring, watchdog, file system, automation",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/folder-monitor/issues",
        "Source": "https://github.com/yourusername/folder-monitor",
        "Documentation": "https://github.com/yourusername/folder-monitor#readme",
    },
)
