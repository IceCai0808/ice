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
    initial_sidebar_state="collapsed",
    menu_items=None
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
    /* ===== 全局样式 ===== */
    :root {
        --bg-primary: #0d1117;
        --bg-secondary: #161b22;
        --bg-card: #1c2128;
        --bg-input: #ffffff;
        --text-primary: #f0f6fc;
        --text-secondary: #8b949e;
        --text-input: #1f2328;
        --accent-purple: #a855f7;
        --accent-blue: #3b82f6;
        --accent-green: #22c55e;
        --accent-orange: #f59e0b;
        --accent-red: #ef4444;
        --border-color: #30363d;
    }
    
    .stApp {
        background: var(--bg-primary) !important;
        color: var(--text-primary) !important;
    }
    
    /* ===== 主标题区 ===== */
    .hero-section {
        text-align: center;
        padding: 50px 20px 40px;
        background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-primary) 100%);
        border-bottom: 1px solid var(--border-color);
        margin-bottom: 40px;
    }
    
    .hero-title {
        font-size: 2.8em !important;
        font-weight: 700 !important;
        background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 12px !important;
        letter-spacing: -1px;
    }
    
    .hero-subtitle {
        font-size: 1.1em !important;
        color: var(--text-secondary) !important;
        margin: 0 !important;
    }
    
    /* ===== 侧边栏 ===== */
    [data-testid="stSidebar"] {
        background: var(--bg-secondary) !important;
        border-right: 1px solid var(--border-color);
    }
    
    .sidebar-title {
        color: var(--text-primary) !important;
        font-weight: 600 !important;
        font-size: 1.1em !important;
        margin-bottom: 20px !important;
    }
    
    .status-badge {
        display: flex;
        align-items: center;
        gap: 8px;
        padding: 12px 16px;
        background: var(--bg-card);
        border-radius: 10px;
        border: 1px solid var(--border-color);
        font-size: 0.9em;
        margin-bottom: 20px;
    }
    
    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--accent-green);
    }
    
    .status-dot.inactive {
        background: var(--accent-red);
    }
    
    /* ===== 历史记录卡片 ===== */
    .history-card {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 14px;
        margin-bottom: 12px;
        transition: all 0.2s ease;
    }
    
    .history-card:hover {
        border-color: var(--accent-purple);
        transform: translateX(4px);
    }
    
    .history-score {
        font-size: 1.4em;
        font-weight: 700;
    }
    
    .history-score.excellent { color: var(--accent-green); }
    .history-score.good { color: var(--accent-orange); }
    .history-score.warning { color: var(--accent-red); }
    
    /* ===== 主内容区 ===== */
    .main-container {
        max-width: 1400px;
        margin: 0 auto;
        padding: 0 20px;
    }
    
    /* ===== 标签页 ===== */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--bg-secondary);
        border-radius: 12px;
        padding: 6px;
        gap: 8px;
        border: 1px solid var(--border-color);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: var(--text-secondary);
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: var(--bg-card);
        color: var(--text-primary);
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, var(--accent-purple), var(--accent-blue)) !important;
        color: white !important;
    }
    
    /* ===== 输入区域 ===== */
    .input-section {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 24px;
    }
    
    .input-section h3 {
        color: var(--text-primary) !important;
        font-weight: 600 !important;
        margin-bottom: 16px !important;
        font-size: 1.2em !important;
    }
    
    /* 输入框样式 - 白色背景黑字 */
    .stTextArea textarea,
    .stTextArea div[data-baseweb="textarea"] textarea,
    section[data-testid="stMainBlockContainer"] textarea {
        background-color: #ffffff !important;
        background-image: none !important;
        color: #000000 !important;
        border: 2px solid #d0d7de !important;
        border-radius: 12px !important;
        font-size: 15px !important;
        line-height: 1.7 !important;
        padding: 16px !important;
        min-height: 350px !important;
        caret-color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        filter: none !important;
    }
    
    .stTextArea textarea::placeholder,
    .stTextArea div[data-baseweb="textarea"] textarea::placeholder {
        color: #6e7781 !important;
        -webkit-text-fill-color: #6e7781 !important;
    }
    
    .stTextArea textarea:focus,
    .stTextArea div[data-baseweb="textarea"]:focus-within {
        background-color: #ffffff !important;
        border-color: #a855f7 !important;
        box-shadow: 0 0 0 4px rgba(168, 85, 247, 0.2) !important;
        outline: none !important;
    }
    
    /* 确保输入文字是黑色的 */
    input[type="text"], textarea {
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        opacity: 1 !important;
    }
    
    .stTextArea label {
        display: none !important;
    }
    
    /* ===== 按钮样式 ===== */
    .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        padding: 12px 20px !important;
        transition: all 0.2s ease !important;
        border: none !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
    }
    
    /* ===== 结果展示区 ===== */
    .result-section {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        padding: 28px;
    }
    
    /* 总分展示 */
    .total-score-card {
        background: linear-gradient(135deg, var(--bg-secondary), var(--bg-card));
        border: 1px solid var(--border-color);
        border-radius: 20px;
        padding: 40px;
        text-align: center;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }
    
    .total-score-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
    }
    
    .total-score-card.excellent::before {
        background: linear-gradient(90deg, var(--accent-green), var(--accent-blue));
    }
    
    .total-score-card.good::before {
        background: linear-gradient(90deg, var(--accent-orange), var(--accent-red));
    }
    
    .total-score-card.warning::before {
        background: linear-gradient(90deg, var(--accent-red), var(--accent-red));
    }
    
    .total-score-value {
        font-size: 5em;
        font-weight: 800;
        line-height: 1;
        margin: 10px 0;
    }
    
    .total-score-value.excellent { color: var(--accent-green); }
    .total-score-value.good { color: var(--accent-orange); }
    .total-score-value.warning { color: var(--accent-red); }
    
    .total-score-label {
        font-size: 1.1em;
        color: var(--text-secondary);
    }
    
    /* 评价标签 */
    .eval-tag {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 10px 24px;
        border-radius: 30px;
        font-weight: 600;
        font-size: 0.95em;
        margin-top: 16px;
    }
    
    .eval-tag.excellent { background: rgba(34, 197, 94, 0.15); color: var(--accent-green); }
    .eval-tag.good { background: rgba(245, 158, 11, 0.15); color: var(--accent-orange); }
    .eval-tag.warning { background: rgba(239, 68, 68, 0.15); color: var(--accent-red); }
    
    /* 维度评分卡片 */
    .dimension-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        gap: 16px;
        margin: 24px 0;
    }
    
    .dimension-card {
        background: var(--bg-secondary);
        border: 1px solid var(--border-color);
        border-radius: 14px;
        padding: 20px;
        transition: all 0.2s ease;
    }
    
    .dimension-card:hover {
        border-color: var(--accent-purple);
        transform: translateY(-3px);
    }
    
    .dimension-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 14px;
    }
    
    .dimension-name {
        font-weight: 600;
        font-size: 1em;
        color: var(--text-primary);
    }
    
    .dimension-score {
        font-size: 1.3em;
        font-weight: 700;
    }
    
    .dimension-score.excellent { color: var(--accent-green); }
    .dimension-score.good { color: var(--accent-orange); }
    .dimension-score.warning { color: var(--accent-red); }
    
    .progress-bar {
        height: 8px;
        background: var(--bg-card);
        border-radius: 10px;
        overflow: hidden;
    }
    
    .progress-fill {
        height: 100%;
        border-radius: 10px;
        transition: width 0.8s ease;
    }
    
    .progress-fill.excellent { background: linear-gradient(90deg, var(--accent-green), #4ade80); }
    .progress-fill.good { background: linear-gradient(90deg, var(--accent-orange), #fbbf24); }
    .progress-fill.warning { background: linear-gradient(90deg, var(--accent-red), #f87171); }
    
    /* 红线预警 */
    .alert-card {
        background: rgba(239, 68, 68, 0.1);
        border: 1px solid var(--accent-red);
        border-radius: 12px;
        padding: 16px 20px;
        margin: 12px 0;
        display: flex;
        align-items: flex-start;
        gap: 12px;
    }
    
    .alert-card.warning {
        background: rgba(245, 158, 11, 0.1);
        border-color: var(--accent-orange);
    }
    
    .alert-icon {
        font-size: 1.3em;
    }
    
    .alert-content {
        flex: 1;
    }
    
    .alert-title {
        font-weight: 600;
        margin-bottom: 6px;
    }
    
    .alert-desc {
        font-size: 0.9em;
        color: var(--text-secondary);
    }
    
    /* ===== 按钮组 ===== */
    .button-group {
        display: flex;
        gap: 12px;
        margin: 20px 0;
    }
    
    /* ===== AI分析区 ===== */
    .ai-section {
        background: var(--bg-card);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        padding: 28px;
        margin-top: 24px;
    }
    
    /* ===== 滚动条 ===== */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: var(--bg-secondary);
    }
    
    ::-webkit-scrollbar-thumb {
        background: var(--border-color);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: var(--text-secondary);
    }
    
    /* ===== 空状态 ===== */
    .empty-state {
        text-align: center;
        padding: 60px 20px;
        color: var(--text-secondary);
    }
    
    .empty-state-icon {
        font-size: 3em;
        margin-bottom: 16px;
        opacity: 0.5;
    }
    
    /* ===== 分割线 ===== */
    hr {
        border: none;
        height: 1px;
        background: var(--border-color);
        margin: 24px 0;
    }
    
    /* ===== 响应式 ===== */
    @media (max-width: 768px) {
        .dimension-grid {
            grid-template-columns: 1fr;
        }
        
        .total-score-value {
            font-size: 4em;
        }
    }
</style>
""", unsafe_allow_html=True)


def get_score_class(score: int) -> str:
    if score >= 80:
        return "excellent"
    elif score >= 60:
        return "good"
    else:
        return "warning"


def render_dimension_card(name: str, score: int):
    color_class = get_score_class(score)
    
    color_map = {
        "excellent": "var(--accent-green)",
        "good": "var(--accent-orange)", 
        "warning": "var(--accent-red)"
    }
    
    st.markdown(f"""
    <div class="dimension-card">
        <div class="dimension-header">
            <span class="dimension-name">{name}</span>
            <span class="dimension-score {color_class}">{score}分</span>
        </div>
        <div class="progress-bar">
            <div class="progress-fill {color_class}" style="width: {score}%;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def init_session_state():
    if "history_manager" not in st.session_state:
        st.session_state.history_manager = HistoryManager()
    if "current_result" not in st.session_state:
        st.session_state.current_result = None
    if "ai_analysis_result" not in st.session_state:
        st.session_state.ai_analysis_result = None
    if "script_input" not in st.session_state:
        st.session_state.script_input = ""


def main():
    init_session_state()
    
    # 顶部标题
    st.markdown("""
    <div class="hero-section">
        <h1 class="hero-title">🎬 短视频文案分析助手</h1>
        <p class="hero-subtitle">基于游资视角的智能评分与优化建议</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 侧边栏
    with st.sidebar:
        st.markdown('<p class="sidebar-title">⚙️ 配置状态</p>', unsafe_allow_html=True)
        
        api_key = os.getenv("DEEPSEEK_API_KEY", "")
        if api_key and api_key != "your_api_key_here":
            st.markdown(f"""
            <div class="status-badge">
                <div class="status-dot"></div>
                <span>AI 分析已启用</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="status-badge">
                <div class="status-dot inactive"></div>
                <span>AI 分析未启用</span>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown('<p class="sidebar-title">📜 分析历史</p>', unsafe_allow_html=True)
        
        history = st.session_state.history_manager.get_history(limit=10)
        
        if history:
            for record in history:
                score = record["total_score"]
                color_class = get_score_class(score)
                
                st.markdown(f"""
                <div class="history-card">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <div style="font-size: 0.85em; color: var(--text-secondary);">#{record['id']} · {record['created_at'][:10]}</div>
                            <div style="font-size: 0.9em; color: var(--text-secondary); margin-top: 4px;">{record['script_preview'][:30]}...</div>
                        </div>
                        <span class="history-score {color_class}">{score:.0f}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button("查看详情", key=f"view_{record['id']}", use_container_width=True):
                    full_record = st.session_state.history_manager.get_record(record["id"])
                    if full_record:
                        st.session_state.current_result = {
                            "total_score": full_record["total_score"],
                            "dimension_scores": full_record["dimension_scores"],
                            "evaluation": full_record["evaluation"],
                            "red_flags": full_record["red_flags"],
                            "violations": []
                        }
                        st.session_state.script_input = full_record["script_full"]
                        if full_record.get("ai_analysis"):
                            st.session_state.ai_analysis_result = full_record["ai_analysis"]
                        st.rerun()
        else:
            st.info("暂无历史记录")
    
    # 主内容
    tab1, tab2 = st.tabs(["📝 新建分析", "📊 AI深度分析"])
    
    with tab1:
        col_left, col_right = st.columns([1.2, 0.8], gap="large")
        
        with col_left:
            with st.container():
                st.markdown('<p style="font-weight: 600; font-size: 1.2em; margin-bottom: 16px;">📝 输入文案</p>', unsafe_allow_html=True)
                
                # 按钮组
                btn_col1, btn_col2, btn_col3 = st.columns(3, gap="medium")
                
                with btn_col1:
                    analyze_btn = st.button("🚀 开始分析", type="primary", use_container_width=True)
                
                with btn_col2:
                    sample_btn = st.button("📋 加载示例", use_container_width=True)
                
                with btn_col3:
                    clear_btn = st.button("🗑️ 清空", use_container_width=True)
                
                if sample_btn:
                    st.session_state.script_input = SAMPLE_SCRIPT
                    st.rerun()
                
                if clear_btn:
                    st.session_state.script_input = ""
                    st.session_state.current_result = None
                    st.session_state.ai_analysis_result = None
                    st.rerun()
                
                # 输入框
                script_input = st.text_area(
                    "文案内容",
                    value=st.session_state.script_input,
                    height=380,
                    label_visibility="collapsed",
                    placeholder="在这里粘贴您的短视频文案...\n\n\n系统将从以下四个维度进行评分：\n• 完播与结构设计\n• 专业逻辑\n• 人设与文风\n• 合规安全",
                    key="script_textarea"
                )
        
        with col_right:
            if st.session_state.current_result:
                result = st.session_state.current_result
                total_score = result["total_score"]
                evaluation = result["evaluation"]
                color_class = get_score_class(total_score)
                
                # 总分卡片
                st.markdown(f"""
                <div class="total-score-card {color_class}">
                    <div class="total-score-label">综合评分</div>
                    <div class="total-score-value {color_class}">{total_score:.1f}</div>
                    <div style="font-size: 1.4em; margin-top: 8px;">分</div>
                </div>
                """, unsafe_allow_html=True)
                
                # 评价标签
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
                <div style="text-align: center;">
                    <span class="eval-tag {eval_class}">{eval_icon} {evaluation}</span>
                </div>
                """, unsafe_allow_html=True)
                
                # 维度评分
                st.markdown("#### 📊 各维度评分", unsafe_allow_html=False)
                
                dimension_scores = result["dimension_scores"]
                for dim_name, score in dimension_scores.items():
                    render_dimension_card(dim_name, score)
                
                # 红线预警
                if result.get("red_flags"):
                    st.markdown("---")
                    for flag in result["red_flags"]:
                        st.markdown(f"""
                        <div class="alert-card">
                            <span class="alert-icon">🚨</span>
                            <div class="alert-content">
                                <div class="alert-title">红线预警</div>
                                <div class="alert-desc">{flag}</div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                
                # 违规详情
                if result.get("violations"):
                    st.markdown("---")
                    for v in result["violations"]:
                        with st.expander(f"⚠️ {v['name']} (-{v['penalty']}分)"):
                            st.write(f"**发现问题词:** {', '.join(v['found_keywords'])}")
                            st.caption(v['description'])
            else:
                st.markdown("""
                <div class="empty-state">
                    <div class="empty-state-icon">📊</div>
                    <p>在左侧输入文案并点击「开始分析」</p>
                </div>
                """, unsafe_allow_html=True)
        
        # 分析逻辑
        if analyze_btn and script_input and script_input.strip():
            st.session_state.script_input = script_input
            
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
                                script_input, scoring_result, ai_result
                            )
                            st.success(f"✅ 分析完成！已保存到记录 #{record_id}")
                        else:
                            st.error(f"❌ AI分析失败: {ai_result.get('error', '未知错误')}")
                            record_id = st.session_state.history_manager.save_record(
                                script_input, scoring_result
                            )
                    st.rerun()
                else:
                    record_id = st.session_state.history_manager.save_record(
                        script_input, scoring_result
                    )
                    st.success(f"✅ 基础评分完成！已保存到记录 #{record_id}")
                    st.info("💡 配置 DEEPSEEK_API_KEY 环境变量以启用 AI 深度分析")
                    st.rerun()
    
    with tab2:
        if not st.session_state.ai_analysis_result:
            st.markdown("""
            <div class="empty-state">
                <div class="empty-state-icon">🤖</div>
                <p>请先在「新建分析」页面完成文案分析</p>
            </div>
            """, unsafe_allow_html=True)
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
                            height=280,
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
    
    # 页脚
    st.markdown("""
    <div style="text-align: center; padding: 30px 0; color: var(--text-secondary); font-size: 0.85em;">
        <hr>
        <p>短视频文案分析助手 · 基于游资视角的智能评分系统</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
