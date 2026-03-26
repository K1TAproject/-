# flight_schedule_dao.py

from database.base_dao import BaseDAO

class FlightScheduleDAO(BaseDAO):
    """
    Flight_Schedule 表对应的 DAO
    """

    def add_schedule(
            self,
            flight_id,
            flight_date,
            departure_time,
            arrival_time,
            status='正常',
            booked_seats=0
    ):
        """
        添加航班排班
        返回生成的 schedule_id
        """
        sql = """
            INSERT INTO Flight_Schedule
            (flight_id, flight_date, departure_time, arrival_time, status, booked_seats)
            VALUES (%s, %s, %s, %s, %s, %s)
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute(sql, (
                flight_id,
                flight_date,
                departure_time,
                arrival_time,
                status,
                booked_seats
            ))
            conn.commit()
            new_id = cursor.lastrowid
            cursor.close()
            conn.close()
            return new_id

        except Exception as e:
            print(">>> [数据库错误][add_schedule] ", e)
            return None


    def update_schedule(
            self,
            schedule_id,
            flight_id=None,
            flight_date=None,
            departure_time=None,
            arrival_time=None,
            status=None,
            booked_seats=None
    ):
        """
        通用更新排班信息方法，可按需更新字段
        """
        fields = []
        params = []

        if flight_id is not None:
            fields.append("flight_id=%s")
            params.append(flight_id)
        if flight_date is not None:
            fields.append("flight_date=%s")
            params.append(flight_date)
        if departure_time is not None:
            fields.append("departure_time=%s")
            params.append(departure_time)
        if arrival_time is not None:
            fields.append("arrival_time=%s")
            params.append(arrival_time)
        if status is not None:
            fields.append("status=%s")
            params.append(status)
        if booked_seats is not None:
            fields.append("booked_seats=%s")
            params.append(booked_seats)

        if not fields:
            return False  # 没有需要更新的字段

        sql = f"UPDATE Flight_Schedule SET {', '.join(fields)} WHERE schedule_id=%s"
        params.append(schedule_id)

        try:
            self.execute(sql, tuple(params))
            return True
        except Exception as e:
            print(">>> [FlightScheduleDAO] 更新排班信息失败:", e)
            return False


    def delete_schedule(
            self,
            schedule_id
    ):
        """
        删除排期
        """
        sql = "DELETE FROM Flight_Schedule WHERE schedule_id=%s"

        try:
            result=self.execute(sql,(schedule_id,))
            return result is not None and result > 0
        except Exception as e:
            print(">>> [FlightScheduleDAO] 删除排班失败:", e)
            return False


    def search_schedules(
            self,
            schedule_id=None,  # 精确查找某个排班
            flight_id=None,  # 精确查找某个航班的所有排班
            flight_no=None,  # 航班号筛选
            origin=None,  # 出发地筛选
            destination=None,  # 目的地筛选
            flight_date=None,  # 航班日期筛选
            status=None  # 排班状态筛选
    ):
        """
        根据条件查询航班排期（可选过滤 schedule_id, flight_id, flight_no, origin,
        destination, flight_date, status）
        返回列表，每项为 dict，包含 Flight_Schedule 和 Flights 信息
        """
        sql = """
            SELECT fs.*, f.flight_no, f.origin, f.destination, f.plane_model, f.capacity
            FROM Flight_Schedule fs
            JOIN Flights f ON fs.flight_id = f.flight_id
            WHERE 1=1
        """
        params = []

        if schedule_id is not None:
            sql += " AND fs.schedule_id=%s"
            params.append(schedule_id)
        if flight_id is not None:
            sql += " AND fs.flight_id=%s"
            params.append(flight_id)
        if flight_no is not None:
            sql += " AND f.flight_no=%s"
            params.append(flight_no)
        if origin is not None:
            sql += " AND f.origin=%s"
            params.append(origin)
        if destination is not None:
            sql += " AND f.destination=%s"
            params.append(destination)
        if flight_date is not None:
            sql += " AND fs.flight_date=%s"
            params.append(flight_date)
        if status is not None:
            sql += " AND fs.status=%s"
            params.append(status)

        sql += " ORDER BY fs.departure_time"

        return self.fetch_all(sql, tuple(params))


