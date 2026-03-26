# reschedule_log_dao.py

from database.base_dao import BaseDAO

class RescheduleLogDAO(BaseDAO):
    """
    Reschedule_Log 表对应的 DAO
    """

    def add_log(self, order_id, old_schedule_id, new_schedule_id, user_id=None, staff_id=None):
        """
        添加改签记录
        """
        sql = """
            INSERT INTO Reschedule_Log(order_id, old_schedule_id, new_schedule_id, user_id, staff_id)
            VALUES (%s, %s, %s, %s, %s)
        """
        return self.execute(sql, (order_id, old_schedule_id, new_schedule_id, user_id, staff_id))

