"""
cli.py — 终端版聊天助手（带对话保存）
────────────────────────────────────
在命令行里和 AI 聊天，支持保存/加载/清空历史。
"""
from llm_client import LLMClient  # 导入统一 LLM 调用类


def main():
    """CLI 版聊天助手的入口函数"""
    # 1. 创建客户端，默认走本地 LM Studio
    client = LLMClient(mode="local")

    # 2. 尝试加载上次保存的对话历史（没有就算了）
    client.load_history("chat_history.json")

    # 3. 打印欢迎信息和快捷键提示
    print("🤖 AI 聊天助手（终端版）")
    print("输入 exit 退出 | 输入 save 保存 | 输入 new 清空历史")
    print()  # 空一行，视觉上更清爽

    # 4. 主循环：不停读用户输入，直到退出
    while True:
        # 等待用户输入一行文字
        user = input("你: ")

        # --- 检查是不是命令（不是聊天内容）---
        if user == "exit":
            # 退出前自动保存对话历史
            client.save_history("chat_history.json")
            print("已保存对话历史，再见！")
            break  # 跳出 while 循环，结束程序

        if user == "save":
            # 手动保存，不退出
            client.save_history("chat_history.json")
            print("✅ 对话已保存")
            continue  # 跳过本轮，回到循环开头等下一句

        if user == "new":
            # 清空当前对话历史，重新开始
            client.clear()
            print("🔄 对话已清空")
            continue

        # --- 不是命令 → 发给 AI ---
        reply = client.ask(user)  # 调 LLM，拿到回复
        print(f"AI: {reply}\n")  # 打印回复，末尾空一行


# 直接运行 python cli.py 时执行 main()
if __name__ == "__main__":
    main()
