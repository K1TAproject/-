from ui.user_ui import UserUI
from ui.staff_ui import StaffUI


def main():
    while True:
        print("\n=== 机票预订系统 ===")
        print("1 - 用户入口")
        print("2 - 工作人员入口")
        print("0 - 退出系统")

        choice = input("请选择操作：")
        if choice == "1":
            user_ui = UserUI()
            user_ui.run()
        elif choice == "2":
            staff_ui = StaffUI()
            staff_ui.run()
        elif choice == "0":
            print("退出系统")
            break
        else:
            print("输入无效，请重新选择。")

if __name__ == "__main__":
    main()
