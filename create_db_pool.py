# create_db_pool.py

# 这是一个模拟的数据库连接池类
class DummyDBPool:
    def __init__(self, dsn):
        self.dsn = dsn
        self.connections_made = 0
        print(f"--- [用户代码] 成功创建了到 '{self.dsn}' 的连接池对象。")

    def get_connection(self):
        self.connections_made += 1
        return f"DUMMY_CONNECTION_TO_{self.dsn}"

# 创建连接池实例
pool = DummyDBPool('postgresql://user:pass@host/db')

# 关键：将要被“保护”的资源对象赋值给 return_value
return_value = pool