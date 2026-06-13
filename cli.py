"""
cli.py — 终端版聊天助手
跟 app.py 共用同一个 llm_client.py
"""

from llm_client import LLMClient

client = LLMClient(mode="local")
print("🤖 AI 聊天助手（终端版）")
print("输入 exit 退出\n")

while True:
    user = input("你: ")
    if user == "exit":
        break
    reply = client.ask(user)
    print(f"AI: {reply}\n")
