# users_dao.py

from database.base_dao import BaseDAO


class UsersDAO(BaseDAO):
    """
    Users 数据表对应的 DAO，负责用户相关的数据库操作
    """

    def add_user(self, name, id_card, phone=None, email=None):
        """
        插入用户信息
        :return: 新生成的 user_id，失败返回 None
        """
        sql = """
            INSERT INTO Users(name, id_card, phone, email)
            VALUES (%s, %s, %s, %s)
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(sql, (name, id_card, phone, email))
            conn.commit()
            new_id = cursor.lastrowid  # 获取生成的 user_id
            cursor.close()
            conn.close()
            return new_id
        except Exception as e:
            print(f">>> [数据库错误][add_user] {e}")
            return None

    def search_user(self, id_card):
        """
        根据身份证号查询单个用户
        返回字典，如果不存在返回 None
        """
        sql = "SELECT * FROM Users WHERE id_card=%s"
        return self.fetch_one(sql, (id_card,))

    def update_user(self, user_id, name=None, phone=None, email=None):
        """
        更新部分字段（动态生成 SQL）
        """
        fields = []
        params = []

        if name is not None:
            fields.append("name=%s")
            params.append(name)

        if phone is not None:
            fields.append("phone=%s")
            params.append(phone)

        if email is not None:
            fields.append("email=%s")
            params.append(email)

        if not fields:
            print("无字段可更新")
            return None

        sql = f"UPDATE Users SET {', '.join(fields)} WHERE user_id=%s"
        params.append(user_id)

        return self.execute(sql, params)


