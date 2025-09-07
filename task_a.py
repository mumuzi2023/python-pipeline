# task_a.py
# 功能：创建一个文件，并写入一行文字。
# 假设 `output_path` 变量会由执行环境注入。

print("--- 任务 A 开始执行 ---")

# 尝试导入 'requests' 包，我们在运行前会先安装它
import requests
print(f"任务 A: 成功导入 requests 包，版本: {requests.__version__}")

# 定义输出内容
content_to_write = "你好，这里是任务A。\n"

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(content_to_write)

print(f"任务 A: 已将内容写入到文件 '{output_path}'")
print("--- 任务 A 执行完毕 ---")