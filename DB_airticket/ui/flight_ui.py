# ui/flight_ui.py
from services.flight_service import FlightService
from datetime import datetime

class FlightUI:
    """
    航班查询界面（按需：1.按出发地 2.按目的地 3.按出发地+目的地 4.按出发地+目的地+日期）
    """

    def __init__(self):
        self.flight_service = FlightService()

    def run(self):
        """
        航班查询界面入口
        """
        while True:
            print("\n=== 航班查询界面 ===")
            print("1 - 按出发地查询")
            print("2 - 按目的地查询")
            print("3 - 按出发地 + 目的地 查询")
            print("4 - 按出发地 + 目的地 + 日期 查询")
            print("0 - 返回上级菜单")

            choice = input("请选择操作：").strip()

            if choice == "1":
                self.query_by_origin()
            elif choice == "2":
                self.query_by_destination()
            elif choice == "3":
                self.query_by_route()
            elif choice == "4":
                self.query_by_route_and_date()
            elif choice == "0":
                print("返回上级菜单...")
                break
            else:
                print("输入无效，请重新选择。")

    # ---------------- 查询方法 ----------------

    def query_by_origin(self):
        origin = input("请输入出发地：").strip()
        if not origin:
            print("出发地不能为空。")
            return
        results = self.flight_service.search_schedules(origin=origin)
        self.print_results(results)

    def query_by_destination(self):
        destination = input("请输入目的地：").strip()
        if not destination:
            print("目的地不能为空。")
            return
        results = self.flight_service.search_schedules(destination=destination)
        self.print_results(results)

    def query_by_route(self):
        origin = input("请输入出发地：").strip()
        if not origin:
            print("出发地不能为空。")
            return
        destination = input("请输入目的地：").strip()
        if not destination:
            print("目的地不能为空。")
            return
        results = self.flight_service.search_schedules(origin=origin, destination=destination)
        self.print_results(results)

    def query_by_route_and_date(self):
        origin = input("请输入出发地：").strip()
        if not origin:
            print("出发地不能为空。")
            return
        destination = input("请输入目的地：").strip()
        if not destination:
            print("目的地不能为空。")
            return
        flight_date = input("请输入日期 (YYYY-MM-DD)：").strip()
        if not flight_date:
            print("日期不能为空。")
            return
        results = self.flight_service.search_schedules(origin=origin, destination=destination, flight_date=flight_date)
        self.print_results(results)

    # ---------------- 输出格式化 ----------------

    def print_results(self, results):
        if not results:
            print("未查询到相关航班。")
            return

        print("\n=== 查询结果 ===")
        for r in results:
            print(f"排班ID：{r['schedule_id']}")
            print(f"航班号：{r['flight_no']}")
            print(f"出发时间：{r['departure_time']}")
            print(f"到达时间：{r['arrival_time']}")
            print(f"状态：{r.get('status', '未知')}")
            print(f"剩余座位：{r.get('remaining_seats', '未知')}")
            print("-" * 30)

