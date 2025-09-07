# controller.py
import os
import time
import tempfile
from redis import Redis
from rq import Queue

# ---- 新增配置 ----
REDIS_PORT = 16379
# -----------------

# --- 准备工作 ---
# 1. 连接到Redis
# ---- 修改连接 ----
redis_conn = Redis(port=REDIS_PORT)
# -----------------
q = Queue(connection=redis_conn)

# 2. 创建一个临时目录用于模块间数据传递
temp_dir = tempfile.mkdtemp(prefix="flow_run_")
print(f"临时数据目录已创建: {temp_dir}")

# 3. 读取任务代码文件
with open('task_a.py', 'r', encoding='utf-8') as f:
    task_a_code = f.read()
with open('task_b.py', 'r', encoding='utf-8') as f:
    task_b_code = f.read()

# --- 编排工作流 ---
print("\n--- 开始编排工作流 ---")

# 步骤 1: 安装 'requests' 包的任务
print("步骤 1: 将 'pip install requests' 任务加入队列...")
pip_job = q.enqueue('worker.execute_pip_install', 'requests')

# 步骤 2: 编排任务 A
task_a_output = os.path.join(temp_dir, "a_output.txt")
task_a_vars = {'output_path': task_a_output}
print(f"步骤 2: 将任务 A 加入队列，它将等待 pip 任务完成...")
job_a = q.enqueue(
    'worker.execute_python_code',
    task_a_code,
    task_a_vars,
    depends_on=pip_job
)

# 步骤 3: 编排任务 B
task_b_input = task_a_output
task_b_output = os.path.join(temp_dir, "final_output.txt")
task_b_vars = {'input_path': task_b_input, 'output_path': task_b_output}
print(f"步骤 3: 将任务 B 加入队列，它将等待任务 A 完成...")
job_b = q.enqueue(
    'worker.execute_python_code',
    task_b_code,
    task_b_vars,
    depends_on=job_a
)

print("\n所有任务已加入队列。等待执行完成...")
print(f"Pip Job ID: {pip_job.id}")
print(f"任务 A Job ID: {job_a.id}")
print(f"任务 B Job ID: {job_b.id}")


# --- 监控最终结果 ---
while not job_b.is_finished and not job_b.is_failed:
    time.sleep(1)
    print(f"等待任务 B 完成... (当前状态: {job_b.get_status()})")

if job_b.is_failed:
    print("\n--- 工作流执行失败 ---")
    exc_info = job_b.exc_info
    print(exc_info)
else:
    print("\n--- 工作流执行成功 ---")
    with open(task_b_output, 'r', encoding='utf-8') as f:
        final_result = f.read()
    print("最终输出文件内容:")
    print("--------------------")
    print(final_result)
    print("--------------------")

# 清理临时文件
import shutil
shutil.rmtree(temp_dir)
print(f"临时目录 {temp_dir} 已删除。")