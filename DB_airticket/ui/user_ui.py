# ui/user_ui.py
from ui.booking_ui import BookingUI
from ui.flight_ui import FlightUI
from services.user_service import UserService
from services.orders_service import OrdersService


class UserUI:
    """
    用户界面（整合 booking_ui 和 flight_ui）
    """

    def __init__(self):
        self.orders_service=OrdersService()
        self.user_service = UserService()
        self.booking_ui = BookingUI()
        self.flight_ui = FlightUI()
        self.current_user_id = None  # 当前登录用户ID


    # ============================
    # 主入口
    # ============================
    def run(self):
        """
        用户界面入口（始终从未登录界面进入）
        """
        exit_flag = False
        while not exit_flag:
            result = self.run_guest()  # 未登录界面
            if result == "exit":  # 用户选择返回主菜单
                exit_flag = True
                break
            elif self.current_user_id:  # 登录成功
                self.run_user()  # 登录后的票务系统

    # ============================
    # 未登录界面
    # ============================
    def run_guest(self):
        """
        未登录用户界面：登录 / 注册 / 查询航班
        """
        self.current_user_id = None  # 保证干净状态

        while self.current_user_id is None:
            print("\n=== 用户操作界面（未登录） ===")
            print("1 - 登录")
            print("2 - 注册新用户")
            print("3 - 查询航班")
            print("0 - 返回主菜单")

            choice = input("请选择操作：").strip()

            if choice == "1":
                if self.login():
                    self.run_user()

            elif choice == "2":
                self.register()
                # 注册后直接返回到未登录界面继续登录

            elif choice == "3":
                self.flight_ui.run()

            elif choice == "0":
                print("返回主菜单...")
                return "exit"

            else:
                print("输入无效，请重新选择。")


    # ============================
    # 登录后的票务系统
    # ============================
    def run_user(self):
        """
        登录完成后进入的票务系统界面
        """
        while self.current_user_id is not None:
            print("\n=== 票务系统（已登录） ===")
            print("1 - 订票 / 改签 / 取消")
            print("2 - 查询个人订单")
            print("0 - 注销并返回登录界面")

            choice = input("请选择操作：").strip()

            if choice == "1":
                self.booking_ui.run(user_id=self.current_user_id)

            elif choice == "2":
                self.query_orders()

            elif choice == "0":
                print("您已注销。")
                self.current_user_id = None
                return  # 返回未登录界面

            else:
                print("输入无效，请重新选择。")


    # ============================
    # 登录逻辑
    # ============================
    def login(self):
        print("\n=== 用户登录 ===")
        name = input("请输入姓名：")
        id_card = input("请输入身份证号：")

        success, message, user = self.user_service.login(name, id_card)
        print(message)

        if success:
            self.current_user_id = user["user_id"]
            print(f"欢迎您，{user['name']}！（用户ID：{self.current_user_id}）")
            return True
        else:
            return False


    # ============================
    # 注册逻辑
    # ============================
    def register(self):
        print("\n=== 注册新用户 ===")
        name = input("请输入姓名：")
        id_card = input("请输入身份证号：")
        phone = input("请输入手机号：")
        email = input("请输入邮箱：")

        success, message, user_id = self.user_service.register_user(
            name=name,
            id_card=id_card,
            phone=phone,
            email=email
        )

        print(message)

        if success:
            print("注册成功！请返回登录界面进行登录。")
        else:
            print("注册失败，请返回后重新尝试。")


    # ============================
    # 查询用户订单
    # ============================
    def query_orders(self):
        orders = self.orders_service.search_orders(user_id=self.current_user_id)
        if not orders:
            print("暂无订单")
            return

        print("\n=== 我的订单列表 ===")
        print(f"{'订单ID':<8} {'航班ID':<8} {'状态':<10} {'预订时间':<20}")
        for o in orders:
            booking_time_str = o['booking_time'].strftime("%Y-%m-%d %H:%M:%S")  # 转成字符串
            print(f"{o['order_id']:<8} {o['schedule_id']:<8} {o['status']:<10} {booking_time_str:<20}")


