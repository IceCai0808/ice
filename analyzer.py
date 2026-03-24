"""
DeepSeek API 调用模块
"""
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class DeepSeekAnalyzer:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        self.model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        self.client = None
        if self.api_key and self.api_key != "your_api_key_here":
            self.client = OpenAI(
                api_key=self.api_key,
                base_url="https://api.deepseek.com"
            )
    
    def is_configured(self) -> bool:
        """检查API是否已配置"""
        return self.client is not None and bool(self.api_key)
    
    def analyze_script(self, script: str, scoring_result: dict) -> dict:
        """调用DeepSeek API进行深度分析"""
        if not self.is_configured():
            return {
                "success": False,
                "error": "API未配置或Key无效"
            }
        
        dimension_scores = scoring_result["dimension_scores"]
        violations = scoring_result.get("violations", [])
        red_flags = scoring_result.get("red_flags", [])
        
        violations_text = "\n".join([f"- {v['name']}: {v['found_keywords']}" for v in violations]) if violations else "无明显违规项"
        red_flags_text = "\n".join([f"- {flag}" for flag in red_flags]) if red_flags else "无高风险提示"
        
        prompt = f"""你是一位资深的短视频内容审核专家，专门评估股票/财经类短视频文案。

## 用户文案
{script}

## 基础打分结果
- 完播与结构设计：{dimension_scores.get('完播与结构设计', 0)}分
- 专业逻辑：{dimension_scores.get('专业逻辑', 0)}分
- 人设与文风：{dimension_scores.get('人设与文风', 0)}分
- 合规安全：{dimension_scores.get('合规安全', 0)}分
- 总分：{scoring_result['total_score']}分

## 违规项（如有）
{violations_text}

## 风险提示（如有）
{red_flags_text}

## 你的任务
请根据以上信息，生成一份详细的优化建议报告，格式如下：

### 💡 优化建议（游资视角）

**1. 开头（钩子）怎么改更抓人？**
[分析当前开头的优劣，给出具体优化建议，要求能在前3秒建立冲突或共鸣]

**2. 中间结构如何优化？**
[指出逻辑推进问题，建议增加哪些小钩子或转折；同时考虑3分钟时长，是否需要压缩或扩展某部分]

**3. 结尾如何留钩子并引导互动？**
[如何设计提问、号召，既合规又能激发互动]

**4. 时长适配建议**
[评估当前文案口播预估时长（按每分钟400字计算），若超时建议删减冗余，若不足建议补充案例或观点]

**5. 人设强化点**
[哪些地方可以更突出游资犀利风格？给出具体语言建议]

### 🔥 游资风改写版
[在此处输出全文改写后的版本。要求：短句为主，犀利接地气，直击人性弱点，同时符合合规要求，有个人风格。建议使用口语化标点（如省略号、破折号、空格）增强节奏感。确保改写后文案口播时长在2分30秒到3分30秒之间。]

请用Markdown格式输出报告。"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "你是一位资深的短视频内容审核专家，专门评估股票/财经类短视频文案。你的风格专业、犀利、实战派，善于发现文案中的问题并给出接地气的优化建议。"
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=3000
            )
            
            content = response.choices[0].message.content
            
            analysis_result = {
                "success": True,
                "content": content,
                "optimization_suggestions": self._extract_section(content, "优化建议"),
                "rewritten_script": self._extract_section(content, "游资风改写版")
            }
            
            return analysis_result
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _extract_section(self, content: str | None, section_name: str) -> str:
        """提取报告中的特定章节"""
        if not content:
            return ""
        lines = content.split("\n")
        result = []
        capture = False
        heading_level = 0
        
        for line in lines:
            if section_name in line:
                capture = True
                heading_level = len(line) - len(line.lstrip("#"))
                result.append(line)
                continue
            
            if capture:
                if line.strip().startswith("#") and line.startswith("#" * (heading_level + 1)):
                    break
                result.append(line)
        
        return "\n".join(result).strip()
