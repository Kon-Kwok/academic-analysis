"""
文献组织模块
功能：自动提取文献标题、翻译并重命名整理PDF文件
输入：原始PDF文件目录 (data/00_raw)
输出：整理后的PDF文件 (data/01_organized)
"""

import os
import logging
import pdfplumber
import requests
import time
import re
import shutil
import json
import unicodedata
import warnings
from pathlib import Path
from typing import Dict, Optional

from config import config

# 抑制pdfminer的警告信息
warnings.filterwarnings("ignore", category=UserWarning, module="pdfminer")
logging.getLogger("pdfminer").setLevel(logging.ERROR)
logging.getLogger("pdfminer.pdfinterp").setLevel(logging.ERROR)
logging.getLogger("pdfminer.pdfpage").setLevel(logging.ERROR)

class PaperOrganizer:
    """文献组织器"""
    
    def __init__(self):
        self.config = config
        self.logger = self.config.setup_logging("organizer")
        self.llm_client = LLMClient(self.config)
        self.records = ProcessingRecords(self.config.processing_records_path, self.logger)
        
    def process_all_papers(self):
        """处理所有未处理的文献文件"""
        input_dir = self.config.raw_papers_dir
        output_dir = self.config.organized_papers_dir
        
        self.logger.info(f"开始扫描输入目录: {input_dir}")
        
        # 获取所有PDF文件
        pdf_files = list(input_dir.glob("*.pdf"))
        if not pdf_files:
            self.logger.info("没有找到待处理的PDF文件")
            return
            
        self.logger.info(f"找到 {len(pdf_files)} 个PDF文件")
        
        processed_count = 0
        failed_count = 0
        
        for pdf_file in pdf_files:
            try:
                if self._process_single_paper(pdf_file, output_dir):
                    processed_count += 1
                else:
                    failed_count += 1
            except Exception as e:
                self.logger.error(f"处理文件 {pdf_file.name} 时发生严重错误: {e}")
                failed_count += 1
        
        self.logger.info(f"处理完成! 成功: {processed_count}, 失败: {failed_count}")
    
    def _process_single_paper(self, pdf_file: Path, output_dir: Path) -> bool:
        """处理单个PDF文件"""
        filename = pdf_file.name
        
        # 检查处理记录
        status = self.records.get_status(filename)
        if status == "processed":
            self.logger.info(f"记录显示 {filename} 已处理，跳过")
            return True
            
        if status == "failed":
            self.logger.info(f"--- 重新尝试处理之前失败的文件: {filename} ---")
        else:
            self.logger.info(f"--- 开始处理新文件: {filename} ---")
        
        try:
            # 提取PDF文本
            text = self._extract_text_from_pdf(pdf_file)
            if not text:
                raise ValueError("从PDF提取文本失败")

            # 获取英文标题
            english_title = self.llm_client.get_english_title(text)
            if not english_title:
                raise ValueError("获取英文标题失败")
            self.logger.info(f"获取到英文标题: {english_title}")

            # 翻译为中文
            chinese_title = self.llm_client.translate_title_to_chinese(english_title)
            if not chinese_title:
                raise ValueError("翻译标题为中文失败")
            self.logger.info(f"获取到中文标题: {chinese_title}")

            # 移动并重命名文件
            final_path = self._move_and_rename_file(pdf_file, english_title, chinese_title, output_dir)
            
            if final_path:
                self.records.add_record(filename, "processed", final_path=final_path)
                self.logger.info(f"--- 文件处理成功: {filename} ---")
                return True
            else:
                raise OSError("文件移动/重命名操作失败")

        except Exception as e:
            self.logger.error(f"处理文件 {filename} 时发生错误: {e}")
            self.records.add_record(filename, "failed", error_message=str(e))
            return False
    
    def _extract_text_from_pdf(self, pdf_path: Path) -> Optional[str]:
        """从PDF文件中提取文本（前两页）"""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                for i, page in enumerate(pdf.pages):
                    if i < 2:  # 只提取前两页
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text
                    else:
                        break
                        
            if not text:
                self.logger.warning(f"未能从 {pdf_path} 提取任何文本")
                return None
                
            return text
        except Exception as e:
            self.logger.error(f"提取PDF文本时出错 {pdf_path}: {e}")
            return None
    
    def _move_and_rename_file(self, original_path: Path, english_title: str, chinese_title: str, output_dir: Path) -> Optional[Path]:
        """移动并重命名文件，增强鲁棒性"""
        max_filename_length = 200  # Windows文件名长度限制预留空间
        extension = original_path.suffix
        
        try:
            clean_eng_title = self._clean_filename(english_title)
            clean_chi_title = self._clean_filename(chinese_title)
            
            # 如果清理后的标题为空，使用默认值
            if not clean_eng_title:
                clean_eng_title = "Unknown_Title"
            if not clean_chi_title:
                clean_chi_title = "未知标题"

            # 智能文件名长度控制
            base_filename = f"{clean_eng_title}_{clean_chi_title}"
            
            # 检查总长度并智能截断
            total_length = len(base_filename) + len(extension)
            if total_length > max_filename_length:
                # 计算可用长度（保留中英文各一半）
                available_length = max_filename_length - len(extension) - 1  # 减1用于下划线
                eng_length = available_length // 2 - 1
                chi_length = available_length - eng_length - 1
                
                # 截断标题
                clean_eng_title = self._smart_truncate(clean_eng_title, eng_length)
                clean_chi_title = self._smart_truncate(clean_chi_title, chi_length)
                
                base_filename = f"{clean_eng_title}_{clean_chi_title}"
            
            final_filename = f"{base_filename}{extension}"
            final_filepath = output_dir / final_filename
            
            # 处理文件名冲突
            counter = 1
            while final_filepath.exists():
                self.logger.warning(f"文件名冲突: {final_filepath} 已存在")
                
                # 如果有冲突，进一步缩短标题以添加数字
                if len(base_filename) + len(f"_{counter}") + len(extension) > max_filename_length:
                    # 重新计算基础文件名长度
                    available_length = max_filename_length - len(f"_{counter}") - len(extension) - 1
                    eng_length = available_length // 2 - 1
                    chi_length = available_length - eng_length - 1
                    
                    clean_eng_title = self._smart_truncate(clean_eng_title, eng_length)
                    clean_chi_title = self._smart_truncate(clean_chi_title, chi_length)
                    base_filename = f"{clean_eng_title}_{clean_chi_title}"
                
                final_filename = f"{base_filename}_{counter}{extension}"
                final_filepath = output_dir / final_filename
                counter += 1
                
                if counter > 999:  # 防止无限循环
                    self.logger.error(f"文件名冲突次数过多，跳过文件: {original_path.name}")
                    return None
                    
                self.logger.info(f"尝试使用新文件名: {final_filename}")

            # 确保目标目录存在
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # 移动文件
            shutil.move(str(original_path), str(final_filepath))
            self.logger.info(f"文件已移动至: {final_filepath}")

            return final_filepath
            
        except OSError as e:
            self.logger.error(f"文件移动/重命名失败: {e}")
            # 尝试使用原始文件名移动
            try:
                fallback_path = output_dir / original_path.name
                shutil.move(str(original_path), str(fallback_path))
                self.logger.info(f"使用备用文件名移动成功: {fallback_path}")
                return fallback_path
            except Exception as fallback_e:
                self.logger.error(f"备用移动也失败: {fallback_e}")
                return None
        except Exception as e:
            self.logger.error(f"重命名过程中发生未预期错误: {e}")
            return None
    
    def _clean_filename(self, filename: str) -> str:
        """清理文件名中的非法字符，增强鲁棒性"""
        if not filename:
            return "untitled"
        
        # Unicode规范化，避免不同编码的相同字符
        cleaned = unicodedata.normalize('NFKC', filename)
        
        # 移除换行符、制表符和其他空白字符
        cleaned = re.sub(r'[\\n\\r\\t\\f\\v]', '', cleaned)
        
        # 移除Windows文件系统非法字符
        cleaned = re.sub(r'[\\\\/*?:\"<>|]', '', cleaned)
        
        # 移除控制字符 (ASCII 0-31, 127-159)
        cleaned = re.sub(r'[\\x00-\\x1f\\x7f-\\x9f]', '', cleaned)
        
        # 移除特殊Unicode字符 (零宽字符、软连字符等)
        cleaned = re.sub(r'[\\u200b-\\u200f\\u202a-\\u202e\\u2060-\\u206f\\ufeff]', '', cleaned)
        
        # 移除多余的空格和特殊符号
        cleaned = re.sub(r'\\s+', ' ', cleaned)  # 多个空格替换为一个
        cleaned = re.sub(r'[\\.\\-_]{2,}', '-', cleaned)  # 多个连续的点、下划线、横线替换为一个
        
        # 移除开头和结尾的空格和特殊字符
        cleaned = cleaned.strip(' .-_')
        
        # 如果清理后为空，使用默认名称
        if not cleaned:
            cleaned = "untitled"
            
        return cleaned
    
    def _smart_truncate(self, text: str, max_length: int) -> str:
        """智能截断文本，尽量保持语义完整"""
        if len(text) <= max_length:
            return text
        
        # 如果最大长度太小，直接截断
        if max_length < 10:
            return text[:max_length]
        
        # 尝试在空格处截断，保持单词完整
        truncated = text[:max_length]
        
        # 查找最后一个空格
        last_space = truncated.rfind(' ')
        if last_space > max_length * 0.7:  # 如果空格位置不会太短，就在空格处截断
            truncated = truncated[:last_space]
        
        return truncated

class LLMClient:
    """LLM API客户端"""
    
    def __init__(self, config):
        self.config = config
        self.headers = {
            "Authorization": f"Bearer {config.llm_api_key}",
            "Content-Type": "application/json"
        }

    def _make_request(self, prompt: str, max_retries: Optional[int] = None) -> Optional[str]:
        """向LLM发送请求"""
        if max_retries is None:
            max_retries = self.config.max_retries
            
        payload = {
            "model": self.config.llm_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0
        }

        for attempt in range(max_retries):
            try:
                proxies = {"http": None, "https": None}
                response = requests.post(
                    f"{self.config.llm_api_base}/chat/completions",
                    headers=self.headers, 
                    json=payload, 
                    timeout=self.config.request_timeout, 
                    proxies=proxies
                )
                response.raise_for_status()
                response_data = response.json()
                content = response_data["choices"][0]["message"]["content"].strip()
                return content
            except requests.exceptions.RequestException as e:
                self.logger.error(f"API 请求失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            except (KeyError, IndexError) as e:
                self.logger.error(f"API 响应解析失败 (尝试 {attempt + 1}/{max_retries}): {e}")
                self.logger.error(f"收到的响应内容: {response.text}")
                
            if attempt < max_retries - 1:
                time.sleep(self.config.rate_limit_delay ** attempt)
        return None

    def get_english_title(self, text: str) -> Optional[str]:
        """获取论文的英文标题"""
        prompt = f"Please extract the title of the paper from the following text. The title should be in English. Return only the title itself, without any other text or quotation marks.\n\nText:\n---\n{text[:4000]}"
        return self._make_request(prompt)

    def translate_title_to_chinese(self, title: str) -> Optional[str]:
        """将英文标题翻译为中文"""
        prompt = f"Please translate the following English title into Chinese. Return only the translated title, without any other text or quotation marks.\n\nTitle: \"{title}\""
        return self._make_request(prompt)

class ProcessingRecords:
    """处理记录管理器"""
    
    def __init__(self, records_path: Path, logger):
        self.records_path = records_path
        self.logger = logger
        self.records = self._load_records()

    def _load_records(self) -> Dict:
        """加载处理记录"""
        try:
            if self.records_path.exists() and self.records_path.stat().st_size > 0:
                with open(self.records_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except (IOError, json.JSONDecodeError) as e:
            self.logger.error(f"加载处理记录失败: {e}")
            return {}

    def _save_records(self):
        """保存处理记录"""
        try:
            self.records_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.records_path, 'w', encoding='utf-8') as f:
                json.dump(self.records, f, ensure_ascii=False, indent=4)
        except IOError as e:
            self.logger.error(f"保存处理记录失败: {e}")

    def get_status(self, original_filename: str) -> Optional[str]:
        """获取文件的处理状态"""
        return self.records.get(original_filename, {}).get('status')

    def add_record(self, original_filename: str, status: str, final_path: Optional[Path] = None, error_message: Optional[str] = None):
        """添加处理记录"""
        self.records[original_filename] = {
            "status": status,
            "final_path": str(final_path) if final_path else None,
            "error": error_message,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self._save_records()

def main():
    """主函数"""
    try:
        organizer = PaperOrganizer()
        organizer.process_all_papers()
    except Exception as e:
        print(f"程序执行失败: {e}")

if __name__ == "__main__":
    main()