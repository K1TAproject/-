# ui/booking_ui.py
from services.booking_service import BookingService
from services.orders_service import OrdersService

class BookingUI:
    """
    订票界面
    """

    def __init__(self):
        self.booking_service = BookingService()
        self.orders_service=OrdersService()

    def run(self, user_id=None):
        """
        订票界面入口
        :param user_id: 当前用户ID
        """
        while True:
            print("\n=== 订票界面 ===")
            print("1 - 订票")
            print("2 - 改签")
            print("3 - 取消订单")
            print("0 - 返回上级菜单")

            choice = input("请选择操作：")

            if choice == "1":
                self.book_ticket(user_id)
            elif choice == "2":
                self.reschedule_ticket(user_id)
            elif choice == "3":
                self.cancel_ticket(user_id)
            elif choice == "0":
                print("返回上级菜单...")
                break
            else:
                print("输入无效，请重新选择。")


    def book_ticket(self, user_id):
        if not user_id:
            print("请先注册或登录。")
            return

        print("\n=== 订票流程 ===")
        origin = input("请输入出发地：").strip()
        if not origin:
            print("出发地不能为空。")
            return

        destination = input("请输入目的地：").strip()
        if not destination:
            print("目的地不能为空。")
            return

        date_input = input("请输入出发日期（YYYY-MM-DD：").strip()


        # 调用 FlightService 查询排班
        schedules = self.booking_service.flight_service.search_schedules(
            origin=origin,
            destination=destination,
            flight_date=date_input
        )
        schedules = [s for s in schedules if s['remaining_seats'] > 0]

        if not schedules:
            print("未查询到符合条件的可预订航班。")
            return

        print("\n=== 可订航班列表 ===")
        print(f"{'排班ID':<8} {'航班号':<8} {'出发时间':<20} {'到达时间':<20} {'剩余座位':<10}")
        for s in schedules:
            # 将 datetime 类型转换为字符串
            dep_time = s['departure_time'].strftime("%Y-%m-%d %H:%M") if hasattr(s['departure_time'],
                                                                                 'strftime') else str(
                s['departure_time'])
            arr_time = s['arrival_time'].strftime("%Y-%m-%d %H:%M") if hasattr(s['arrival_time'], 'strftime') else str(
                s['arrival_time'])

            print(f"{s['schedule_id']:<8} {s['flight_no']:<8} {dep_time:<20} {arr_time:<20} {s['remaining_seats']:<10}")

        try:
            schedule_id = int(input("请输入要预订的排班ID：").strip())
        except ValueError:
            print("输入不合法。")
            return

        selected_schedule = next((s for s in schedules if s['schedule_id'] == schedule_id), None)
        if not selected_schedule:
            print("选择的排班不存在。")
            return

        # 调用 Service 层订票
        success, message, order_id = self.booking_service.book_ticket(user_id, schedule_id)
        print(message)
        if success:
            print(f"生成订单ID：{order_id}")

    def reschedule_ticket(self, user_id):
        """
        用户改签机票
        流程：
        1. 显示用户可改签订单（状态为'已预定'）
        2. 用户选择要改签的订单
        3. 输入新航班的出发地、目的地、日期
        4. 显示可选的新排班
        5. 用户选择新排班，确认改签
        6. 调用 booking_service 完成改签（复用取消+订票逻辑）
        7. 记录改签日志
        """

        # 1. 显示可改签订单
        all_orders = self.orders_service.search_orders(user_id=user_id)
        orders = [o for o in all_orders if o.get('status') == '已预定']
        if not orders:
            print("暂无可改签订单。")
            return

        print("\n=== 可改签订单列表 ===")
        print(
            f"{'订单ID':<8} {'航班号':<8} {'出发日期':<12} {'出发时间':<10} "
            f"{'到达时间':<10} {'出发地':<6} {'目的地':<6}"
        )
        for o in orders:
            print(
                f"{o['order_id']:<8} "
                f"{o['flight_no']:<8} "
                f"{str(o['flight_date']):<12} "
                f"{str(o['departure_time']):<10} "
                f"{str(o['arrival_time']):<10} "
                f"{o['origin']:<6} "
                f"{o['destination']:<6}"
            )

        # 2. 用户选择要改签的订单
        try:
            order_id = int(input("请输入要改签的订单ID：").strip())
        except ValueError:
            print("输入不合法。")
            return

        order = next((o for o in orders if o['order_id'] == order_id), None)
        if not order:
            print("选择的订单不存在或不可改签。")
            return

        # 3. 输入新航班条件
        origin = input("请输入新航班出发地：").strip()
        destination = input("请输入新航班目的地：").strip()
        flight_date = input("请输入新航班出发日期 (YYYY-MM-DD)：").strip()

        # 4. 查询可选新排班
        schedules = self.booking_service.flight_service.search_schedules(
            origin=origin,
            destination=destination,
            flight_date=flight_date
        )

        # 只显示有剩余座位的排班
        schedules = [s for s in schedules if s['remaining_seats'] > 0]

        if not schedules:
            print("未查询到符合条件的可改签航班。")
            return

        print("\n=== 可改签新排班列表 ===")
        print(
            f"{'排班ID':<8} {'航班号':<8} {'出发时间':<20} "
            f"{'到达时间':<20} {'剩余座位':<10}"
        )
        for s in schedules:
            print(
                f"{s['schedule_id']:<8} "
                f"{s['flight_no']:<8} "
                f"{str(s['departure_time']):<20} "
                f"{str(s['arrival_time']):<20} "
                f"{s['remaining_seats']:<10}"
            )

        # 5. 用户选择新排班
        try:
            new_schedule_id = int(input("请输入要改签的新排班ID：").strip())
        except ValueError:
            print("输入不合法。")
            return

        new_schedule = next((s for s in schedules if s['schedule_id'] == new_schedule_id), None)
        if not new_schedule:
            print("选择的新排班不存在。")
            return

        # 6. 调用 service 完成改签（取消原订单 + 订新票 + 更新排座）
        success,message = self.booking_service.reschedule_ticket(
            order_id=order_id,
            new_schedule_id=new_schedule_id,
            user_id=user_id,
            staff_id=None
        )

        print(message)

    def cancel_ticket(self, user_id):
        """
        用户取消订单
        """
        # 1. 查询用户所有可取消的订单
        all_orders = self.orders_service.search_orders(user_id=user_id)
        orders = [o for o in all_orders if o.get('status') == '已预定']

        if not orders:
            print("您没有可取消的订单。")
            return

        # 2. 显示订单列表
        print("\n=== 可取消订单列表 ===")
        print(
            f"{'订单ID':<8} {'航班号':<8} "
            f"{'出发时间':<20} {'到达时间':<20} {'状态':<10}"
        )
        for o in orders:
            print(
                f"{o['order_id']:<8} "
                f"{o['flight_no']:<8} "
                f"{str(o['departure_time']):<20} "
                f"{str(o['arrival_time']):<20} "
                f"{o['status']:<10}"
            )


        # 3. 用户选择订单ID
        try:
            order_id = int(input("请输入要取消的订单ID：").strip())
        except ValueError:
            print("输入不合法。")
            return

        # 4. 调用 Service 层取消订单
        success, message = self.booking_service.cancel_ticket(order_id)

        # 5. 输出结果
        print(message)

