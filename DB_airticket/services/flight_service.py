# flight_service.py

from database.flights_dao import FlightsDAO
from database.flight_schedule_dao import FlightScheduleDAO

class FlightService:
    """
    航班业务逻辑服务类
    """

    def __init__(self):
        self.flights_dao = FlightsDAO()
        self.schedule_dao = FlightScheduleDAO()

    # -------------------- 航班管理 --------------------

    def add_flight(self, flight_no, origin, destination, plane_model, capacity):
        """
        封装 FlightDAO 的 add_flight 方法
        返回: (success: bool, message: str, new_flight_id: int|None)
        """
        new_id = self.flights_dao.add_flight(flight_no, origin, destination, plane_model, capacity)

        if new_id:
            return True, f"航班 {flight_no} 添加成功", new_id
        else:
            return False, f"航班 {flight_no} 添加失败", None


    def update_flight(self, flight_id, flight_no=None, origin=None, destination=None, plane_model=None, capacity=None):
        success = self.flights_dao.update_flight(
            flight_id,
            flight_no=flight_no,
            origin=origin,
            destination=destination,
            plane_model=plane_model,
            capacity=capacity
        )

        if success:
            return True, f"航班ID {flight_id} 更新成功"
        else:
            return False, f"航班ID {flight_id} 更新失败或无可更新字段"


    def delete_flight(self, flight_id):
        success = self.flights_dao.delete_flight(flight_id)
        if success:
            return True, f"航班ID {flight_id} 删除成功"
        else:
            return False, f"航班ID {flight_id} 删除失败"


    def search_flights(
            self,
            flight_id=None,
            flight_no=None,
            origin=None,
            destination=None,
            plane_model=None,
            capacity=None
    ):
        """
        Service 层封装，按需求返回单条 dict 或多条 list[dict]
        """
        flights = self.flight_dao.search_flights(
            flight_id=flight_id,
            flight_no=flight_no,
            origin=origin,
            destination=destination,
            plane_model=plane_model,
            capacity=capacity
        )

        # 如果查询条件指定了 flight_id 或 flight_no，返回第一条记录或 None
        if (flight_id is not None or flight_no is not None) and flights:
            return flights[0]

        return flights


    # -------------------- 航班排期管理 --------------------

    def add_schedule(self, flight_id, flight_date, departure_time,
                     arrival_time, status='正常', booked_seats=0):
        """
        封装 ScheduleDAO 的 add_schedule 方法
        返回: (success: bool, message: str, new_schedule_id: int|None)
        """
        schedule_id = self.schedule_dao.add_schedule(
            flight_id, flight_date, departure_time,
            arrival_time, status, booked_seats
        )

        if schedule_id:
            return True, "排班添加成功", schedule_id
        else:
            return False, "排班添加失败", None

    def update_schedule(self, schedule_id, flight_id=None, flight_date=None,
                        departure_time=None, arrival_time=None, status=None,
                        booked_seats=None):
        success=self.schedule_dao.update_schedule(
            schedule_id,
            flight_id=flight_id,
            flight_date=flight_date,
            departure_time=departure_time,
            arrival_time=arrival_time,
            status=status,
            booked_seats=booked_seats
        )

        if success:
            return True, f"排班ID {schedule_id} 更新成功"
        else:
            return False, f"排班ID {schedule_id} 更新失败或无可更新字段"


    def delete_schedule(self, schedule_id):
        return self.schedule_dao.delete_schedule(schedule_id)


    def search_schedules(self, schedule_id=None, flight_id=None, origin=None, destination=None,
                         flight_date=None, status='正常'):
        """
        查询可预订航班排期，并计算剩余座位
        """
        schedules = self.schedule_dao.search_schedules(
            schedule_id=schedule_id,
            flight_id=flight_id,
            origin=origin,
            destination=destination,
            flight_date=flight_date,
            status=status
        )

        # 使用内部方法统一计算剩余座位
        schedules = self._attach_remaining_seats(schedules)

        # 如果只查询单个 schedule_id，返回单条记录而非列表
        if schedule_id and schedules:
            return schedules[0]
        return schedules


    # 辅助方法：计算剩余座位
    def _attach_remaining_seats(self, schedules):
        for s in schedules:
            if 'capacity' in s and 'booked_seats' in s:
                s['remaining_seats'] = s['capacity'] - s['booked_seats']
            else:
                s['remaining_seats'] = '未知'
        return schedules


