"""
app.py — Streamlit 网页版聊天助手
─────────────────────────────────
浏览器里聊天的图形界面，侧边栏有模型切换 / 保存 / 加载 / 清空按钮。
"""
import streamlit as st  # Web 界面框架
from llm_client import LLMClient  # 统一 LLM 调用类

# ── 页面配置 ──
st.set_page_config(page_title="AI 聊天助手", page_icon="🤖")  # 浏览器标签页标题和图标

# ── 页面标题 ──
st.title("🤖 AI 聊天助手")

# ── 初始化客户端（只做一次）──
# st.session_state 是 Streamlit 的全局状态，页面刷新不会丢
if "client" not in st.session_state:  # 第一次进入时才创建
    st.session_state.client = LLMClient(mode="local")  # 默认本地模式
    st.session_state.client.load_history("chat_history.json")  # 加载上次聊天记录

client = st.session_state.client  # 拿个短引用，后面写起来方便

# ═══════════════════════════════════════
#  侧边栏 — 所有操作按钮放这里
# ═══════════════════════════════════════
with st.sidebar:
    st.header("⚙️ 操作")

    # ── 模型切换 ──
    st.subheader("模型切换")
    current_mode = "🔵 本地模式" if client.mode == "local" else "🟢 云端模式"
    st.caption(f"当前：{current_mode}")  # 小字显示当前模式

    col1, col2 = st.columns(2)  # 并排两列
    with col1:
        if st.button("切换到本地", use_container_width=True):  # 点击切本地
            client.switch("local")  # 切换模式
            st.rerun()  # 刷新页面让按钮状态生效
    with col2:
        if st.button("切换到云端", use_container_width=True):  # 点击切云端
            client.switch("cloud")
            st.rerun()

    st.divider()  # 一条分隔线

    # ── 对话管理 ──
    if st.button("💾 保存对话", use_container_width=True):  # 保存到 JSON 文件
        client.save_history("chat_history.json")
        st.success("对话已保存！")  # 绿色提示

    if st.button("📂 加载对话", use_container_width=True):  # 从 JSON 恢复
        if client.load_history("chat_history.json"):
            st.success("已恢复上次对话")
            st.rerun()  # 加载完刷新一下界面
        else:
            st.warning("没有找到保存的对话历史")  # 黄色警告

    if st.button("🗑️ 清空对话", use_container_width=True):  # 清空历史
        client.clear()  # 清掉 messages 列表
        st.rerun()  # 刷新让聊天区变空

# ═══════════════════════════════════════
#  主区域 — 聊天界面
# ═══════════════════════════════════════

# 显示历史消息（遍历 messages 列表）
for msg in client.messages:
    with st.chat_message(msg["role"]):  # 根据 role 显示不同气泡（user / assistant）
        st.write(msg["content"])  # 显示消息内容

# 底部聊天输入框
prompt = st.chat_input("请输入消息")

if prompt:  # 用户输入了东西才处理
    # 显示用户刚才说的话
    with st.chat_message("user"):
        st.write(prompt)

    # 调用 LLM 获取回复，显示加载动画
    with st.chat_message("assistant"):
        with st.spinner("思考中..."):  # 加载中显示转圈
            reply = client.ask(prompt)  # 调 API、记录历史、返回回复
        st.write(reply)  # 显示 AI 回复
