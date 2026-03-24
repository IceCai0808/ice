"""
短视频文案打分分析系统 - Streamlit主应用
"""
import streamlit as st
import os
from dotenv import load_dotenv

from scorer import ScriptScorer
from analyzer import DeepSeekAnalyzer
from database import HistoryManager

load_dotenv()

st.set_page_config(
    page_title="短视频文案分析助手",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

SAMPLE_SCRIPT = """我发现一个很奇怪的现象！

很多人天天盯盘，亏得倾家荡产...但真正赚大钱的人，从来不盯盘。

为什么？

因为他们知道，短线操作就是在给别人送钱。

主力资金盯着你的每一步，你一买他就砸，你一卖他就拉...你永远在追涨杀跌。

这不是技术问题，是人性弱点。

那怎么办？

很简单——你要学会看懂资金的流向。

谁在买？谁在卖？空间有多大？

这三个问题搞清楚了，你想亏钱都难。

听懂了的，评论区说说你的理解。

觉得有用的，点赞关注...下期讲讲怎么判断主力洗盘！"""

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
    }
    
    .main-header {
        text-align: center;
        padding: 30px 20px;
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.8), rgba(118, 75, 162, 0.8));
        border-radius: 20px;
        margin-bottom: 30px;
        box-shadow: 0 10px 40px rgba(0,0,0,0.3);
    }
    
    .main-header h1 {
        color: #fff;
        font-size: 2.5em;
        margin-bottom: 10px;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .main-header p {
        color: rgba(255,255,255,0.9);
        font-size: 1.1em;
    }
    
    .dimension-card {
        background: rgba(255,255,255,0.95);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 15px;
        border-left: 4px solid;
        transition: all 0.3s ease;
    }
    
    .dimension-card:hover {
        transform: translateX(10px);
        box-shadow: 0 5px 20px rgba(0,0,0,0.15);
    }
    
    .dimension-card.excellent { border-left-color: #00c853; }
    .dimension-card.good { border-left-color: #ff9800; }
    .dimension-card.warning { border-left-color: #f44336; }
    
    .stTextArea textarea {
        background: rgba(255,255,255,0.95) !important;
        border-radius: 12px !important;
        border: 2px solid rgba(102, 126, 234, 0.3) !important;
        font-size: 15px !important;
        line-height: 1.6 !important;
    }
    
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    .stButton > button:hover {
        transform: scale(1.02);
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
    }
    
    .red-flag {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a5a 100%);
        color: white;
        padding: 15px 20px;
        border-radius: 10px;
        margin: 10px 0;
        font-weight: 500;
    }
    
    .eval-badge {
        display: inline-block;
        padding: 8px 20px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 0.95em;
    }
    
    .eval-badge.excellent { background: linear-gradient(135deg, #00c853, #00e676); color: white; }
    .eval-badge.good { background: linear-gradient(135deg, #ff9800, #ffb74d); color: white; }
    .eval-badge.warning { background: linear-gradient(135deg, #f44336, #ef5350); color: white; }
    
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] { border-radius: 8px 8px 0 0; padding: 10px 20px; font-weight: 600; }
    
    .custom-divider {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        margin: 30px 0;
    }
    
    .history-item {
        background: rgba(255,255,255,0.9);
        border-radius: 10px;
        padding: 15px;
        margin: 8px 0;
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .history-item:hover {
        transform: translateX(5px);
        box-shadow: 0 3px 15px rgba(0,0,0,0.2);
    }
    
    .config-info {
        background: rgba(255,255,255,0.1);
        border-radius: 10px;
        padding: 15px;
        text-align: center;
        color: rgba(255,255,255,0.8);
        font-size: 0.9em;
    }
    
    .config-info strong { color: #00e676; }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    if "history_manager" not in st.session_state:
        st.session_state.history_manager = HistoryManager()
    if "current_result" not in st.session_state:
        st.session_state.current_result = None
    if "ai_analysis_result" not in st.session_state:
        st.session_state.ai_analysis_result = None
    if "current_script" not in st.session_state:
        st.session_state.current_script = ""


def get_score_color(score: int) -> str:
    if score >= 80:
        return "excellent"
    elif score >= 60:
        return "good"
    else:
        return "warning"


def render_dimension_item(name: str, score: int):
    color_class = get_score_color(score)
    percentage = score / 100
    
    color_map = {
        "excellent": ("#00c853", f"{score}分"),
        "good": ("#ff9800", f"{score}分"),
        "warning": ("#f44336", f"{score}分")
    }
    color, score_text = color_map[color_class]
    
    st.markdown(f"""
    <div class="dimension-card {color_class}">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
            <span style="font-weight: 600; font-size: 1.1em; color: #333;">{name}</span>
            <span style="color: {color}; font-weight: bold; font-size: 1.2em;">{score_text}</span>
        </div>
        <div style="background: #e0e0e0; border-radius: 10px; height: 8px; overflow: hidden;">
            <div style="background: linear-gradient(90deg, {color}, {color}88); width: {percentage*100}%; height: 100%; border-radius: 10px;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def main():
    init_session_state()
    
    st.markdown("""
    <div class="main-header">
        <h1>🎬 短视频文案分析助手</h1>
        <p>基于游资视角的智能评分与优化建议</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.sidebar:
        st.markdown("### ⚙️ 配置状态")
        
        api_key = os.getenv("DEEPSEEK_API_KEY", "")
        if api_key and api_key != "your_api_key_here":
            st.markdown("""
            <div class="config-info">
                <strong>✅ AI分析</strong><br>已配置
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="config-info">
                <strong>⚠️ AI分析</strong><br>未配置（仅基础评分）
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<hr class='custom-divider'>", unsafe_allow_html=True)
        
        st.markdown("### 📜 分析历史")
        
        history = st.session_state.history_manager.get_history(limit=10)
        
        if history:
            for record in history:
                score = record["total_score"]
                color = "#00c853" if score >= 80 else "#ff9800" if score >= 60 else "#f44336"
                
                with st.container():
                    cols = st.columns([4, 1])
                    with cols[0]:
                        st.caption(f"#{record['id']} · {record['created_at'][:10]}")
                        st.write(f"_{record['script_preview'][:35]}..._")
                    with cols[1]:
                        st.markdown(f"<span style='color: {color}; font-weight: bold;'>{score:.0f}</span>", unsafe_allow_html=True)
                    
                    if st.button("查看", key=f"view_{record['id']}", use_container_width=True):
                        full_record = st.session_state.history_manager.get_record(record["id"])
                        if full_record:
                            st.session_state.current_result = {
                                "total_score": full_record["total_score"],
                                "dimension_scores": full_record["dimension_scores"],
                                "evaluation": full_record["evaluation"],
                                "red_flags": full_record["red_flags"],
                                "violations": []
                            }
                            st.session_state.current_script = full_record["script_full"]
                            if full_record.get("ai_analysis"):
                                st.session_state.ai_analysis_result = full_record["ai_analysis"]
                            st.rerun()
                    st.divider()
        else:
            st.info("暂无历史记录")
    
    tab1, tab2 = st.tabs(["📝 新建分析", "📊 AI深度分析"])
    
    with tab1:
        col_left, col_right = st.columns([1.1, 0.9], gap="large")
        
        with col_left:
            st.markdown("### 输入文案")
            
            script_input = st.text_area(
                "粘贴需要分析的短视频文案...",
                height=400,
                label_visibility="collapsed",
                placeholder="在这里粘贴您的短视频文案...\n\n系统将从以下四个维度进行评分：\n• 完播与结构设计\n• 专业逻辑\n• 人设与文风\n• 合规安全"
            )
            
            st.session_state.current_script = script_input
            
            btn_col1, btn_col2, btn_col3 = st.columns(3, gap="medium")
            
            with btn_col1:
                analyze_btn = st.button("🚀 开始分析", type="primary", use_container_width=True)
            
            with btn_col2:
                sample_btn = st.button("📋 示例文案", use_container_width=True)
            
            with btn_col3:
                clear_btn = st.button("🗑️ 清空", use_container_width=True)
            
            if sample_btn:
                st.session_state.current_script = SAMPLE_SCRIPT
                st.rerun()
            
            if clear_btn:
                st.session_state.current_result = None
                st.session_state.ai_analysis_result = None
                st.rerun()
        
        with col_right:
            if st.session_state.current_result:
                result = st.session_state.current_result
                total_score = result["total_score"]
                evaluation = result["evaluation"]
                
                if total_score >= 80:
                    gradient = "linear-gradient(135deg, #00c853 0%, #00e676 100%)"
                elif total_score >= 60:
                    gradient = "linear-gradient(135deg, #ff9800 0%, #ffb74d 100%)"
                else:
                    gradient = "linear-gradient(135deg, #f44336 0%, #ef5350 100%)"
                
                st.markdown(f"""
                <div style="background: {gradient}; border-radius: 20px; padding: 40px; text-align: center; color: white; margin-bottom: 25px; box-shadow: 0 10px 40px rgba(0,0,0,0.3);">
                    <div style="font-size: 1.2em; opacity: 0.9; margin-bottom: 10px;">综合评分</div>
                    <div style="font-size: 5em; font-weight: bold; line-height: 1;">{total_score:.1f}</div>
                    <div style="font-size: 1.5em; margin-top: 10px;">分</div>
                </div>
                """, unsafe_allow_html=True)
                
                if "直接使用" in evaluation:
                    eval_class = "excellent"
                    eval_icon = "✅"
                elif "微调" in evaluation:
                    eval_class = "good"
                    eval_icon = "⚠️"
                else:
                    eval_class = "warning"
                    eval_icon = "❌"
                
                st.markdown(f"""
                <div style="text-align: center; margin-bottom: 25px;">
                    <span class="eval-badge {eval_class}">{eval_icon} {evaluation}</span>
                </div>
                """, unsafe_allow_html=True)
                
                st.markdown("#### 📊 各维度评分")
                
                dimension_scores = result["dimension_scores"]
                for dim_name, score in dimension_scores.items():
                    render_dimension_item(dim_name, score)
                
                if result.get("red_flags"):
                    st.markdown("---")
                    st.markdown("#### 🚨 红线预警")
                    for flag in result["red_flags"]:
                        st.markdown(f"<div class='red-flag'>⚠️ {flag}</div>", unsafe_allow_html=True)
                
                if result.get("violations"):
                    st.markdown("#### ⚠️ 违规详情")
                    for v in result["violations"]:
                        with st.expander(f"❗ {v['name']} (-{v['penalty']}分)"):
                            st.write(f"**发现问题词:** {', '.join(v['found_keywords'])}")
                            st.caption(v['description'])
            else:
                st.info("👆 在左侧输入文案并点击「开始分析」")
        
        if analyze_btn and script_input.strip():
            with st.spinner("🔄 正在分析文案..."):
                scorer = ScriptScorer(script_input)
                scoring_result = scorer.analyze()
                
                st.session_state.current_result = scoring_result
                
                analyzer = DeepSeekAnalyzer()
                
                if analyzer.is_configured():
                    with st.spinner("🤖 正在调用AI进行深度分析..."):
                        ai_result = analyzer.analyze_script(script_input, scoring_result)
                        st.session_state.ai_analysis_result = ai_result
                        
                        if ai_result.get("success"):
                            record_id = st.session_state.history_manager.save_record(
                                script_input,
                                scoring_result,
                                ai_result
                            )
                            st.success(f"✅ 分析完成！已保存到记录 #{record_id}")
                        else:
                            st.error(f"❌ AI分析失败: {ai_result.get('error', '未知错误')}")
                            record_id = st.session_state.history_manager.save_record(
                                script_input,
                                scoring_result
                            )
                    st.rerun()
                else:
                    record_id = st.session_state.history_manager.save_record(
                        script_input,
                        scoring_result
                    )
                    st.success(f"✅ 基础评分完成！已保存到记录 #{record_id}")
                    st.info("💡 配置 DEEPSEEK_API_KEY 环境变量以启用 AI 深度分析")
                    st.rerun()
    
    with tab2:
        if not st.session_state.ai_analysis_result:
            st.info("👆 请先在「新建分析」页面完成文案分析")
        else:
            result = st.session_state.ai_analysis_result
            
            if not result.get("success"):
                st.error(f"❌ AI分析失败: {result.get('error', '未知错误')}")
            else:
                sub_tab1, sub_tab2 = st.tabs(["💡 优化建议", "📄 完整报告"])
                
                with sub_tab1:
                    suggestions = result.get("optimization_suggestions", "")
                    rewritten = result.get("rewritten_script", "")
                    
                    if rewritten:
                        st.markdown("### 🔥 游资风改写版")
                        st.text_area(
                            "改写文案",
                            value=rewritten,
                            height=300,
                            label_visibility="collapsed"
                        )
                        st.markdown("---")
                    
                    if suggestions:
                        st.markdown("### 💡 优化建议")
                        st.markdown(suggestions)
                    else:
                        st.info("暂无优化建议")
                
                with sub_tab2:
                    st.markdown("### 📄 AI完整分析报告")
                    st.markdown(result["content"])


if __name__ == "__main__":
    main()
