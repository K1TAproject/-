# staff_dao.py

from database.base_dao import BaseDAO

class StaffDAO(BaseDAO):
    """
    Staff 数据表对应的 DAO，负责系统工作人员账号与角色管理
    """

    def add_staff(self, name, employee_no, role, phone=None, email=None):
        """
        添加员工
        返回生成的 staff_id
        """
        sql = """
            INSERT INTO Staff(name, employee_no, role, phone, email)
            VALUES (%s, %s, %s, %s, %s)
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(sql, (name, employee_no, role, phone, email))
            conn.commit()
            new_id = cursor.lastrowid
            cursor.close()
            conn.close()
            return new_id
        except Exception as e:
            print(">>> [数据库错误][add_staff] ", e)
            return None

    def search_staff(self, staff_id=None, employee_no=None):
        """
        查询单个员工信息
        :param staff_id: 员工ID
        :param employee_no: 工号
        :return: dict 或 None
        """
        sql = "SELECT * FROM Staff WHERE 1=1"
        params = []

        if staff_id is not None:
            sql += " AND staff_id=%s"
            params.append(staff_id)
        if employee_no is not None:
            sql += " AND employee_no=%s"
            params.append(employee_no)

        return self.fetch_one(sql, tuple(params))



