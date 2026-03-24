"""
短视频文案打分引擎
"""
import re
from typing import Dict, List, Tuple
from rules import SCORING_RULES, get_dimension_score_label, get_overall_evaluation


class ScriptScorer:
    def __init__(self, script_text: str):
        self.script = script_text
        self.results = {}
        self.violations = []
    
    def analyze(self) -> Dict:
        """执行完整分析"""
        self._analyze_structure()
        self._analyze_logic()
        self._analyze_persona()
        self._analyze_compliance()
        return self._generate_report()
    
    def _analyze_structure(self):
        """分析完播与结构设计维度"""
        dimension = SCORING_RULES["完播与结构设计"]
        total_score = 0
        details = []
        
        script_lower = self.script.lower()
        
        for criterion in dimension["criteria"]:
            score = 0
            reason = []
            
            name = criterion["name"]
            max_score = criterion["max_score"]
            keywords = criterion.get("keywords", [])
            
            if name == "钩子设计（前3秒）":
                first_30_chars = self.script[:30] if len(self.script) >= 30 else self.script
                hook_keywords = ["亏", "亏钱", "踏空", "错过", "后悔", "暴涨", "暴跌", "涨停", "跌停"]
                hook_count = sum(1 for kw in hook_keywords if kw in first_30_chars)
                if hook_count >= 2:
                    score = max_score
                    reason.append("开头有强痛点/利益钩子")
                elif hook_count >= 1:
                    score = max_score * 0.7
                    reason.append("开头有一定吸引力")
                else:
                    score = max_score * 0.3
                    reason.append("开头缺少强痛点或利益点")
            
            elif name == "时长适配":
                char_count = len(self.script)
                word_count = len(self.script.replace(" ", ""))
                if 600 <= word_count <= 1200:
                    score = max_score
                    reason.append(f"字数{word_count}符合3分钟口播")
                elif word_count < 600:
                    score = max_score * 0.6
                    reason.append(f"字数{word_count}偏少，可能内容不足")
                else:
                    score = max_score * 0.7
                    reason.append(f"字数{word_count}较多，需注意节奏")
            
            elif name == "结构递进":
                transition_words = ["但是", "然而", "其实", "真相是", "更重要的是", "所以", "因此"]
                transition_count = sum(self.script.count(w) for w in transition_words)
                question_count = self.script.count("？") + self.script.count("?")
                if transition_count >= 3 and question_count >= 1:
                    score = max_score
                    reason.append(f"有{transition_count}个转折和{question_count}个悬念")
                elif transition_count >= 2:
                    score = max_score * 0.7
                    reason.append("有基本结构递进")
                else:
                    score = max_score * 0.4
                    reason.append("结构较平淡，缺乏递进")
            
            elif name == "人设贯穿":
                persona_keywords = ["我", "我们", "实战", "老司机", "见过", "经验", "市场"]
                persona_count = sum(1 for kw in persona_keywords if kw in script_lower)
                first_person = self.script.startswith("我") or self.script.startswith("我们")
                if persona_count >= 4 and first_person:
                    score = max_score
                    reason.append("人设贯穿始终，有代入感")
                elif persona_count >= 2:
                    score = max_score * 0.6
                    reason.append("有一定人设但不够突出")
                else:
                    score = max_score * 0.3
                    reason.append("人设较弱，缺乏个人风格")
            
            elif name == "互动引导（结尾）":
                interaction_keywords = ["你怎么看", "你觉得", "评论区", "点赞", "关注", "说说", "留言", "同意"]
                has_interaction = any(kw in self.script for kw in interaction_keywords)
                ends_with_question = self.script.strip()[-1] in ["？", "?"]
                if has_interaction and ends_with_question:
                    score = max_score
                    reason.append("结尾有明确互动引导")
                elif has_interaction or ends_with_question:
                    score = max_score * 0.6
                    reason.append("有一定互动设计")
                else:
                    score = max_score * 0.3
                    reason.append("缺少互动引导")
            
            elif name == "节奏把控":
                exclamation_count = self.script.count("！")
                question_count = self.script.count("？") + self.script.count("?")
                ellipsis_count = self.script.count("...")
                short_sentences = len(re.findall(r'[^。！？\n]{1,15}[。！？\n]', self.script))
                total_sentences = len(re.findall(r'[。！？\n]', self.script)) or 1
                short_ratio = short_sentences / total_sentences
                
                if short_ratio >= 0.5 and (exclamation_count + question_count) >= 2:
                    score = max_score
                    reason.append("节奏感强，适合短视频")
                elif short_ratio >= 0.3:
                    score = max_score * 0.7
                    reason.append("节奏基本合适")
                else:
                    score = max_score * 0.5
                    reason.append("句子偏长，节奏感不足")
            
            total_score += score
            details.append({
                "name": name,
                "score": int(score),
                "max_score": max_score,
                "reason": "；".join(reason) if reason else criterion["description"]
            })
        
        self.results["完播与结构设计"] = {
            "score": int(total_score),
            "details": details
        }
    
    def _analyze_logic(self):
        """分析专业逻辑维度"""
        dimension = SCORING_RULES["专业逻辑"]
        total_score = 0
        details = []
        
        script_lower = self.script.lower()
        
        for criterion in dimension["criteria"]:
            score = 0
            reason = []
            name = criterion["name"]
            max_score = criterion["max_score"]
            
            if name == "短线逻辑自洽":
                logic_words = ["所以", "因此", "导致", "因为", "造成", "所以说"]
                logic_count = sum(self.script.count(w) for w in logic_words)
                
                if logic_count == 0:
                    score = max_score * 0.5
                    reason.append("缺少逻辑连接词")
                elif logic_count <= 3:
                    score = max_score * 0.7
                    reason.append("逻辑表达适度")
                else:
                    score = max_score * 0.85
                    reason.append("逻辑论证充分")
                
                if any(kw in script_lower for kw in ["情绪", "题材", "筹码", "资金", "主力", "散户"]):
                    score = min(score + max_score * 0.1, max_score)
                    reason.append("涉及专业概念")
            
            elif name == "表达准确性":
                issues = []
                
                if re.search(r'[a-zA-Z]{10,}', self.script):
                    issues.append("可能有长串英文")
                
                quote_mismatch = self.script.count(""") != self.script.count(""")
                if quote_mismatch:
                    issues.append("引号不匹配")
                
                bracket_mismatch = self.script.count("(") != self.script.count(")")
                if bracket_mismatch:
                    issues.append("括号不匹配")
                
                repeated_chars = re.findall(r'(.)\1{3,}', self.script)
                if repeated_chars:
                    issues.append("存在重复字符")
                
                if len(issues) == 0:
                    score = max_score
                    reason.append("表达基本准确，无明显语病")
                else:
                    score = max_score * (1 - len(issues) * 0.15)
                    reason.append(f"存在{len(issues)}处表达问题")
            
            elif name == "事实核查":
                has_numbers = bool(re.search(r'\d+', self.script))
                has_dates = bool(re.search(r'\d{4}年|\d{1,2}月|\d{1,2}日', self.script))
                has_percent = bool(re.search(r'\d+%|百分之', self.script))
                
                if has_numbers or has_dates or has_percent:
                    score = max_score * 0.8
                    reason.append("有数据支撑，但需核实准确性")
                else:
                    score = max_score * 0.6
                    reason.append("缺少具体数据")
            
            total_score += score
            details.append({
                "name": name,
                "score": int(score),
                "max_score": max_score,
                "reason": "；".join(reason) if reason else criterion["description"]
            })
        
        self.results["专业逻辑"] = {
            "score": int(total_score),
            "details": details
        }
    
    def _analyze_persona(self):
        """分析人设与文风维度"""
        dimension = SCORING_RULES["人设与文风"]
        total_score = 0
        details = []
        
        script_lower = self.script.lower()
        
        for criterion in dimension["criteria"]:
            score = 0
            reason = []
            name = criterion["name"]
            max_score = criterion["max_score"]
            
            if name == "人设立体感":
                persona_markers = ["我", "我们", "实战", "老司机", "见过", "做过", "经验"]
                marker_count = sum(1 for m in persona_markers if m in script_lower)
                first_person_count = self.script.count("我") + self.script.count("我们")
                
                if marker_count >= 4 and first_person_count >= 3:
                    score = max_score
                    reason.append("人设突出，有老司机风范")
                elif marker_count >= 2:
                    score = max_score * 0.7
                    reason.append("有一定人设")
                else:
                    score = max_score * 0.4
                    reason.append("人设较弱")
            
            elif name == "语言亲和力":
                analogy_keywords = ["就像", "比如", "打个比方", "什么意思", "简单说", "举个例子"]
                analogy_count = sum(self.script.count(kw) for kw in analogy_keywords)
                
                if analogy_count >= 2:
                    score = max_score
                    reason.append("善用比喻，通俗易懂")
                elif analogy_count >= 1:
                    score = max_score * 0.7
                    reason.append("有适当比喻")
                else:
                    score = max_score * 0.5
                    reason.append("缺少通俗比喻")
            
            elif name == "犀利程度":
                sharp_keywords = ["本质", "核心", "关键", "记住", "真相", "一针见血", "说白了", "说到底"]
                sharp_count = sum(1 for kw in sharp_keywords if kw in script_lower)
                
                exclamation_count = self.script.count("！")
                question_count = self.script.count("？")
                
                if sharp_count >= 3 or exclamation_count >= 3:
                    score = max_score
                    reason.append("观点犀利，有金句潜质")
                elif sharp_count >= 1 or exclamation_count >= 1:
                    score = max_score * 0.7
                    reason.append("有一定犀利度")
                else:
                    score = max_score * 0.5
                    reason.append("观点较平淡")
            
            total_score += score
            details.append({
                "name": name,
                "score": int(score),
                "max_score": max_score,
                "reason": "；".join(reason) if reason else criterion["description"]
            })
        
        self.results["人设与文风"] = {
            "score": int(total_score),
            "details": details
        }
    
    def _analyze_compliance(self):
        """分析合规安全维度"""
        dimension = SCORING_RULES["合规安全"]
        total_score = dimension["total"]
        violations = []
        red_flags = []
        
        for violation in dimension["violations"]:
            found_keywords = []
            for keyword in violation["keywords"]:
                if keyword.lower() in self.script.lower():
                    found_keywords.append(keyword)
            
            if found_keywords:
                penalty = violation["penalty"]
                total_score -= penalty
                
                v = {
                    "name": violation["name"],
                    "description": violation["description"],
                    "found_keywords": found_keywords,
                    "penalty": penalty,
                    "severity": violation["severity"]
                }
                violations.append(v)
                
                if violation["severity"] == "high":
                    red_flags.append(f"【高风险】{violation['name']}: {', '.join(found_keywords)}")
                else:
                    red_flags.append(f"【中风险】{violation['name']}: {', '.join(found_keywords)}")
        
        self.violations = violations
        self.results["合规安全"] = {
            "score": max(0, int(total_score)),
            "violations": violations,
            "red_flags": red_flags
        }
    
    def _generate_report(self) -> Dict:
        """生成最终报告"""
        dimension_scores = {
            "完播与结构设计": self.results["完播与结构设计"]["score"],
            "专业逻辑": self.results["专业逻辑"]["score"],
            "人设与文风": self.results["人设与文风"]["score"],
            "合规安全": self.results["合规安全"]["score"]
        }
        
        total_score = sum(dimension_scores.values()) / 4
        compliance_score = dimension_scores["合规安全"]
        evaluation = get_overall_evaluation(total_score, compliance_score)
        
        return {
            "total_score": round(total_score, 1),
            "dimension_scores": dimension_scores,
            "dimension_details": self.results,
            "violations": self.violations,
            "red_flags": self.results["合规安全"].get("red_flags", []),
            "evaluation": evaluation,
            "script_preview": self.script[:100] + "..." if len(self.script) > 100 else self.script
        }
