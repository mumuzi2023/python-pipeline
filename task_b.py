# task_b.py
# 功能：读取任务A产生的文件，追加一行文字。
# 假设 `input_path` 和 `output_path` 变量会由执行环境注入。

import time

print("--- 任务 B 开始执行 ---")

# 读取上一个任务的输出
with open(input_path, 'r', encoding='utf-8') as f:
    content_from_a = f.read()

print(f"任务 B: 读取到内容 - '{content_from_a.strip()}'")

# 模拟一些工作
time.sleep(2)

# 追加新内容
final_content = content_from_a + "任务B在任务A之后顺利执行。\n"

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(final_content)

print(f"任务 B: 已将最终内容写入到 '{output_path}'")
print("--- 任务 B 执行完毕 ---")