# AI 聊天助手

一个支持本地和云端切换的多轮对话工具，带对话保存和加载功能。

## 功能

- ✅ 多轮对话 — 记住上下文
- ✅ 本地/云端模型一键切换（LM Studio / DeepSeek）
- ✅ 对话历史保存和加载 — 退出后下次还能接着聊
- ✅ 终端版 + Streamlit 网页版双界面
- ✅ 统一入口 main.py

## 环境要求

- Python 3.10+
- 一个 LM Studio 实例（本地模式）或 DeepSeek API Key（云端模式）

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 设置 DeepSeek API Key（云端模式需要）
export DEEPSEEK_API_KEY=""

# 3. 启动（二选一）
python main.py              # 终端版
python main.py --web        # 网页版（Streamlit）
```

## 使用说明

### 终端版（CLI）

| 输入 | 作用 |
|:-----|:------|
| 直接打字 | 发送消息聊天 |
| `exit` | 保存对话并退出 |
| `save` | 手动保存当前对话 |
| `new` | 清空当前对话 |

### 网页版（Streamlit）

侧边栏操作区：
- **切换到本地/云端** — 切换模型
- **💾 保存对话** — 保存到文件
- **📂 加载对话** — 恢复上次对话
- **🗑️ 清空对话** — 清空历史

## 项目结构

```
my_assistant/
├── main.py               # 统一入口
├── llm_client.py         # LLM 调用类（含保存/加载）
├── cli.py                # 终端界面
├── app.py                # Streamlit 网页界面
├── requirements.txt      # 依赖清单
├── README.md             # 项目说明
└── .gitignore            # Git 忽略规则
```
