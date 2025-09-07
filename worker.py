# worker.py (Final Corrected Version)
import os
import subprocess
import sys
import uuid
from redis import Redis  # 新增导入
from rq.job import Job  # 新增导入

# --- 会话维护核心 (无变化) ---
WORKFLOW_SESSIONS = {}


def get_or_create_session(run_id):
    if run_id not in WORKFLOW_SESSIONS:
        print(f"--> [Worker] 为 run_id '{run_id}' 创建了一个新的会话。")
        WORKFLOW_SESSIONS[run_id] = {"resources": {}, "data_store": {}}
    return WORKFLOW_SESSIONS[run_id]


# --- 资源创建与包安装函数 (无变化) ---
class DummyDBPool:
    def __init__(self, dsn):
        self.dsn = dsn;
        self.connections_made = 0
        print(f"--- [用户代码] 成功创建了到 '{self.dsn}' 的连接池对象。")

    def get_connection(self):
        self.connections_made += 1;
        return f"DUMMY_CONNECTION_TO_{self.dsn}"


def create_managed_resource(run_id, resource_name, creation_code_string):
    session = get_or_create_session(run_id)
    print(f"--> [Worker] 在会话 '{run_id}' 中准备创建资源 '{resource_name}'...")
    exec_globals = {"return_value": None}
    try:
        exec(creation_code_string, exec_globals)
        resource_object = exec_globals.get("return_value")
        if resource_object is None: raise ValueError("资源创建代码没有将对象赋值给 return_value。")
        session["resources"][resource_name] = resource_object
        print(f"--> [Worker] 成功创建并保护了资源 '{resource_name}'。")
        return True
    except Exception:
        print(f"!!! [Worker] 创建资源 '{resource_name}' 时发生错误 !!!");
        raise


def install_package(package_name):
    print(f"--- (使用 uv) 开始安装 {package_name} ---")
    subprocess.check_call(['uv', 'pip', 'install', package_name])
    print(f"--- (使用 uv) 成功安装 {package_name} ---")


# --- 核心执行与数据获取函数 (核心修改) ---
def resolve_data_key(data_key_or_ref):
    """
    解析数据Key。如果它是一个Job引用，就去获取那个Job的结果。
    """
    if isinstance(data_key_or_ref, dict) and 'job_id' in data_key_or_ref:
        # 这是一个Job引用，需要从Redis获取它的结果
        job_id = data_key_or_ref['job_id']
        # 需要连接到Redis来获取Job对象
        # 注意：这里的连接参数需要和你的Controller/Worker启动时一致
        redis_conn = Redis(port=16379)
        job = Job.fetch(job_id, connection=redis_conn)
        return job.result
    # 否则，它就是一个直接的Key
    return data_key_or_ref


def execute_task_in_session(run_id, task_code_string, input_data_keys=None):
    session = get_or_create_session(run_id)
    if input_data_keys is None: input_data_keys = {}

    global_vars = {"RESOURCES": session["resources"], "return_value": None}

    for var_name, data_key_ref in input_data_keys.items():
        # 在这里解析，获取真正的data_key
        actual_data_key = resolve_data_key(data_key_ref)
        if actual_data_key in session["data_store"]:
            global_vars[var_name] = session["data_store"][actual_data_key]
        else:
            raise KeyError(f"在会话 '{run_id}' 的DATA_STORE中找不到Key: {actual_data_key}")

    try:
        exec(task_code_string, global_vars)
    except Exception:
        print(f"!!! [Worker] 在会话 '{run_id}' 中执行任务时发生错误 !!!"); raise

    output_data = global_vars.get("return_value")
    if output_data is not None:
        output_key = str(uuid.uuid4())
        session["data_store"][output_key] = output_data
        return output_key
    return None


def get_data_from_session(run_id, data_key_ref):
    session = get_or_create_session(run_id)
    # 同样需要解析
    actual_data_key = resolve_data_key(data_key_ref)
    return session.get("data_store", {}).get(actual_data_key)