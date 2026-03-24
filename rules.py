"""
短视频文案打分规则配置
"""

SCORING_RULES = {
    "完播与结构设计": {
        "weight": 0.25,
        "total": 100,
        "criteria": [
            {
                "name": "钩子设计（前3秒）",
                "description": "能否一句话戳中痛点（亏钱、踏空、犹豫、贪婪）？语言是否够辣，让人忍不住继续看？",
                "max_score": 20,
                "keywords": ["亏", "踏空", "犹豫", "贪婪", "后悔", "错过", "暴涨", "暴跌", "涨停", "跌停"]
            },
            {
                "name": "时长适配",
                "description": "文案内容是否适合3分钟的呈现？信息密度适中，无冗余拖沓或仓促跳跃？",
                "max_score": 15,
                "keywords": []
            },
            {
                "name": "结构递进",
                "description": "是否有清晰的起承转合？中间是否持续设置小钩子（悬念、反问、反常识观点）以维持注意力？",
                "max_score": 20,
                "keywords": ["但是", "然而", "其实", "真相是", "你知道吗", "为什么", "是不是"]
            },
            {
                "name": "人设贯穿",
                "description": "整条视频是否始终体现游资大佬的犀利、实战风格？语言和情绪是否前后一致？",
                "max_score": 15,
                "keywords": ["我见过", "我做过的", "实战", "老司机", "多年", "经验"]
            },
            {
                "name": "互动引导（结尾）",
                "description": "是否有明确的互动设计（提问、号召评论、点赞关注）？是否自然不违和？",
                "max_score": 15,
                "keywords": ["你怎么看", "你觉得", "同意吗", "评论区", "点赞", "关注", "说说你的"]
            },
            {
                "name": "节奏把控",
                "description": "是否使用短句、停顿、强调词，符合抖音竖屏快速切换的观看习惯？",
                "max_score": 15,
                "keywords": []
            }
        ]
    },
    "专业逻辑": {
        "weight": 0.25,
        "total": 100,
        "criteria": [
            {
                "name": "短线逻辑自洽",
                "description": "讲情绪、题材、筹码、资金时，是否有明确因果关系？不出现因为A所以B但实际站不住脚的情况。",
                "max_score": 40,
                "keywords": ["所以", "因此", "导致", "因为", "造成"]
            },
            {
                "name": "表达准确性",
                "description": "无错别字、无语病、无前后矛盾。专有名词使用是否恰当。",
                "max_score": 30,
                "keywords": []
            },
            {
                "name": "事实核查",
                "description": "提及的行情、日期、数据、历史案例是否基本真实，无明显硬伤。",
                "max_score": 30,
                "keywords": []
            }
        ]
    },
    "人设与文风": {
        "weight": 0.25,
        "total": 100,
        "criteria": [
            {
                "name": "人设立体感",
                "description": "说话像不像一个身经百战的老司机？是否有带你看透市场的自信？",
                "max_score": 35,
                "keywords": ["我", "我们", "实战", "老司机", "市场", "多年经验", "见过"]
            },
            {
                "name": "语言亲和力",
                "description": "能否用通俗比喻解释复杂概念，让小白听懂但又不觉得浅薄？",
                "max_score": 30,
                "keywords": ["就像", "比如", "比如说", "打个比方", "什么意思", "简单说"]
            },
            {
                "name": "犀利程度",
                "description": "有没有一针见血的洞察？有没有金句？能否让人看完记住一个观点？",
                "max_score": 35,
                "keywords": ["一针见血", "本质", "核心", "关键", "记住", "真相", "本质是"]
            }
        ]
    },
    "合规安全": {
        "weight": 0.25,
        "total": 100,
        "violations": [
            {
                "name": "严禁荐股",
                "description": "是否出现具体股票代码、个股名称？是否暗示买入卖出时机或价格？",
                "penalty": 30,
                "keywords": ["600", "601", "000", "002", "300", "688", "sh60", "sz00", "sz30"],
                "severity": "high"
            },
            {
                "name": "禁止承诺收益",
                "description": "是否有必涨翻倍稳赚等词汇？是否暗示明天或下周一定涨停？",
                "penalty": 25,
                "keywords": ["必涨", "翻倍", "稳赚", "一定涨停", "包赚", "百分百", "保证盈利"],
                "severity": "high"
            },
            {
                "name": "禁诱导交易",
                "description": "是否引导粉丝跟风操作或制造紧迫感？",
                "penalty": 20,
                "keywords": ["一起上车", "跟上", "跟上我", "明天最后机会", "赶紧", "马上布局"],
                "severity": "medium"
            },
            {
                "name": "敏感词规避",
                "description": "是否使用违规引流暗语或提到敏感词？",
                "penalty": 15,
                "keywords": ["代马", "抬轿子", "老鼠仓", "杀猪盘", "内幕消息"],
                "severity": "medium"
            }
        ]
    }
}


def get_dimension_score_label(score):
    """根据分数返回评价标签"""
    if score >= 90:
        return "优秀"
    elif score >= 75:
        return "良好"
    elif score >= 60:
        return "一般"
    elif score >= 40:
        return "较差"
    else:
        return "不合格"


def get_overall_evaluation(total_score, compliance_score):
    """根据总分和合规分数返回综合评价"""
    if compliance_score < 60:
        return "不建议发布 - 合规风险过高"
    elif total_score >= 85:
        return "建议直接使用"
    elif total_score >= 70:
        return "微调后使用"
    elif total_score >= 50:
        return "存在风险需大改"
    else:
        return "不建议发布 - 多项指标不达标"
