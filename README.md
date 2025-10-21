# 学术论文分析系统 (Academic Paper Analysis System)

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen)]()

> 专门用于处理和分析LLM Agent在金融情感分析领域的研究文献

## 📖 项目简介

这是一个基于大语言模型(LLM)的学术论文分析系统，专门针对金融情感分析领域的研究文献进行自动化处理、分析和组织。系统通过模块化设计，提供从文献整理到深度分析的一站式解决方案。

## ✨ 核心功能

### 🗂️ 文献组织系统 (`organize_papers.py`)
- 自动提取PDF文献标题并翻译为中文
- 标准化文件命名格式
- 智能文件分类和移动
- 处理状态跟踪和记录

### 🔬 文献分析系统 (`analyze_papers.py`)
- 基于预设综述大纲进行深度分析
- 多维度文献内容评估
- 自动化文献分类
- 生成结构化分析报告

### 📚 参考文献推荐系统 (`find_references.py`)
- 从现有文献中挖掘相关参考文献
- 智能推荐与核心研究问题相关的文献
- 生成推荐理由和关联性分析
- 导出Excel格式的推荐报告

## 🏗️ 项目架构

```
academic_analysis/
├── 📁 data/                    # 数据目录
│   ├── 📁 00_raw/             # 原始PDF文件
│   ├── 📁 01_organized/       # 整理后的PDF文件
│   ├── 📁 02_analyzed/        # 分析后的PDF文件（按类别分类）
│   │   ├── 📁 1_Agentic_Paradigm/
│   │   ├── 📁 2_Architectures/
│   │   ├── 📁 3_Evaluation_and_Optimization/
│   │   ├── 📁 4_Challenges_and_Future_Work/
│   │   └── 📁 Uncategorized/
│   └── 📁 reports/            # 生成的分析报告
├── 📁 cache/                   # JSON缓存文件
├── 📁 logs/                    # 系统日志文件
├── 📁 src/                     # 源代码目录
│   ├── 🐍 config.py           # 统一配置管理
│   ├── 🐍 organize_papers.py  # 文献组织模块
│   ├── 🐍 analyze_papers.py    # 文献分析模块
│   └── 🐍 find_references.py   # 参考文献推荐模块
├── 📄 .env                     # 环境变量配置
├── 📄 .gitignore              # Git忽略文件配置
└── 📄 README.md               # 项目说明文档
```

## 🚀 快速开始

### 环境要求

- Python 3.8+
- 有效的LLM API访问权限

### 安装依赖

```bash
pip install pdfplumber requests pandas openpyxl python-dotenv pathlib
```

### 环境配置

创建 `.env` 文件并配置以下变量：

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

### 使用方法

#### 1. 文献组织
将原始PDF文件放入 `data/00_raw/` 目录，然后运行：

```bash
py src\organize_papers.py
```

#### 2. 文献分析
对已组织的文献进行深度分析：

```bash
py src\analyze_papers.py
```

#### 3. 参考文献推荐
从已处理的文献中推荐相关参考文献：

```bash
# 使用默认输入目录（已分析的文献）
py src\find_references.py

# 指定输入目录
py src\find_references.py "data\01_organized"
```

## 📊 数据流程

```mermaid
graph LR
    A[原始文献] --> B[文献组织系统]
    B --> C[标准命名文献]
    C --> D[文献分析系统]
    D --> E[分类分析报告]
    E --> F[参考文献推荐系统]
    F --> G[推荐文献列表]
```

## 📈 文献分类体系

| 分类 | 说明 | 典型内容 |
|------|------|----------|
| **1_Agentic_Paradigm** | 智能体范式 | LLM Agent基础理论、行为模式、决策机制 |
| **2_Architectures** | 系统架构 | 多智能体框架、认知架构、工具增强设计 |
| **3_Evaluation_and_Optimization** | 评估与优化 | 性能基准、优化算法、评估方法 |
| **4_Challenges_and_Future_Work** | 挑战与展望 | 技术挑战、未来方向、研究机遇 |
| **Uncategorized** | 未分类 | 待进一步分析或跨领域文献 |

## 🔧 高级配置

### 自定义分析大纲

在 `analyze_papers.py` 中修改 `ANALYSIS_OUTLINE` 变量来自定义分析维度：

```python
ANALYSIS_OUTLINE = """
# 请根据你的研究需求自定义分析大纲
1. 研究背景与动机
2. 核心技术方法
3. 实验设计与结果
4. 主要贡献与创新点
5. 局限性与未来工作
"""
```

### 缓存管理

系统自动缓存分析结果以避免重复处理：

- **位置**: `cache/*.json`
- **格式**: `{"filename": "analysis_result", "timestamp": "..."}`
- **清理**: 删除 `cache/` 目录下的文件即可重新分析

### 日志监控

系统日志记录在 `logs/` 目录：

- `logs/organizer.log` - 文献组织日志
- `logs/analyzer.log` - 文献分析日志
- `logs/finder.log` - 参考文献推荐日志

## 📋 输出文件

### 分析报告
- `data/reports/paper_analysis_report.xlsx` - 文献分析报告
- `data/reports/recommended_references.xlsx` - 推荐文献报告
- `data/reports/recommended_references.json` - 推荐文献详细数据

### 缓存文件
- `cache/*.json` - 文献分析结果缓存
- `data/01_organized/processing_records.json` - 文献处理记录

## 🛠️ 故障排除

### 常见问题

**Q: PDF文件无法读取？**
A: 确保PDF文件不是扫描版，检查文件是否损坏

**Q: API调用失败？**
A: 检查 `.env` 文件配置，确认API密钥和网络连接

**Q: 处理速度慢？**
A: 调整 `RATE_LIMIT_DELAY` 参数，或升级API套餐

**Q: 分析结果不准确？**
A: 尝试优化分析大纲，或使用更强大的LLM模型

### 调试模式

启用详细日志输出：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🙏 致谢

- 感谢所有为金融情感分析领域做出贡献的研究者
- 感谢开源社区提供的优秀工具和库
- 特别感谢大语言模型技术为学术研究带来的革新

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 📧 Email: [your-email@example.com]
- 🐛 Issues: [GitHub Issues](https://github.com/Kon-Kwok/academic-analysis/issues)
- 💬 Discussions: [GitHub Discussions](https://github.com/Kon-Kwok/academic-analysis/discussions)

---

⭐ 如果这个项目对你有帮助，请给它一个星标！

**🔄 最后更新**: 2025-10-21