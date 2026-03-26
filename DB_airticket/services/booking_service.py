# booking_service.py

from database.flight_schedule_dao import FlightScheduleDAO
from database.reschedule_log_dao import RescheduleLogDAO
from services.flight_service import FlightService
from services.orders_service import OrdersService
from database.orders_dao import OrdersDAO


class BookingService:
    """
    机票预订业务逻辑服务类
    """

    def __init__(self):
        self.orders_service = OrdersService()
        self.schedule_dao = FlightScheduleDAO()
        self.log_dao = RescheduleLogDAO()
        self.flight_service=FlightService()
        self.orders_dao=OrdersDAO()


    # -------------------- 用户预订 --------------------

    def book_ticket(self, user_id, schedule_id):
        """
        用户预订机票
        1. 检查是否已有订单
        2. 检查剩余座位
        3. 创建订单
        4. 更新 booked_seats
        """
        success, message = self.orders_service.has_order(user_id, schedule_id)
        print(f">>> [BookingService] has_order 检查返回: success={success}, message='{message}'")
        if success:
            return False, message, None

        schedule = self.flight_service.search_schedules(schedule_id=schedule_id)
        if not schedule:
            return False, "航班排期不存在",None

        remaining_seats = schedule['capacity'] - schedule['booked_seats']
        if remaining_seats <= 0:
            return False, "该排班已无剩余座位",None

        # 创建订单
        success, message, order_id = self.orders_service.add_order(user_id, schedule_id)
        print(f">>> Service 层返回: {order_id}, success={success}")
        if not success or not order_id:
            return False, "创建订单失败", None

        # 更新已订座位数
        new_booked = schedule['booked_seats'] + 1
        success,message=self.flight_service.update_schedule(
            schedule_id=schedule_id,
            booked_seats=new_booked
        )
        if not success:
            return False, f"更新座位失败: {message}", None

        return True, "预订成功！", order_id

    # -------------------- 用户取消订单 --------------------

    def cancel_ticket(self, order_id):
        """
        用户取消订单
        1. 修改订单状态
        2. 更新航班已订座位数
        """
        order = self.orders_service.search_orders(order_id=order_id)
        if not order:
            return False, "订单不存在"
        if order['status'] == '已取消':
            return False, "订单已取消"

        # 修改订单状态
        success, message = self.orders_service.update_order(order_id, status='已取消')
        if success:
            print(f">>> [BookingService] 订单 {order_id} 状态更新成功: {message}")
        else:
            print(f">>> [BookingService] 订单 {order_id} 状态更新失败: {message}")

        # 更新航班排期 booked_seats
        schedule = self.flight_service.search_schedules(schedule_id=order['schedule_id'])
        if not schedule:
            return False,"航班排期不存在"

        new_booked = max(schedule['booked_seats'] - 1, 0)
        success,message=self.flight_service.update_schedule(
            schedule_id=order['schedule_id'],
            booked_seats=new_booked
        )
        if not success:
            return False,f"更新座位失败: {message}"

        return True, "订单已成功取消"

    # -------------------- 用户改签 --------------------

    def reschedule_ticket(self, order_id, new_schedule_id, user_id=None, staff_id=None):
        """
        用户改签
        1. 检查旧订单是否存在
        2. 检查新航班是否存在并有剩余座位
        3. 原订单状态改为 '已改签'
        4. 生成新订单（复用 book_ticket）
        5. 更新 old 航班 booked_seats
        6. 记录改签日志
        """

        print(
            f">>> [BookingService] 开始改签: order_id={order_id}, "
            f"new_schedule_id={new_schedule_id}, "
            f"user_id={user_id}, "
            f"staff_id={staff_id}"
        )

        # 1. 获取旧订单
        order = self.orders_service.search_orders(order_id=order_id)
        if not order:
            return False, "订单不存在"
        print(f">>> [BookingService] 旧订单详情: {order}")

        # 2. 获取新航班
        new_schedule = self.flight_service.search_schedules(schedule_id=new_schedule_id)
        if not new_schedule:
            print(">>> [BookingService] 新航班排期不存在")
            return False, "新航班排期不存在"
        print(f">>> [BookingService] 新航班排期详情: {new_schedule}")

        remaining_seats = new_schedule['capacity'] - new_schedule['booked_seats']
        print(f">>> [BookingService] 新航班剩余座位: {remaining_seats}")
        if remaining_seats <= 0:
            return False, "新航班座位已满"

        # 3. 修改旧订单状态
        success, message = self.orders_service.update_order(order_id, status="已改签")
        if success:
            print(f">>> [BookingService] 旧订单 {order_id} 状态更新成功: {message}")
        else:
            print(f">>> [BookingService] 旧订单 {order_id} 状态更新失败: {message}")

        # 4. 生成新订单
        success, message, new_order_id = self.book_ticket(user_id, new_schedule_id)
        print(
            f">>> [BookingService] 调用 book_ticket 返回: success={success}, "
            f"message='{message}', "
            f"new_order_id={new_order_id}"
        )
        if not success or not new_order_id:
            # 如果新订单生成失败，回滚旧订单状态
            rollback_success, rollback_message = self.orders_service.update_order(order_id, status="已预定")
            if rollback_success:
                print(f">>> [BookingService] 新订单生成失败，旧订单 {order_id} 状态回滚成功: {rollback_message}")
            else:
                print(f">>> [BookingService] 新订单生成失败，旧订单 {order_id} 状态回滚失败: {rollback_message}")
            return False, "生成新订单失败"

        # 5. 更新旧航班已订座位
        old_schedule = self.flight_service.search_schedules(schedule_id=order['schedule_id'])
        if old_schedule:
            new_booked=max(old_schedule['booked_seats'] - 1, 0)
            success,message=self.flight_service.update_schedule(
                schedule_id=old_schedule['schedule_id'],
                booked_seats=new_booked
            )
            if success:
                print(f">>> [BookingService] 旧航班 {old_schedule['schedule_id']} booked_seats 更新为 {old_schedule['booked_seats'] - 1}")
            else:
                print(f">>> [BookingService] 更新旧航班 {old_schedule['schedule_id']} booked_seats 失败: {message}")
        else:
            print(f">>> [BookingService] 旧航班 {order['schedule_id']} 不存在，无法更新 booked_seats")

        # 6. 记录改签日志
        self.log_dao.add_log(order_id, old_schedule['schedule_id'], new_schedule_id,
                             user_id=user_id, staff_id=staff_id)
        print(f">>> [BookingService] 改签日志已记录 (order_id={order_id})")

        return True, f"改签成功。"



