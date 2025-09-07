# worker.py
import os
import subprocess
import sys

# 这个文件现在只定义任务函数

def execute_python_code(code_string, global_vars):
    """
    执行一串Python代码。
    如果执行成功，函数正常返回。
    如果执行失败，函数必须抛出异常，以便RQ能捕获到失败状态。
    """
    try:
        exec(code_string, global_vars)
    except Exception:
        # 打印详细错误信息到Worker的日志中，方便调试
        print(f"!!! 执行代码时发生错误 !!!")
        # 重新抛出异常，这一点至关重要！
        # RQ会捕获这个异常，并将Job标记为failed
        raise

def execute_pip_install(package_name):
    """
    执行 pip install 命令。
    subprocess.check_call 在命令失败时会自动抛出异常。
    """
    print(f"--- 开始安装 {package_name} ---")
    # 我们不再需要try...except，因为check_call失败时会自己抛异常
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', package_name])
    print(f"--- 成功安装 {package_name} ---")