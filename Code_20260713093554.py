import streamlit as st
import random

# ---------- 数据定义 ----------
FRACTIONS = {f"1/{i}": round(1/i * 100, 2) for i in range(6, 20)}
SQUARES = {f"{i}²": i**2 for i in range(11, 30)}
REV_FRACTIONS = {f"{v}%": i for i, v in FRACTIONS.items()}
REV_SQUARES = {f"{v}": i for i, v in SQUARES.items()}

# ---------- 页面设置 ----------
st.set_page_config(
    page_title="背记神器",
    page_icon="🧠",
    layout="centered"
)

# ---------- Session State 初始化 ----------
if 'mode' not in st.session_state:
    st.session_state.mode = 'menu' # menu, quiz, review
if 'questions' not in st.session_state:
    st.session_state.questions = []
if 'index' not in st.session_state:
    st.session_state.index = 0
if 'score' not in st.session_state:
    st.session_state.score = 0
if 'wrong' not in st.session_state:
    st.session_state.wrong = [] # 错题本
if 'user_answer' not in st.session_state:
    st.session_state.user_answer = ""

# ---------- 核心函数 ----------
def start_quiz(source_dict, mode_name, is_reverse=False):
    st.session_state.mode = 'quiz'
    st.session_state.index = 0
    st.session_state.score = 0
    st.session_state.questions = list(source_dict.items())
    random.shuffle(st.session_state.questions)
    st.session_state.current_source = source_dict
    st.session_state.is_reverse = is_reverse
    st.session_state.mode_name = mode_name
    st.session_state.wrong = [] # 重置本次错题

def check_answer():
    current_q, current_a = st.session_state.questions[st.session_state.index]
    user_ans = st.session_state.user_answer

    try:
        # 判断逻辑
        if st.session_state.is_reverse:
            # 倒推模式：输入的是底数
            is_correct = abs(int(user_ans) - current_a) < 0.01
        else:
            # 正推模式
            if "%" in current_q: # 百化分
                is_correct = abs(float(user_ans) - current_a) < 0.01
            else: # 平方数
                is_correct = abs(int(user_ans) - current_a) < 0.01

        if is_correct:
            st.session_state.score += 1
            st.toast("✅ 正确！", icon="🎉")
        else:
            st.toast(f"❌ 错误！答案是 {current_a}", icon="💡")
            st.session_state.wrong.append((current_q, current_a))
    except:
        st.toast(f"⚠️ 输入有误！答案是 {current_a}", icon="⚠️")
        st.session_state.wrong.append((current_q, a))

    st.session_state.index += 1
    st.session_state.user_answer = "" # 清空输入框

# ---------- UI 渲染 ----------
st.title("🧠 百化分 & 平方数 背记神器")

# 1. 菜单界面
if st.session_state.mode == 'menu':
    st.subheader("选择练习模式：")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔹 百化分正推\n(1/6 -> ?)", use_container_width=True):
            start_quiz(FRACTIONS, "百化分正推")
        if st.button("🔸 平方数倒推\n(144 -> ?²)", use_container_width=True):
            start_quiz(REV_SQUARES, "平方数倒推", is_reverse=True)
    with col2:
        if st.button("🔸 平方数正推\n(12² -> ?)", use_container_width=True):
            start_quiz(SQUARES, "平方数正推")
        if st.button("🔹 百化分倒推\n(16.67% -> ?)", use_container_width=True):
            start_quiz(REV_FRACTIONS, "百化分倒推", is_reverse=True)

    st.divider()

    if st.button("🔀 混合大乱斗", use_container_width=True, type="primary"):
        mixed = {**FRACTIONS, **SQUARES, **REV_FRACTIONS, **REV_SQUARES}
        start_quiz(mixed, "混合大乱斗", is_reverse=True) # 混合模式下默认按倒推逻辑处理输入

    if st.button("🔥 错题重练", use_container_width=True):
        if st.session_state.wrong:
            st.session_state.mode = 'review'
            st.session_state.index = 0
            st.session_state.score = 0
            # 错题重练不需要打乱顺序
            st.rerun()
        else:
            st.info("🎉 太棒了，错题本为空！")

# 2. 答题界面
elif st.session_state.mode == 'quiz' or st.session_state.mode == 'review':
    mode_text = "错题重练" if st.session_state.mode == 'review' else st.session_state.mode_name
    st.markdown(f"### {mode_text}")

    progress = st.progress(0)
    total = len(st.session_state.questions)

    if st.session_state.index < total:
        progress.progress((st.session_state.index + 1) / total)
        q, a = st.session_state.questions[st.session_state.index]

        st.markdown(f"## {q} = ?")

        # 输入框
        st.text_input(
            "请输入答案：",
            key="user_answer",
            on_change=check_answer, # 输入完回车或失去焦点即提交
            label_visibility="collapsed"
        )

        # 下一题按钮（大按钮，方便手机点击）
        if st.button("提交 / 下一题", use_container_width=True, type="primary"):
            # 这个按钮主要是为了触发 rerun，实际逻辑在 on_change 里
            pass

    else:
        st.balloons()
        st.success(f"🎉 练习完成！\n得分：{st.session_state.score} / {total}")

        if st.session_state.wrong:
            with st.expander(f"查看错题 ({len(st.session_state.wrong)}道)"):
                for q, a in st.session_state.wrong:
                    st.write(f"❌ {q} = **{a}**")

        if st.button("返回主菜单", use_container_width=True):
            st.session_state.mode = 'menu'
            st.rerun()

# 侧边栏统计
with st.sidebar:
    st.header("📊 统计")
    if st.session_state.mode != 'menu':
        st.metric("当前进度", f"{st.session_state.index + 1} / {len(st.session_state.questions)}")
        st.metric("当前得分", f"{st.session_state.score}")
    st.metric("历史错题数", f"{len(st.session_state.wrong)}")
    if st.button("清空错题本"):
        st.session_state.wrong = []
        st.rerun()
