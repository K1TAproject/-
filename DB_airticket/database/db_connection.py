import pymysql

# =============================
# 数据库配置信息
# =============================
MYSQL_USERNAME = "root"
MYSQL_PASSWORD = "@Mmo200506"
MYSQL_DB_SERVER = "localhost"
MYSQL_DB_NAME = "airticketbookingsystem"


# =============================
# 获取数据库连接
# =============================
def get_connection():
    """
    创建并返回数据库连接对象

    Returns:
        connection (pymysql.Connection): 成功时返回连接对象，否则返回 None
    """
    try:
        connection = pymysql.connect(
            host=MYSQL_DB_SERVER,
            user=MYSQL_USERNAME,
            password=MYSQL_PASSWORD,
            database=MYSQL_DB_NAME,
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor
        )
        print(">>> [数据库] 连接成功")
        return connection
    except Exception as e:
        print(">>> [数据库] 连接失败！")
        print("错误信息：", e)
        return None


# =============================
# 模块自测（独立运行）
# =============================
if __name__ == "__main__":
    conn = get_connection()
    if conn:
        # 测试：打印当前表
        try:
            with conn.cursor() as cursor:
                cursor.execute("SHOW TABLES;")
                tables = cursor.fetchall()
                print("当前数据库中的表：", tables)
        finally:
            conn.close()
            print(">>> [数据库] 连接已关闭")
