# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个学术论文分析系统，专门用于处理和分析LLM Agent在金融情感分析领域的研究文献。系统通过LLM API对PDF文献进行自动化分析、分类和组织，已重构为具有规范化输入输出的模块化架构。

## 核心架构

项目采用标准化目录结构和统一配置管理，包含三个主要功能模块：

### 1. organize_papers.py - 文献组织系统
- **功能**: 自动提取文献标题并翻译，重命名和整理文件
- **输入**: 原始PDF文件目录 (`data/00_raw`)
- **输出**: 按标准格式命名的文献文件 (`data/01_organized`)
- **核心逻辑**: 提取标题→翻译中文→重命名移动→记录处理状态

### 2. analyze_papers.py - 文献分析系统
- **功能**: 深度分析文献内容并生成结构化分析报告
- **输入**: 已组织的PDF文献 (`data/01_organized`)
- **输出**: 分类后的PDF文件 (`data/02_analyzed`)、Excel分析报告 (`data/reports`)
- **核心逻辑**: 基于预设综述大纲进行多维度分析并自动分类

### 3. find_references.py - 参考文献推荐系统
- **功能**: 从现有文献中挖掘相关参考文献推荐
- **输入**: 已处理的PDF文献 (`data/01_organized` 或 `data/02_analyzed`)
- **输出**: Excel格式的推荐文献报告 (`data/reports`)
- **核心逻辑**: 通过LLM分析文献内容，识别与核心研究问题相关的引用

## 标准化目录结构

```
academic_analysis/
├── data/
│   ├── 00_raw/              # 原始PDF文件
│   ├── 01_organized/        # 整理后的PDF文件
│   ├── 02_analyzed/         # 分析后的PDF文件（按类别分类）
│   │   ├── 1_Agentic_Paradigm/
│   │   ├── 2_Architectures/
│   │   ├── 3_Evaluation_and_Optimization/
│   │   ├── 4_Challenges_and_Future_Work/
│   │   └── Uncategorized/
│   └── reports/             # 生成的报告
├── cache/                   # JSON缓存文件
├── logs/                    # 日志文件
├── src/
│   ├── config.py           # 统一配置管理
│   ├── organize_papers.py  # 文献组织模块
│   ├── analyze_papers.py    # 文献分析模块
│   └── find_references.py   # 参考文献推荐模块
└── .env                    # 环境变量配置
```

## 配置要求

### 环境变量 (.env文件)
系统依赖以下环境变量配置：

```bash
# LLM API 配置
LLM_API_KEY=your_api_key_here
LLM_API_BASE=http://your_api_endpoint/openai/v1
LLM_MODEL=your_model_name

# 数据目录配置
DATA_ROOT="data"
RAW_PAPERS_DIR="data/00_raw"
ORGANIZED_PAPERS_DIR="data/01_organized"
ANALYZED_PAPERS_DIR="data/02_analyzed"
REPORTS_DIR="data/reports"
CACHE_DIR="cache"
LOGS_DIR="logs"

# 处理配置
MAX_RETRIES=3
REQUEST_TIMEOUT=180
RATE_LIMIT_DELAY=2
```

### Python依赖包
- `pdfplumber` - PDF文本提取
- `requests` - HTTP API调用
- `pandas` - 数据处理和Excel导出
- `openpyxl` - Excel文件支持
- `python-dotenv` - 环境变量管理
- `pathlib` - 现代化路径处理

## 常用命令

### 运行文献组织
```bash
py src\organize_papers.py
```

### 运行文献分析
```bash
py src\analyze_papers.py
```

### 运行文献推荐
```bash
# 使用默认输入目录（已分析的文献）
py src\find_references.py

# 指定输入目录
py src\find_references.py "data\01_organized"
```

## 标准化数据流程

1. **原始文献** → `organize_papers.py` → **标准命名文献**
2. **标准命名文献** → `analyze_papers.py` → **分类分析报告**
3. **已处理文献** → `find_references.py` → **推荐文献列表**

## 重要特性

### 统一配置管理
- 所有配置通过 `config.py` 统一管理
- 支持环境变量配置和默认值
- 自动创建必要的目录结构
- 统一的日志管理

### 错误处理和重试机制
- API调用失败自动重试（可配置重试次数）
- 详细的错误日志记录
- 处理状态持久化存储
- 支持断点续传

### 缓存和性能优化
- 分析结果JSON缓存，避免重复分析
- 合理的API调用速率限制
- 文本长度截断防止超出上下文窗口

## 输出文件

### 报告文件
- `data/reports/paper_analysis_report.xlsx` - 文献分析报告
- `data/reports/recommended_references.xlsx` - 推荐文献报告
- `data/reports/recommended_references.json` - 推荐文献详细数据

### 缓存文件
- `cache/*.json` - 文献分析结果缓存
- `data/01_organized/processing_records.json` - 文献处理记录

### 日志文件
- `logs/organizer.log` - 文献组织模块日志
- `logs/analyzer.log` - 文献分析模块日志
- `logs/finder.log` - 参考文献推荐模块日志

## 注意事项

- Windows环境下使用 `py` 命令而非 `python`
- 路径处理统一使用 `pathlib.Path` 确保跨平台兼容性
- API调用具有重试机制，注意网络稳定性
- 系统会自动跳过已处理的文件，支持断点续传
- 生成的分析报告包含详细的文献分类和推荐理由
- 所有文本处理明确指定UTF-8编码