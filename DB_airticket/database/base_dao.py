# base_dao.py

"""
BaseDAO 提供所有 DAO 公共使用的数据库操作方法。
其他 DAO 文件继承该类后，可以直接调用 execute / fetch 方法。
"""

from database.db_connection import get_connection


class BaseDAO:
    """
    数据库基础操作类
    封装增删改查的通用方法，适配 PyMySQL
    """

    def __init__(self):
        self.get_connection = get_connection  # 引用数据库连接函数

    # =====================
    # 查询单条记录
    # =====================
    def fetch_one(self, sql, params=None):
        """
        执行查询单条记录的 SQL

        :param sql: SQL 语句
        :param params: 可选参数
        :return: dict 或 None
        """
        conn = self.get_connection()
        if not conn:
            return None
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                result = cursor.fetchone()  # PyMySQL DictCursor 已返回字典
            return result
        except Exception as e:
            print(">>> [数据库] 查询单条记录失败：", e)
            return None
        finally:
            conn.close()

    # =====================
    # 查询多条记录
    # =====================
    def fetch_all(self, sql, params=None):
        """
        执行查询多条记录的 SQL

        :param sql: SQL 语句
        :param params: 可选参数
        :return: list[dict] 或空列表
        """
        conn = self.get_connection()
        if not conn:
            return []
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, params)
                result = cursor.fetchall()  # PyMySQL DictCursor 已返回字典列表
            return result
        except Exception as e:
            print(">>> [数据库] 查询多条记录失败：", e)
            return []
        finally:
            conn.close()

    # =====================
    # 执行增删改操作
    # =====================
    def execute(self, sql, params=None):
        """
        执行 INSERT/UPDATE/DELETE 操作

        :param sql: SQL 语句
        :param params: 可选参数
        :return: 影响行数 或 None
        """
        conn = self.get_connection()
        if not conn:
            return None
        try:
            with conn.cursor() as cursor:
                affected = cursor.execute(sql, params)
                conn.commit()
            return affected
        except Exception as e:
            print(">>> [数据库] 执行 SQL 失败：", e)
            conn.rollback()
            return None
        finally:
            conn.close()
