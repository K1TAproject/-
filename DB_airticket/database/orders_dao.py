# orders_dao.py

from database.base_dao import BaseDAO

class OrdersDAO(BaseDAO):
    """
    Orders 表对应的 DAO
    """

    def add_order(self, user_id, schedule_id):
        sql = "INSERT INTO Orders(user_id, schedule_id) VALUES (%s, %s)"
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(sql, (user_id, schedule_id))
                conn.commit()
                print(">>> DAO 层新订单ID:", cursor.lastrowid)  # 调试用
                return cursor.lastrowid  # 返回新订单的 order_id
        except Exception as e:
            conn.rollback()
            return None
        finally:
            conn.close()

    def update_order(
            self,
            order_id,
            user_id=None,
            schedule_id=None,
            status=None
    ):
        """
        通用更新订单信息方法，可按需更新字段
        返回 True/False 表示是否成功
        """
        fields = []
        params = []

        if user_id is not None:
            fields.append("user_id=%s")
            params.append(user_id)
        if schedule_id is not None:
            fields.append("schedule_id=%s")
            params.append(schedule_id)
        if status is not None:
            fields.append("status=%s")
            params.append(status)

        if not fields:
            print(">>> [OrdersDAO] 无字段可更新")
            return False

        sql = f"UPDATE Orders SET {', '.join(fields)} WHERE order_id=%s"
        params.append(order_id)

        try:
            return self.execute(sql, tuple(params))
        except Exception as e:
            print(">>> [OrdersDAO] 更新订单失败:", e)
            return False

    def search_orders(
            self,
            order_id=None,
            user_id=None,
            schedule_id=None,
            status=None
    ):
        """
        查询订单信息，并附带航班排期与航班信息
        返回列表，每项为 dict
        """
        sql = """
            SELECT o.*, 
                   fs.flight_date, fs.departure_time, fs.arrival_time, fs.status AS schedule_status,
                   f.flight_no, f.origin, f.destination, f.plane_model, f.capacity
            FROM Orders o
            JOIN Flight_Schedule fs ON o.schedule_id = fs.schedule_id
            JOIN Flights f ON fs.flight_id = f.flight_id
            WHERE 1=1
        """
        params = []

        if order_id is not None:
            sql += " AND o.order_id=%s"
            params.append(order_id)
        if user_id is not None:
            sql += " AND o.user_id=%s"
            params.append(user_id)
        if schedule_id is not None:
            sql += " AND o.schedule_id=%s"
            params.append(schedule_id)
        if status is not None:
            sql += " AND o.status=%s"
            params.append(status)

        sql += " ORDER BY o.booking_time DESC"

        return self.fetch_all(sql, tuple(params))


    def has_order(self, user_id, schedule_id):
        """
        检查用户是否已预订指定航班排班
        已取消或已改签的订单不算
        """
        sql = """
            SELECT 1 
            FROM Orders 
            WHERE user_id=%s 
              AND schedule_id=%s 
              AND status = '已预定'
            LIMIT 1
        """
        result = self.fetch_one(sql, (user_id, schedule_id))
        return bool(result)

