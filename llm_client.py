"""
llm_client.py — 本地/云端 LLM 封装
─────────────────────────────────
本地：连接 LM Studio（localhost:1234），模型 google/gemma-4-26b-a4b
云端：连接 DeepSeek API，模型 deepseek-chat

提供统一的 ask() 接口，上层（CLI / Streamlit）不用关心底层是本地还是云端。
"""
import os  # 读取环境变量
import requests  # 发 HTTP 请求调 API
import json  # 处理 JSON 数据

# ── 配置 ──
# DeepSeek API Key 从环境变量读取，不硬编码在代码里
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY", "")
# 如果没设环境变量就是空字符串，云端模式会报 401 错误

# 本地 LM Studio 的 API 地址和模型名
LOCAL_URL = "http://localhost:1234/v1/chat/completions"
LOCAL_MODEL = "google/gemma-4-26b-a4b"

# DeepSeek 云端 API 地址和模型名
CLOUD_URL = "https://api.deepseek.com/v1/chat/completions"
CLOUD_MODEL = "deepseek-chat"


class LLMClient:
    """统一 LLM 调用类，支持本地和云端一键切换"""

    def __init__(self, mode="local"):
        """
        初始化客户端
        mode: "local" 用 LM Studio，"cloud" 用 DeepSeek
        """
        self.mode = mode  # 当前模式
        self.messages = []  # 对话历史，存 [{"role":"user","content":"你好"}, ...]

    def switch(self, mode):
        """切换本地/云端模式"""
        self.mode = mode

    def set_system(self, prompt):
        """设置 system prompt（定义 AI 的角色/语气）"""
        self.messages = [{"role": "system", "content": prompt}]

    def add_message(self, role, content):
        """手动往对话历史里加一条消息"""
        self.messages.append({"role": role, "content": content})

    def clear(self):
        """清空对话历史"""
        self.messages = []

    def ask(self, prompt):
        """
        发消息并返回 AI 回复
        prompt: 用户输入的文本
        返回: AI 回复文本（出错了返回 "[错误] xxx"）
        """
        # 1. 把用户消息加入对话历史
        self.messages.append({"role": "user", "content": prompt})

        # 2. 根据当前模式选 URL、模型名和请求头
        if self.mode == "local":
            url = LOCAL_URL
            model = LOCAL_MODEL
            headers = {}  # LM Studio 不需要鉴权
        else:
            url = CLOUD_URL
            model = CLOUD_MODEL
            headers = {
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",  # 鉴权头
                "Content-Type": "application/json"
            }

        # 3. 构造 API 请求体（model + messages）
        payload = {
            "model": model,
            "messages": self.messages
        }

        # 4. 发 POST 请求，拿到回复
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=60)
            resp.raise_for_status()  # 状态码不是 2xx 就抛异常
            data = resp.json()  # 解析 JSON 响应
            reply = data["choices"][0]["message"]["content"]  # 提取回复文本
        except Exception as e:
            reply = f"[错误] {e}"  # 异常了就把错误信息当回复返回

        # 5. 把 AI 回复也加入对话历史
        self.messages.append({"role": "assistant", "content": reply})
        return reply

    def save_history(self, path):
        """保存对话历史到 JSON 文件"""
        with open(path, "w", encoding="utf-8") as f:
            # ensure_ascii=False → 中文正常显示，indent=2 → 缩进 2 格，好看
            json.dump(self.messages, f, ensure_ascii=False, indent=2)

    def load_history(self, path):
        """从 JSON 文件加载对话历史，文件不存在或损坏返回 False"""
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.messages = json.load(f)  # 覆盖当前 messages
            return True  # 加载成功
        except FileNotFoundError:
            return False  # 文件不存在，忽略（首次使用正常现象）
        except json.JSONDecodeError:
            return False  # 文件损坏，忽略

    def ask_stream(self, prompt):
        """
        流式发消息，返回生成器（一个字一个字往外蹦）
        用法：for chunk in client.ask_stream("你好"):
                  print(chunk, end="")
        """
        # 1. 记录用户消息
        self.messages.append({"role": "user", "content": prompt})

        # 2. 根据模式选参数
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

        # 3. 构造请求体，stream=True 表示要流式返回
        payload = {
            "model": model,
            "messages": self.messages,
            "stream": True
        }

        # 4. 发流式请求
        try:
            resp = requests.post(url, headers=headers, json=payload, stream=True, timeout=60)
            full_reply = ""  # 累积完整回复，最后存进 messages
            for line in resp.iter_lines():  # 逐行读 SSE 流
                if line:
                    line = line.decode("utf-8")  # bytes → 字符串
                    if line.startswith("data: "):  # SSE 格式：data: {...}
                        data_str = line[6:]  # 去掉 "data: " 前缀
                        if data_str.strip() == "[DONE]":
                            break  # 流结束了
                        try:
                            chunk = json.loads(data_str)  # 解析 JSON
                            delta = chunk["choices"][0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                full_reply += content  # 累积
                                yield content  # 逐个 yield 出去
                        except:
                            continue  # 解析失败就跳过这一行
            # 5. 流结束后把完整回复存入对话历史
            self.messages.append({"role": "assistant", "content": full_reply})
        except Exception as e:
            yield f"[错误] {e}"  # 异常也 yield 出去


# ── 测试代码（直接运行 python llm_client.py 时执行）──
if __name__ == "__main__":
    print("测试 LLMClient...\n")

    client = LLMClient(mode="local")  # 创建本地客户端
    client.set_system("你是一个友善的助手，回答简洁。")  # 设系统提示

    reply = client.ask("你好，用一句话介绍你自己")  # 发第一条消息
    print(f"本地回复：{reply}\n")

    client.switch("cloud")  # 切到云端
    reply2 = client.ask("用一句话介绍你自己")  # 发第二条消息
    print(f"云端回复：{reply2}\n")
