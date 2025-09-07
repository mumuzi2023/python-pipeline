# controller.py
import time
import uuid
from redis import Redis
from rq import Queue, job

# --- 准备工作 (无变化) ---
REDIS_PORT = 16379
redis_conn = Redis(port=REDIS_PORT)
q = Queue(connection=redis_conn)

run_id = f"run-{uuid.uuid4()}"
print(f"为本次工作流生成会话ID: {run_id}")

with open('create_db_pool.py', 'r', encoding='utf-8') as f:
    create_pool_code = f.read()
with open('task_a.py', 'r', encoding='utf-8') as f:
    task_a_code = f.read()
with open('task_b.py', 'r', encoding='utf-8') as f:
    task_b_code = f.read()

# --- 编排工作流 (无变化) ---
print("\n--- 开始基于会话的工作流编排 ---")
resource_job = q.enqueue('worker.create_managed_resource', run_id, 'main_db', create_pool_code)
pip_job = q.enqueue('worker.install_package', 'pandas', depends_on=resource_job)
job_a = q.enqueue('worker.execute_task_in_session', run_id, task_a_code, input_data_keys={}, depends_on=pip_job)
job_b = q.enqueue('worker.execute_task_in_session', run_id, task_b_code,
                  input_data_keys={'data_from_a': {'job_id': job_a.id}}, depends_on=job_a)
final_result_job = q.enqueue('worker.get_data_from_session', run_id, {'job_id': job_b.id}, depends_on=job_b)

# --- 监控 (核心修改) ---
print("\n所有任务已编排。等待最终结果...")

timeout = 60  # 设置60秒超时
start_time = time.time()
final_result = None

# 使用最可靠的轮询循环来等待结果
while time.time() - start_time < timeout:
    # .refresh() 从 Redis 更新 Job 对象的最新状态
    final_result_job.refresh()

    if final_result_job.is_finished:
        print("\n--- 工作流执行成功 ---")
        # 任务成功完成后，安全地访问 .result 属性
        final_result = final_result_job.result
        print("最终从Worker会话中获取的结果:")
        print("--------------------")
        print(final_result)
        print("--------------------")
        break  # 成功，退出循环

    if final_result_job.is_failed:
        print("\n--- 工作流执行失败 ---")
        print(final_result_job.exc_info)
        break  # 失败，退出循环

    # 如果任务还未结束，等待1秒再查询
    print(f"等待中... (任务状态: {final_result_job.get_status()})")
    time.sleep(1)
else:
    # 如果 while 循环因为超时而结束
    print("\n--- 等待最终结果超时 ---")