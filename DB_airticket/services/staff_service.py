# staff_service.py

from database.staff_dao import StaffDAO
from database.users_dao import UsersDAO
from services.booking_service import BookingService
from services.flight_service import FlightService
from services.orders_service import OrdersService

class StaffService:
    """
    员工业务逻辑服务类
    """

    def __init__(self):
        self.staff_dao = StaffDAO()
        self.users_dao = UsersDAO()
        self.booking_service = BookingService()
        self.flight_service=FlightService()
        self.orders_service=OrdersService()


    # -------------------- 代理改签 --------------------

    def reschedule_user_ticket(self, order_id, new_schedule_id, staff_id):
        """
        员工代理用户改签
        内部调用 BookingService.reschedule_ticket
        """
        print(
            f">>> [StaffService] 代理改签请求：order_id={order_id}, new_schedule_id={new_schedule_id}, staff_id={staff_id}")

        # 获取旧订单
        order = self.orders_service.search_orders(order_id=order_id)
        if not order:
            print(">>> [StaffService] 旧订单不存在")
            return False,"旧订单不存在"

        # 输出旧订单详情（表格形式）
        print("\n=== 待改签订单详情 ===")
        print(f"{'订单ID':<8} {'用户ID':<8} {'航班排班ID':<12} {'订单状态':<10}")
        print(f"{order['order_id']:<8} {order['user_id']:<8} {order['schedule_id']:<12} {order['status']:<10}")

        # 获取新航班排期信息
        new_schedule = self.flight_service.search_schedules(schedule_id=new_schedule_id)
        if not new_schedule:
            print(">>> [StaffService] 新排班不存在")
            return False, "新排班不存在"

        # 输出新排班详情（表格形式）
        print("\n=== 可改签新排班列表 ===")
        print(f"{'排班ID':<8} {'航班号':<8} {'出发时间':<20} {'到达时间':<20} {'剩余座位':<10}")
        remaining_seats = new_schedule['capacity'] - new_schedule['booked_seats']
        print(
            f"{new_schedule['schedule_id']:<8} "
            f"{new_schedule['flight_no']:<8} "
            f"{str(new_schedule['departure_time']):<20} "
            f"{str(new_schedule['arrival_time']):<20} "
            f"{remaining_seats:<10}"
        )

        # 调用 BookingService 完成改签
        success, message = self.booking_service.reschedule_ticket(
            order_id,
            new_schedule_id,
            user_id=order['user_id'],
            staff_id=staff_id
        )

        # 输出结果
        print(f"\n>>> [StaffService] 改签执行结果: success={success}, message='{message}'")
        return success, message
    # -------------------- 员工登录 --------------------

    def login(self, employee_no, phone_or_email):
        """
        员工登录（Service层）
        返回：success(bool), message(str), staff(dict or None)
        """

        staff = self.search_staff(employee_no)
        # search_staff 返回 (success, message, staff_dict)
        success, msg, staff = self.search_staff(employee_no=employee_no)
        print(f">>> [StaffService] search_staff 返回: success={success}, message='{msg}'")

        if not success:
            return False, msg, None
        if not staff:
            return False, "员工不存在。", None
        if phone_or_email not in (staff["phone"], staff["email"]):
            return False, "验证失败：手机号或邮箱不匹配。", None
        return True, "登录成功", staff


    def add_staff(self, name, employee_no, role, phone=None, email=None):
        staff_id = self.staff_dao.add_staff(name, employee_no, role, phone, email)
        if staff_id:
            return True, "员工添加成功", staff_id
        else:
            return False, "员工添加失败", None

    def search_staff(self, staff_id=None, employee_no=None):
        """
        封装查询员工
        :return: (success, message, staff_dict)
        """
        staff = self.staff_dao.search_staff(staff_id=staff_id, employee_no=employee_no)
        if staff:
            return True, "查询成功", staff
        else:
            return False, "员工不存在", None
