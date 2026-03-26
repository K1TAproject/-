# staff_ui.py
from services.user_service import UserService
from services.staff_service import StaffService
from services.flight_service import FlightService
from services.booking_service import BookingService

class StaffUI:
    """
    员工界面（命令行占位版）
    登录后根据角色显示不同菜单，后续可调用 Service 层实现具体功能
    """

    def __init__(self):
        self.user_service = UserService()
        self.staff_service = StaffService()
        self.flight_service = FlightService()
        self.booking_service = BookingService()

    def run(self):
        print("\n=== 欢迎进入员工操作界面 ===")
        staff = self.login()
        if not staff:
            print("登录失败，返回主菜单")
            return

        staff_id = staff['staff_id']
        name = staff['name']
        role = staff['role']

        print(f"登录成功，欢迎 {name}，角色：{role}")

        while True:
            print("\n=== 工作人员操作界面 ===")
            if role == "客服":
                print("1 - 查询用户信息")
                print("2 - 代理用户改签")
            elif role == "管理员":
                print("1 - 查询用户信息")
                print("2 - 代理用户改签")
                print("3 - 统计航班数据")
                print("4 - 调整航班信息")
                print("5 - 新增客服或调度员")
            elif role == "调度员":
                print("1 - 调整航班信息")
            print("0 - 返回主菜单")

            choice = input("请选择操作：")
            if choice == "0":
                break
            else:
                self.handle_choice(role, choice, staff_id)

    def handle_choice(self, role, choice, staff_id):
        """仅收集输入并调用 Service 层，UI 不处理业务逻辑"""
        if role in ("客服", "管理员"):
            if choice == "1":
                id_card = input("请输入用户身份证号：").strip()
                success, message, user = self.user_service.search_user(id_card)
                print(message)
                if success and user:
                    # 打印表头
                    print("\n=== 用户信息 ===")
                    print(f"{'用户ID':<8} {'姓名':<12} {'身份证号':<18} {'电话':<12} {'邮箱':<20}")
                    print("-" * 70)
                    # 打印用户信息
                    print(
                        f"{user['user_id']:<8} {user['name']:<12} {user['id_card']:<18} {user.get('phone', ''):<12} {user.get('email', ''):<20}")

            elif choice == "2":
                order_id = int(input("请输入要改签的订单ID：").strip())
                new_schedule_id = int(input("请输入新排班ID：").strip())
                success, message = self.staff_service.reschedule_user_ticket(order_id, new_schedule_id, staff_id)
                print(message)

        if role == "管理员":
            if choice == "3":
                stats = self.flight_service.search_schedules()
                print("\n=== 航班排班统计 ===")
                print(
                    f"{'排班ID':<8} {'航班号':<8} {'出发地':<8} {'目的地':<8} "
                    f"{'出发日期':<12} {'已订座位':<10} {'总座位数':<10} "
                    f"{'剩余座位':<10} {'状态':<6}")
                print("-" * 90)
                for s in stats:
                    print(f"{s['schedule_id']:<8} "
                          f"{s['flight_no']:<8} "
                          f"{s['origin']:<8} "
                          f"{s['destination']:<8} "
                          f"{s['flight_date'].strftime('%Y-%m-%d'):<12} "
                          f"{s['booked_seats']:<10} "
                          f"{s['capacity']:<10} "
                          f"{s['remaining_seats']:<10} "
                          f"{s['status']:<6}")

            elif choice == "4":
                self.handle_adjust_flights()
                print("航班信息已提交修改")

            elif choice == "5":
                name = input("请输入员工姓名：").strip()
                employee_no = input("请输入工号：").strip()
                role_new = input("请输入角色(客服/调度员)：").strip()
                phone = input("请输入电话：").strip()
                email = input("请输入邮箱：").strip()
                success, message, staff_id = self.staff_service.add_staff(name, employee_no, role_new, phone, email)
                if success:
                    print(f"新员工已添加，员工ID: {staff_id}")
                else:
                    print(f"添加员工失败: {message}")

        if role == "调度员":
            if choice == "1":
                self.handle_adjust_flights()
                print("航班信息已提交修改")

    def login(self):
        """
        UI 层员工登录
        仅负责输入/输出，不做业务判断
        """
        for _ in range(3):
            print("\n=== 员工登录 ===")
            employee_no = input("请输入工号：").strip()
            phone_or_email = input("请输入手机号或邮箱：").strip()

            success, msg, staff = self.staff_service.login(employee_no, phone_or_email)
            print(msg)

            if success:
                return staff
            else:
                print("登录失败，请重新尝试。")

        return None

    def handle_adjust_flights(self):
        while True:
            print("\n=== 航班调整操作 ===")
            print("1 - 新增航班")
            print("2 - 修改航班信息")
            print("3 - 删除航班")
            print("4 - 新增排班")
            print("5 - 修改排班状态")
            print("6 - 删除排班")
            print("0 - 返回上级菜单")
            choice = input("请选择操作：")


            if choice == "0":
                break


            elif choice == "1":
                flight_no = input("航班号：")
                origin = input("出发地：")
                destination = input("目的地：")
                plane_model = input("机型：")
                capacity = int(input("座位数："))

                success, message, flight_id = self.flight_service.add_flight(
                    flight_no=flight_no,
                    origin=origin,
                    destination=destination,
                    plane_model=plane_model,
                    capacity=capacity
                )
                if success:
                    print(f"新增航班成功！ID={flight_id}")
                else:
                    print(f"新增航班失败：{message}")


            elif choice == "2":
                flight_id = int(input("请输入要修改的航班ID："))
                flight_no = input("新航班号（留空不改）：") or None
                origin = input("新出发地（留空不改）：") or None
                destination = input("新目的地（留空不改）：") or None
                plane_model = input("新机型（留空不改）：") or None
                capacity_input = input("新座位数（留空不改）：")
                capacity = int(capacity_input) if capacity_input else None

                success, message = self.flight_service.update_flight(
                    flight_id=flight_id,
                    flight_no=flight_no,
                    origin=origin,
                    destination=destination,
                    plane_model=plane_model,
                    capacity=capacity
                )

                if success:
                    print("航班信息修改完成")
                else:
                    print(f"航班信息修改失败: {message}")


            elif choice == "3":
                flight_id = int(input("请输入要删除的航班ID："))
                success, message = self.flight_service.delete_flight(flight_id=flight_id)
                if success:
                    print(f"航班 {flight_id} 删除成功")
                else:
                    print(f"航班 {flight_id} 删除失败: {message}")


            elif choice == "4":
                flight_id = int(input("请输入航班ID："))
                flight_date = input("排班日期(YYYY-MM-DD)：")
                departure_time = input("出发时间(YYYY-MM-DD HH:MM:SS)：")
                arrival_time = input("到达时间(YYYY-MM-DD HH:MM:SS)：")
                status = input("状态（正常/取消/延误，默认正常）：") or "正常"
                booked_seats_input = input("已订座位（默认0）：")
                booked_seats = int(booked_seats_input) if booked_seats_input else 0

                success,message,schedule_id= self.flight_service.add_schedule(
                    flight_id=flight_id,
                    flight_date=flight_date,
                    departure_time=departure_time,
                    arrival_time=arrival_time,
                    status=status,
                    booked_seats=booked_seats
                )

                if success:
                    print(f"新增排班成功！ID={schedule_id}")
                else:
                    print(f"新增排班失败：{message}")


            elif choice == "5":
                schedule_id = int(input("请输入要修改状态的排班ID："))
                status = input("新状态（正常/取消/延误）：")
                success,message=self.flight_service.update_schedule(
                    schedule_id=schedule_id,
                    status=status
                )
                print(message)

            elif choice == "6":
                schedule_id = int(input("请输入要删除的排班ID："))
                self.flight_service.delete_schedule(schedule_id=schedule_id)
                print("排班删除完成")

            else:
                print("输入不合法，请重新选择")

# 模块自测
if __name__ == "__main__":
    ui = StaffUI()
    ui.run()
