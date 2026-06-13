"""
llm_client.py — 本地/云端 LLM 封装
─────────────────────────────────
本地：LM Studio (localhost:1234) · google/gemma-4-26b-a4b
云端：DeepSeek V4 · DEEPSEEK_API_KEY_REDACTED
"""

import requests
import json

DEEPSEEK_API_KEY = "DEEPSEEK_API_KEY_REDACTED"

LOCAL_URL = "http://localhost:1234/v1/chat/completions"
LOCAL_MODEL = "google/gemma-4-26b-a4b"

CLOUD_URL = "https://api.deepseek.com/v1/chat/completions"
CLOUD_MODEL = "deepseek-chat"


class LLMClient:
    """统一 LLM 调用类，支持本地和云端一键切换"""

    def __init__(self, mode="local"):
        """
        mode: "local" 或 "cloud"
        """
        self.mode = mode
        self.messages = []

    def switch(self, mode):
        """切换本地/云端"""
        self.mode = mode

    def set_system(self, prompt):
        """设置 system prompt"""
        self.messages = [{"role": "system", "content": prompt}]

    def add_message(self, role, content):
        """手动添加消息"""
        self.messages.append({"role": role, "content": content})

    def clear(self):
        """清空对话历史"""
        self.messages = []

    def ask(self, prompt):
        """
        发消息并返回回复
        prompt: 用户输入文本
        返回: AI 回复文本
        """
        # 1. 记录用户消息
        self.messages.append({"role": "user", "content": prompt})

        # 2. 根据 mode 选地址
        if self.mode == "local":
            url = LOCAL_URL
            model = LOCAL_MODEL
            headers = {}
        else:
            url = CLOUD_URL
            model = CLOUD_MODEL
            headers = {
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json"
            }

        # 3. 调 API
        payload = {
            "model": model,
            "messages": self.messages
        }

        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=60)
            resp.raise_for_status()
            data = resp.json()
            reply = data["choices"][0]["message"]["content"]
        except Exception as e:
            reply = f"[错误] {e}"

        # 4. 记录回复
        self.messages.append({"role": "assistant", "content": reply})
        return reply

    def ask_stream(self, prompt):
        """
        流式发消息，返回生成器
        用法：for chunk in client.ask_stream("你好"):
                  print(chunk, end="")
        """
        self.messages.append({"role": "user", "content": prompt})

        if self.mode == "local":
            url = LOCAL_URL
            model = LOCAL_MODEL
            headers = {}
        else:
            url = CLOUD_URL
            model = CLOUD_MODEL
            headers = {
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json"
            }

        payload = {
            "model": model,
            "messages": self.messages,
            "stream": True
        }

        try:
            resp = requests.post(url, headers=headers, json=payload, stream=True, timeout=60)
            full_reply = ""
            for line in resp.iter_lines():
                if line:
                    line = line.decode("utf-8")
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str.strip() == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data_str)
                            delta = chunk["choices"][0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                full_reply += content
                                yield content
                        except:
                            continue
            self.messages.append({"role": "assistant", "content": full_reply})
        except Exception as e:
            yield f"[错误] {e}"


# ── 测试（直接运行本文件时执行）──
if __name__ == "__main__":
    print("测试 LLMClient...\n")

    client = LLMClient(mode="local")
    client.set_system("你是一个友善的助手，回答简洁。")

    reply = client.ask("你好，用一句话介绍你自己")
    print(f"本地回复：{reply}\n")

    client.switch("cloud")
    reply2 = client.ask("用一句话介绍你自己")
    print(f"云端回复：{reply2}\n")
