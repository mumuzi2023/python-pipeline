# task_a.py
import pandas as pd

# RESOURCES 是由 Worker 从当前会话注入的、包含所有受保护资源的对象
main_db_pool = RESOURCES.get('main_db')

if main_db_pool:
    conn = main_db_pool.get_connection()
    print(f"[Task A] 成功从受保护的资源中获取到连接: {conn}")

print("[Task A] 正在创建一个Pandas DataFrame...")
data = {'id': [i for i in range(5)], 'value': [i * i for i in range(5)]}
df = pd.DataFrame(data)

# 这是新的输出方式：将结果赋给 `return_value`
return_value = df
print(f"[Task A] 已生成DataFrame，并赋值给 return_value。")