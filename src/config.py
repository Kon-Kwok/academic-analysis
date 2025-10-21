"""
统一配置管理模块
提供所有模块共用的配置和路径管理
"""

import os
import logging
from dotenv import load_dotenv
from pathlib import Path
from typing import Dict, Any

# 加载环境变量
load_dotenv()

class AcademicAnalysisConfig:
    """学术分析系统配置类"""
    
    def __init__(self):
        self._load_config()
        self._validate_config()
        self._ensure_directories()
    
    def _load_config(self):
        """从环境变量加载配置"""
        # LLM API 配置
        self.llm_api_key = os.getenv("LLM_API_KEY")
        self.llm_api_base = os.getenv("LLM_API_BASE")
        self.llm_model = os.getenv("LLM_MODEL")
        
        # 数据目录配置
        self.data_root = Path(os.getenv("DATA_ROOT", "data"))
        self.raw_papers_dir = Path(os.getenv("RAW_PAPERS_DIR", "data/00_raw"))
        self.organized_papers_dir = Path(os.getenv("ORGANIZED_PAPERS_DIR", "data/01_organized"))
        self.analyzed_papers_dir = Path(os.getenv("ANALYZED_PAPERS_DIR", "data/02_analyzed"))
        self.reports_dir = Path(os.getenv("REPORTS_DIR", "data/reports"))
        self.cache_dir = Path(os.getenv("CACHE_DIR", "cache"))
        self.logs_dir = Path(os.getenv("LOGS_DIR", "logs"))
        
        # 处理配置
        self.max_retries = int(os.getenv("MAX_RETRIES", "3"))
        self.request_timeout = int(os.getenv("REQUEST_TIMEOUT", "180"))
        self.rate_limit_delay = int(os.getenv("RATE_LIMIT_DELAY", "2"))
        
        # 分析子目录配置
        self.analysis_subdirs = {
            "agentic_paradigm": self.analyzed_papers_dir / "1_Agentic_Paradigm",
            "architectures": self.analyzed_papers_dir / "2_Architectures", 
            "evaluation": self.analyzed_papers_dir / "3_Evaluation_and_Optimization",
            "challenges": self.analyzed_papers_dir / "4_Challenges_and_Future_Work",
            "uncategorized": self.analyzed_papers_dir / "Uncategorized"
        }
        
        # 报告文件配置
        self.analysis_report_path = self.reports_dir / "paper_analysis_report.xlsx"
        self.recommendation_report_path = self.reports_dir / "recommended_references.xlsx"
        self.processing_records_path = self.organized_papers_dir / "processing_records.json"
    
    def _validate_config(self):
        """验证必要的配置项"""
        required_configs = [
            ("LLM_API_KEY", self.llm_api_key),
            ("LLM_API_BASE", self.llm_api_base), 
            ("LLM_MODEL", self.llm_model)
        ]
        
        for config_name, config_value in required_configs:
            if not config_value:
                raise ValueError(f"环境变量 '{config_name}' 未设置，请检查 .env 文件")
    
    def _ensure_directories(self):
        """确保所有必要的目录存在"""
        directories = [
            self.data_root,
            self.raw_papers_dir,
            self.organized_papers_dir,
            self.analyzed_papers_dir,
            self.reports_dir,
            self.cache_dir,
            self.logs_dir,
            *self.analysis_subdirs.values()
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    def setup_logging(self, module_name: str):
        """设置模块日志"""
        log_file = self.logs_dir / f"{module_name}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        return logging.getLogger(module_name)
    
    def get_analysis_category_dir(self, category_prefix: str) -> Path:
        """根据分类前缀获取对应的目录路径"""
        category_mapping = {
            "1.": self.analysis_subdirs["agentic_paradigm"],
            "2.": self.analysis_subdirs["architectures"],
            "3.": self.analysis_subdirs["evaluation"],
            "4.": self.analysis_subdirs["challenges"]
        }
        
        for prefix, directory in category_mapping.items():
            if category_prefix.strip().startswith(prefix):
                return directory
        
        return self.analysis_subdirs["uncategorized"]
    
    def to_dict(self) -> Dict[str, Any]:
        """将配置转换为字典格式，便于调试"""
        return {
            "llm_model": self.llm_model,
            "llm_api_base": self.llm_api_base,
            "data_root": str(self.data_root),
            "raw_papers_dir": str(self.raw_papers_dir),
            "organized_papers_dir": str(self.organized_papers_dir),
            "analyzed_papers_dir": str(self.analyzed_papers_dir),
            "reports_dir": str(self.reports_dir),
            "cache_dir": str(self.cache_dir),
            "logs_dir": str(self.logs_dir),
            "max_retries": self.max_retries,
            "request_timeout": self.request_timeout,
            "rate_limit_delay": self.rate_limit_delay
        }

# 全局配置实例
config = AcademicAnalysisConfig()