"""
文献推荐模块
功能：从现有文献中挖掘相关参考文献推荐
输入：已处理的PDF文献 (data/01_organized 或 data/02_analyzed)
输出：推荐文献报告 (data/reports)
"""

import os
import logging
import json
import time
import pandas as pd
import pdfplumber
import requests
import warnings
from pathlib import Path
from typing import Dict, List, Optional, Any

from config import config

# 抑制pdfminer的警告信息
warnings.filterwarnings("ignore", category=UserWarning, module="pdfminer")
logging.getLogger("pdfminer").setLevel(logging.ERROR)
logging.getLogger("pdfminer.pdfinterp").setLevel(logging.ERROR)
logging.getLogger("pdfminer.pdfpage").setLevel(logging.ERROR)

class PaperFinder:
    """文献推荐器"""
    
    def __init__(self):
        self.config = config
        self.logger = self.config.setup_logging("finder")
        self.llm_client = LLMClient(self.config)
        
    def find_recommendations(self, source_dir: Optional[str] = None):
        """从文献中查找推荐参考文献"""
        # 确定输入目录
        if source_dir:
            input_dir = Path(source_dir)
        else:
            # 默认使用已分析的文献目录
            input_dir = self.config.analyzed_papers_dir
            
        if not input_dir.exists():
            self.logger.error(f"输入目录不存在: {input_dir}")
            return
            
        # 收集所有PDF文件（包括子目录）
        pdf_files = list(input_dir.rglob("*.pdf"))
        if not pdf_files:
            self.logger.info(f"在 {input_dir} 中没有找到PDF文件")
            return
            
        self.logger.info(f"找到 {len(pdf_files)} 个PDF文件进行推荐分析")
        
        all_recommendations = []
        
        for pdf_file in pdf_files:
            self.logger.info(f"--- 开始处理文件: {pdf_file.name} ---")
            
            # 提取文本
            full_text = self._extract_text_from_pdf(pdf_file)
            if not full_text:
                continue
            
            # 获取推荐
            recommendations = self.llm_client.get_recommendations(full_text, pdf_file.name)
            
            if recommendations:
                for rec in recommendations:
                    all_recommendations.append({
                        "推荐的参考文献标题": rec.get("recommended_paper_title"),
                        "来源文献": pdf_file.name,
                        "来源文献路径": str(pdf_file.relative_to(self.config.data_root)),
                        "来源文献中的描述": rec.get("source_paper_context"),
                        "推荐理由 (为何相关)": rec.get("relevance_reason"),
                        "处理时间": time.strftime("%Y-%m-%d %H:%M:%S")
                    })
                    
                self.logger.info(f"从 {pdf_file.name} 中成功挖掘到 {len(recommendations)} 条推荐")
            else:
                self.logger.warning(f"未能从 {pdf_file.name} 中解析出推荐内容")
            
            time.sleep(self.config.rate_limit_delay)
        
        # 生成报告
        if all_recommendations:
            self._generate_recommendation_report(all_recommendations)
        else:
            self.logger.warning("处理完成，但没有找到任何可推荐的参考文献")
    
    def _extract_text_from_pdf(self, pdf_path: Path) -> Optional[str]:
        """从PDF文件中提取完整文本"""
        text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                        
            self.logger.info(f"成功从 {pdf_path.name} 提取 {len(text)} 字符")
            return text
        except Exception as e:
            self.logger.error(f"提取PDF文本时出错 {pdf_path}: {e}")
            return None
    
    def _generate_recommendation_report(self, recommendations: List[Dict]):
        """生成推荐文献报告"""
        output_excel = self.config.recommendation_report_path
        
        # 创建DataFrame
        df = pd.DataFrame(recommendations)
        
        # 确保输出目录存在
        output_excel.parent.mkdir(parents=True, exist_ok=True)
        
        # 导出到Excel
        df.to_excel(output_excel, index=False, engine='openpyxl')
        self.logger.info(f"成功！已生成推荐文献报告: {output_excel}")
        
        # 同时保存JSON格式的详细数据
        output_json = output_excel.with_suffix('.json')
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(recommendations, f, ensure_ascii=False, indent=4)
        self.logger.info(f"同时保存了JSON格式报告: {output_json}")

class LLMClient:
    """LLM API客户端"""
    
    def __init__(self, config):
        self.config = config
        self.headers = {
            "Authorization": f"Bearer {config.llm_api_key}",
            "Content-Type": "application/json"
        }
        self.logger = logging.getLogger("finder.llm_client")
        
        # 构建API端点URL
        endpoint_url = config.llm_api_base
        if endpoint_url.endswith('/'):
            endpoint_url = endpoint_url[:-1]
        if not endpoint_url.endswith('/chat/completions'):
            endpoint_url = f"{endpoint_url}/chat/completions"
        self.endpoint_url = endpoint_url

    def get_recommendations(self, text: str, filename: str) -> Optional[List[Dict]]:
        """从文献中获取推荐参考文献"""
        prompt = f"""
        你是一位顶尖的金融科技研究助理。你的任务是为我正在撰写的一篇关于"大语言模型(LLM) Agent在金融情感分析中的应用"的综述文章，从我提供的一篇现有文献中寻找有价值的参考文献。

        我的综述主要关注以下三个核心问题：
        1.  **Why Agents**: 为什么需要使用Agent技术进行金融情感分析？
        2.  **Agent Types**: 目前有哪些主流的Agent架构或类型被应用？
        3.  **Opportunities & Challenges**: 使用Agent带来了哪些机遇和挑战？

        **你的任务 (请严格遵循以下流程)**:
        1.  **第一步：寻找关键引用句**。请先通读下面这篇文献的正文，找出那些直接引用了其他文献、并且其内容与我上述三个核心问题高度相关的句子。
        2.  **第二步：匹配参考文献**。对于你找到的每一个关键引用句，请去文末的参考文献列表中，找到它所对应的完整参考文献标题。
        3.  **第三步：输出推荐理由**。请为每一个匹配到的参考文献，简要说明它为何对我的综述有价值，请关联到我的三个核心问题之一。

        **输出格式**:
        请严格以JSON数组的格式返回你的分析结果。数组中的每个对象代表一篇你推荐的参考文献，严格使用中文输出，并包含以下三个键：
        - `recommended_paper_title`: 你在第二步中匹配到的参考文献的完整标题。
        - `source_paper_context`: 你在第一步中找到的那个"关键引用句"的原文。
        - `relevance_reason`: 精准地解释为什么这篇参考文献对我的综述有价值，请关联到我的三个核心问题之一。

        **现有文献全文**:
        ---
        {text[:100000]}  # 限制长度以避免超出上下文窗口
        ---

        请直接输出JSON数组，不要包含任何额外的解释、代码标记或开场白。
        """
        
        payload = {
            "model": self.config.llm_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,
            "response_format": {"type": "json_object"}
        }
        
        for attempt in range(self.config.max_retries):
            try:
                proxies = {"http": None, "https": None}
                response = requests.post(
                    self.endpoint_url,
                    headers=self.headers, 
                    json=payload, 
                    timeout=self.config.request_timeout, 
                    proxies=proxies
                )
                response.raise_for_status()
                
                response_data = response.json()
                content_str = response_data["choices"][0]["message"]["content"].strip()
                
                # 清理可能的markdown标记
                if content_str.startswith("```json"):
                    content_str = content_str[7:-3].strip()
                
                # 解析JSON
                try:
                    recommendations = json.loads(content_str)
                    if isinstance(recommendations, list):
                        return recommendations
                    else:
                        self.logger.warning(f"返回的不是数组格式: {type(recommendations)}")
                        return []
                except json.JSONDecodeError as e:
                    self.logger.error(f"JSON解析失败: {e}")
                    self.logger.error(f"原始内容: {content_str[:500]}")
                    return []
                    
            except Exception as e:
                self.logger.error(f"LLM API请求失败 (尝试 {attempt + 1}/{self.config.max_retries}): {e}")
                if attempt < self.config.max_retries - 1:
                    time.sleep(self.config.rate_limit_delay ** attempt)
                    
        return None

def main():
    """主函数"""
    import sys
    
    try:
        finder = PaperFinder()
        
        # 支持命令行参数指定输入目录
        source_dir = sys.argv[1] if len(sys.argv) > 1 else None
        
        if source_dir:
            print(f"使用指定的输入目录: {source_dir}")
        else:
            print("使用默认输入目录: 已分析的文献目录")
            
        finder.find_recommendations(source_dir)
        
    except Exception as e:
        print(f"程序执行失败: {e}")

if __name__ == "__main__":
    main()