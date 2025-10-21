"""
文献分析模块
功能：深度分析文献内容并生成结构化分析报告
输入：整理后的PDF文件 (data/01_organized)
输出：分类后的PDF文件 (data/02_analyzed)、分析报告 (data/reports)、缓存文件 (cache)
"""

import os
import logging
import json
import time
import shutil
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

class PaperAnalyzer:
    """文献分析器"""
    
    def __init__(self):
        self.config = config
        self.logger = self.config.setup_logging("analyzer")
        self.llm_client = LLMClient(self.config)
        
        # 综述大纲
        self.survey_outline = self._load_survey_outline()
        
    def _load_survey_outline(self) -> str:
        """加载综述大纲"""
        return """
# 综述大纲：LLM Agent在金融情感分析中的应用

**核心研究问题 (RQ)**: 大语言模型（LLM）驱动的Agent如何被构建用于金融情感分析，其主流框架、评测方法、核心挑战与未来发展方向是什么？

### **第一部分：Agentic范式：从被动处理到主动推理的跃迁**

* **引言**：本部分旨在阐明，金融情感分析正从传统的、被动的NLP处理管道（Pipeline）模式，向一个由LLM驱动的、主动的**Agentic范式**演进。我们将论述这种范式的核心区别，并提出**BDMA（背景-决策-记忆-行动）**框架，用以解构Agent何以实现这种跃迁。

* **1.1 从"数据管道"到"主动探索"：Agent与环境的交互**
  * **传统范式**：模型被动接收预处理好的数据集。
  * **Agentic范式**：Agent作为主动的实体，通过**调用外部工具（Tools）** 动态地与信息环境交互，以解决金融领域特有的数据源问题。这标志着从**被动数据处理**到**主动信息获取**的根本转变。
    * **关键技术**：实时API集成（财经新闻、社交媒体）、结构化数据查询（财报、股价）、网络信息检索等。

* **1.2 从"模式识别"到"链式推理"：Agent的决策核心**
  * **传统范式**：模型（如BERT）主要执行特定的模式识别任务（如情感分类）。
  * **Agentic范式**：Agent的核心是**推理（Reasoning）**。它能够将一个复杂的分析目标（如"评估某公司财报的市场反应"）分解为一系列逻辑步骤，并进行**链式思考（Chain-of-Thought）** 或 **推理-行动循环（ReAct）**。
    * **关键技术**：细粒度情感分析、因果推断、反事实推理、噪声数据清洗与交叉验证。

* **1.3 从"无状态处理"到"情境感知"：Agent的记忆机制**
  * **传统范式**：模型通常是无状态的，对历史信息没有记忆。
  * **Agentic范式**：Agent通过内置的**记忆（Memory）** 模块来维持状态和上下文，从而理解事件的长期影响和短期动态。
    * **关键技术**：短期工作记忆（上下文维持）、长期经验记忆（基于向量数据库的知识沉淀与反思）。

* **1.4 从"单一输出"到"自主行动"：Agent的目标导向**
  * **传统范式**：模型的输出是预定义的（如一个分类标签）。
  * **Agentic范式**：Agent是目标驱动的，其**行动（Action）** 是为了完成最终目标而自主规划的结果。
    * **关键技术**：生成结构化报告、自然语言摘要、触发预警信号、甚至在模拟环境中执行交易。

### **第二部分：主流金融情感分析Agent的架构分类**

* **引言**：基于Agent的内在认知复杂度和外在组织结构，我们将现有工作分为以下两大类，并进一步细分其具体实现。

* **2.1 按认知架构分类 (Classification by Cognitive Architecture)**
    * **2.1.1 规划式智能体 (Planning Agents)**：这类Agent的核心是任务分解与规划能力。它们接收一个高层目标，并自主生成一个行动计划来完成它。这是Agent自主性的基础。
    * **2.1.2 反思与记忆增强智能体 (Reflective & Memory-Enhanced Agents)**：这类Agent超越了简单的"思考-行动"循环，引入了自我批判和反思机制。它们能够评估自己的行动结果，并从成功或失败的经验中学习，动态更新其记忆和未来策略。

* **2.2 按社会组织结构分类 (Classification by Social Structure)**
    * **2.2.1 单智能体系统 (Single-Agent Systems)**：由一个独立的Agent完成从数据收集到最终分析的所有任务。
    * **2.2.2 多智能体系统 (Multi-Agent Systems - MAS)**：通过引入多个Agent的交互来解决单一Agent无法处理的复杂问题，其交互模式多种多样：
        * **合作式 (Cooperative MAS)**
        * **对抗式 (Adversarial MAS)**
        * **层级式 (Hierarchical MAS)**
        * **市场模拟式 (Market Simulation MAS)**

### **第三部分：评测方法与优化路径**

* **3.1 评测的困境：超越传统NLP指标**
    * 传统情感分析指标（准确率、F1值）的局限性：无法衡量Agent的推理过程、工具使用效率和决策质量。

* **3.2 Agent基础能力的评测**
    * **推理能力**：评估Agent对复杂金融事件的逻辑分解和因果判断能力。
    * **工具使用**：衡量Agent能否在正确的时间、以正确的参数调用正确的外部工具。
    * **鲁棒性**：测试Agent在面对信息噪声、数据冲突或对抗性攻击时的表现。

* **3.3 Agent在金融任务中的表现评测**
    * **模拟回测**：将Agent的分析结果转化为交易策略，在历史数据上进行回测，评估其盈利能力（Alpha）。
    * **报告质量**：邀请金融专家对Agent生成的分析报告进行人工评估（人类偏好测试）。

* **3.4 多智能体系统（MAS）的评测**
    * **协作效率**：衡量多智能体之间信息传递和达成共识的效率。
    * **涌现行为**：观察和分析在市场模拟中，由大量Agent交互而产生的宏观市场现象。

* **3.5 优化路径**
    * **Prompt工程与角色设计**：通过优化指令和角色设定来提升Agent的特定能力。
    * **记忆与反思机制**：引入更高效的记忆检索和自我纠错机制来优化长期表现。
    * **模型微调**：在高质量的金融语料和Agent行动轨迹数据上对底层LLM进行微调。

### **第四部分：核心挑战与未来工作**

* **4.1 核心挑战**
    * **事实性与幻觉**：Agent产生与事实不符的信息（幻觉）在金融领域是致命的，如何确保事实准确性是首要挑战。
    * **评测基准的缺失**：目前缺乏针对金融Agent的标准化、可复现的评测数据集和环境。
    * **成本与可扩展性**：运行复杂的、尤其是多智能体系统的成本高昂，限制了其大规模应用。
    * **可解释性与安全性**：Agent的决策过程如"黑箱"，难以审计和解释，存在安全风险。
    * **市场适应性**：金融市场是动态变化的，如何让Agent持续学习并适应新的市场范式是一个巨大挑战。

* **4.2 未来工作展望**
    * **领域专用模型**：开发更小、更高效、在金融领域深度优化的专用LLM作为Agent的"大脑"。
    * **可解释AI（XAI）的融合**：研究如何让Agent的推理过程透明化，为决策提供可信的解释。
    * **标准化评测框架**：构建开放的金融Agent评测平台和基准测试，推动领域发展。
    * **人机协同**：探索Agent如何作为人类分析师的"智能副驾驶"，而非完全替代，以实现最佳协同效应。
    * **伦理与监管**：研究自主Agent在金融市场中可能带来的倫理风险和监管挑战。
"""
    
    def analyze_all_papers(self):
        """分析所有文献文件"""
        input_dir = self.config.organized_papers_dir
        output_excel = self.config.analysis_report_path
        
        # 获取所有PDF文件
        pdf_files = list(input_dir.glob("*.pdf"))
        if not pdf_files:
            self.logger.info("没有找到待分析的PDF文件")
            return
            
        self.logger.info(f"找到 {len(pdf_files)} 个PDF文件进行分析")
        
        # 阶段1: 分析与缓存
        self.logger.info("--- 阶段 1: 检查并分析新论文 ---")
        self._analyze_and_cache_papers(pdf_files)
        
        # 阶段2: 整合与文件操作
        self.logger.info("--- 阶段 2: 整合所有分析结果并执行文件操作 ---")
        all_papers_data = self._integrate_and_organize_papers()
        
        # 阶段3: 生成Excel报告
        self.logger.info("--- 阶段 3: 生成Excel报告 ---")
        self._generate_excel_report(all_papers_data, output_excel)
    
    def _analyze_and_cache_papers(self, pdf_files: List[Path]):
        """分析文献并缓存结果"""
        total_files = len(pdf_files)
        
        for index, pdf_file in enumerate(pdf_files, 1):
            cache_file_path = self.config.cache_dir / f"{pdf_file.stem}.json"
            
            # 检查是否已缓存
            if cache_file_path.exists():
                self.logger.info(f"({index}/{total_files}) '{pdf_file.name}' 已缓存，跳过分析")
                continue

            self.logger.info(f"--- ({index}/{total_files}) 正在分析: {pdf_file.name} ---")
            
            # 提取文本
            paper_text = self._extract_text_from_pdf(pdf_file)
            if not paper_text:
                self.logger.warning(f"无法从 {pdf_file.name} 提取文本，跳过")
                continue

            # 分析文献
            analysis = self.llm_client.analyze_paper(paper_text, self.survey_outline)
            
            if analysis:
                analysis['pdf_path'] = str(pdf_file)
                
                try:
                    with open(cache_file_path, 'w', encoding='utf-8') as f:
                        json.dump(analysis, f, ensure_ascii=False, indent=4)
                    self.logger.info(f"成功分析并缓存: '{analysis.get('paper_title', 'N/A')}'")
                except Exception as e:
                    self.logger.error(f"写入JSON缓存失败 {cache_file_path}: {e}")

                time.sleep(self.config.rate_limit_delay)
            else:
                self.logger.warning(f"分析失败: {pdf_file.name}")
                time.sleep(1)
    
    def _extract_text_from_pdf(self, pdf_path: Path) -> Optional[str]:
        """从PDF文件中提取文本"""
        text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                        
            if not text.strip():
                self.logger.warning(f"无法从 {pdf_path} 中提取任何文本，可能是图片PDF")
                return None
                
            return text
        except Exception as e:
            self.logger.error(f"提取PDF文本时出错 {pdf_path}: {e}")
            return None
    
    def _integrate_and_organize_papers(self) -> List[Dict]:
        """整合分析结果并组织文件"""
        all_papers_data = []
        
        # 获取所有缓存文件
        json_files = list(self.config.cache_dir.glob("*.json"))
        
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    analysis = json.load(f)
                
                all_papers_data.append(analysis)
                
                # 复制PDF文件到对应分类目录
                pdf_path_str = analysis.get('pdf_path')
                if not pdf_path_str:
                    self.logger.warning(f"在 {json_file.name} 中找不到 'pdf_path'")
                    continue
                
                pdf_path = Path(pdf_path_str)
                if not pdf_path.exists():
                    self.logger.warning(f"PDF文件不存在: {pdf_path}")
                    continue
                
                self._copy_to_category_folders(pdf_path, analysis)
                
            except Exception as e:
                self.logger.error(f"处理缓存文件 {json_file.name} 时出错: {e}")
        
        return all_papers_data
    
    def _copy_to_category_folders(self, pdf_path: Path, analysis: Dict):
        """将PDF文件复制到对应的分类文件夹"""
        categories = analysis.get('categorization', [])
        placed_folders = set()
        
        if categories:
            for cat in categories:
                if not isinstance(cat, str):
                    continue
                
                cat_stripped = cat.strip()
                target_dir = self.config.get_analysis_category_dir(cat_stripped)
                
                if target_dir not in placed_folders:
                    target_path = target_dir / pdf_path.name
                    shutil.copy2(pdf_path, target_path)
                    placed_folders.add(target_dir)
                    self.logger.info(f"已将 '{pdf_path.name}' 归类到 '{target_dir.name}'")
        
        if not placed_folders:
            # 如果没有分类，放入Uncategorized目录
            target_dir = self.config.analysis_subdirs["uncategorized"]
            target_path = target_dir / pdf_path.name
            shutil.copy2(pdf_path, target_path)
            self.logger.warning(f"未能自动归类 '{pdf_path.name}'，已放入 'Uncategorized' 文件夹")
    
    def _generate_excel_report(self, all_papers_data: List[Dict], output_excel: Path):
        """生成Excel分析报告"""
        if not all_papers_data:
            self.logger.warning("处理完成，但没有生成任何分析数据")
            return
            
        # 创建DataFrame
        df = pd.DataFrame(all_papers_data)
        
        # 定义列顺序
        column_order_original = [
            'paper_title', 'pdf_path', 'paper_type', 'keywords_zh', 'relevance_score',
            'categorization', 'justification', 'summary', 'quotable_sentence',
            'methodology', 'datasets_and_metrics', 'strengths', 'limitations',
            'novel_contributions'
        ]
        
        # 重命名列为中文
        column_rename_map = {
            'paper_title': '论文标题',
            'pdf_path': 'PDF路径',
            'paper_type': '论文类型',
            'keywords_zh': '中文关键词',
            'relevance_score': '相关性评分',
            'categorization': '大纲归类',
            'justification': '归类理由',
            'summary': '核心摘要',
            'quotable_sentence': '核心金句',
            'methodology': '方法论',
            'datasets_and_metrics': '数据集与指标',
            'strengths': '主要优点',
            'limitations': '局限性',
            'novel_contributions': '创新贡献'
        }
        
        # 重新排序列
        existing_cols_original = [col for col in column_order_original if col in df.columns]
        df = df[existing_cols_original]
        df.rename(columns=column_rename_map, inplace=True)
        
        # 导出到Excel
        output_excel.parent.mkdir(parents=True, exist_ok=True)
        df.to_excel(output_excel, index=False, engine='openpyxl')
        self.logger.info(f"成功！分析报告已生成: {output_excel}")

class LLMClient:
    """LLM API客户端"""
    
    def __init__(self, config):
        self.config = config
        self.headers = {
            "Authorization": f"Bearer {config.llm_api_key}",
            "Content-Type": "application/json"
        }
        self.logger = logging.getLogger("analyzer.llm_client")
        
        # 构建API端点URL
        endpoint_url = config.llm_api_base
        if endpoint_url.endswith('/'):
            endpoint_url = endpoint_url[:-1]
        if not endpoint_url.endswith('/chat/completions'):
            endpoint_url = f"{endpoint_url}/chat/completions"
        self.endpoint_url = endpoint_url
        
        self.logger.info(f"LLM 客户端已初始化，目标端点: {self.endpoint_url}")

    def analyze_paper(self, paper_text: str, survey_outline: str) -> Optional[Dict]:
        """分析文献内容"""
        # 截断文本以防止超出上下文窗口
        truncated_text = paper_text[:1048570]
        
        prompt = f"""
        你是一位顶尖的金融科技研究助理。我的任务是撰写一篇关于"LLM Agent在金融情感分析中的应用"的综述。
        
        **我的综述大纲如下**:
        ---
        {survey_outline}
        ---

        **你的任务**:
        请仔细阅读下面提供的这篇文献的**全文文本**（注意：可能因长度限制被截断），并从多个角度进行深度拆解分析，为我生成一份可以直接用于写作的"文献情报卡片"。

        **输出格式**:
        请严格以一个单独的、完整的JSON对象的格式返回你的分析结果。不要包含任何额外的解释、代码标记或开场白。
        
        **格式化规则**: 所有键的值都**必须**使用简体中文撰写，除非该键被特别注明（例如 'quotable_sentence'）。

        **JSON 结构 (请严格遵守此顺序和要求)**:
        {{
            "paper_title": "论文的完整标题（保留原始英文标题，如果能翻译，请提供中文翻译）",
            "paper_type": "论文类型（例如: '实证研究', '综述', '方法论提出', '案例研究'）（必须为中文）",
            "keywords_zh": "一个包含 5-8 个最能代表论文核心的中文关键词的字符串列表（例如：['多智能体', '金融情感', 'ReAct', '回测']）。",
            
            "relevance_score": "一个 1-5 的数字（整数），5为最高。代表这篇论文与我的综述大纲的整体相关程度。",
            "categorization": [
                "一个字符串列表（List of Strings）。此字段**必须至少包含一个**我大纲中的具体章节标题。如果论文内容非常宽泛，请将其归类到最合适的概览性章节（例如 '第一部分：Agentic范式...' 或 '第四部分：核心挑战与未来工作'）。**绝不能返回空列表**。"
            ],
            "justification": "详细解释为什么这篇论文适合被分到你选择的每一个章节，并说明它能如何支撑该章节的论点。（必须为中文）",
            
            "summary": "对论文核心贡献的3-4句话总结（必须为中文）",
            "quotable_sentence": "从论文中直接摘录一句最能体现其核心思想或贡献的英文"金句"（此字段应为英文）",

            "methodology": "对论文关键方法论或框架的描述（必须为中文）",
            "datasets_and_metrics": "论文使用了哪些关键数据集、评测环境和核心性能指标？（必须为中文）",
            "strengths": "这篇论文最突出的贡献或优点是什么？（例如：理论创新、实验效果好、方法新颖等）（必须为中文）",
            "limitations": "这篇论文存在哪些局限性、弱点或未解决的问题？（这对我的综述至关重要）（必须为中文）",

            "novel_contributions": "（可选）论文中提出的、超出我大纲范围但非常有启发性的新观点。如果没有，则返回 'None'。（必须为中文）"
        }}

        **现有文献全文 (截断)**:
        ---
        {truncated_text}
        ---

        请直接输出JSON对象。
        """
        
        payload = {
            "model": self.config.llm_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,
            "response_format": {"type": "json_object"}
        }
        
        content_str = None  # 在循环外初始化变量
        response = None     # 在循环外初始化变量
        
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
                
                response_json = response.json()
                
                if "choices" not in response_json or not response_json["choices"]:
                    raise ValueError("API 响应中缺少 'choices' 字段")
                    
                content_str = response_json["choices"][0]["message"]["content"].strip()
                
                # 清理可能的markdown标记
                if content_str.startswith("```json"):
                    content_str = content_str[7:-3].strip()
                
                parsed_json = json.loads(content_str)
                
                # 验证关键字段
                if 'paper_title' not in parsed_json or 'categorization' not in parsed_json or 'relevance_score' not in parsed_json:
                    raise ValueError("返回的JSON缺少关键字段 'paper_title', 'categorization' 或 'relevance_score'")
                if not parsed_json['categorization']:
                    raise ValueError("返回的JSON 'categorization' 字段不能为空列表")
                    
                return parsed_json
                
            except Exception as e:
                self.logger.error(f"LLM API请求或JSON解析失败 (尝试 {attempt + 1}/{self.config.max_retries}): {e}")
                if response is not None:
                    self.logger.error(f"失败的原始响应内容 (部分): {response.text[:500]}")
                elif content_str is not None:
                    self.logger.error(f"无法解析的JSON字符串 (部分): {content_str[:500]}")
                    
                if attempt < self.config.max_retries - 1:
                    time.sleep(self.config.rate_limit_delay ** attempt)
                    
        return None

def main():
    """主函数"""
    try:
        analyzer = PaperAnalyzer()
        analyzer.analyze_all_papers()
    except Exception as e:
        print(f"程序执行失败: {e}")

if __name__ == "__main__":
    main()