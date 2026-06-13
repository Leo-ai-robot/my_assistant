import streamlit as st
from llm_client import LLMClient

st.title("AI 聊天助手")

# 切换按钮放前面
col1, col2 = st.columns(2)
with col1:
    if st.button("本地"):
        st.session_state.client.switch("local")
with col2:
    if st.button("云端"):
        st.session_state.client.switch("cloud")

# 初始化客户端
if "client" not in st.session_state:
    st.session_state.client = LLMClient(mode="local")

# 显示历史消息
for msg in st.session_state.client.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# 输入框
prompt = st.chat_input("请输入消息")

# 发送逻辑
if prompt:
    reply = st.session_state.client.ask(prompt)
    st.rerun()
