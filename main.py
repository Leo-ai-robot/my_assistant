"""
main.py — 统一入口
─────────────────
根据命令行参数决定启动 CLI 终端版还是 Streamlit 网页版。
"""
import sys  # 读取命令行参数


def main():
    """判断用户要启动哪个版本，然后启动它"""
    # 检查命令行参数中是否有 --web
    if len(sys.argv) > 1 and sys.argv[1] == "--web":
        # 用户输入了 python main.py --web → 启动 Streamlit 网页版
        print("正在启动网页版...")  # 给个提示，避免白屏等待
        import subprocess  # 调用系统命令
        subprocess.run(["streamlit", "run", "app.py"])  # 等价于在终端敲 streamlit run app.py
    else:
        # 不加参数 / 加其他参数 → 启动 CLI 终端版
        from cli import main as cli_main  # 从 cli.py 导入入口函数
        cli_main()  # 调用终端版的 main()


# 当直接执行 python main.py 时，__name__ 等于 "__main__"，执行 main()
# 当被其他文件 import 时，__name__ 不等于 "__main__"，不执行
if __name__ == "__main__":
    main()
