# task_b.py

# `data_from_a` 是由 Worker 根据 Controller 的指令注入的
print(f"[Task B] 接收到来自任务A的DataFrame:\n{data_from_a}")

# 对数据进行处理
total_value = data_from_a['value'].sum()
final_result = {
    "message": "任务B处理完毕",
    "total_value": int(total_value) # 确保类型可被JSON序列化
}

# 将自己的结果赋给 `return_value`
return_value = final_result
print(f"[Task B] 已处理数据，最终结果赋值给 return_value。")