from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QInputDialog, QMessageBox, QComboBox, QTableWidget, QTableWidgetItem
)
from services.user_service import UserService
from services.staff_service import StaffService
from services.flight_service import FlightService
from services.booking_service import BookingService

class StaffGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("工作人员界面")
        self.user_service = UserService()
        self.staff_service = StaffService()
        self.flight_service = FlightService()
        self.booking_service = BookingService()

        self.current_staff = None
        self.role = None

        # 主布局
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel("请先登录")
        self.layout.addWidget(self.label)

        self.login_btn = QPushButton("登录")
        self.layout.addWidget(self.login_btn)
        self.login_btn.clicked.connect(self.login)

        # 功能按钮（登录后显示）
        self.buttons = {}
        self.add_button("查询用户信息", self.search_user)
        self.add_button("代理用户改签", self.reschedule_ticket)
        self.add_button("统计航班数据", self.show_flight_stats)
        self.add_button("调整航班信息", self.adjust_flights)
        self.add_button("新增客服或调度员", self.add_staff)
        self.logout_btn = QPushButton("注销")
        self.logout_btn.clicked.connect(self.logout)
        self.layout.addWidget(self.logout_btn)
        self.logout_btn.hide()

    def add_button(self, name, func):
        btn = QPushButton(name)
        btn.clicked.connect(func)
        self.layout.addWidget(btn)
        btn.hide()
        self.buttons[name] = btn

    def login(self):
        for _ in range(3):
            employee_no, ok1 = QInputDialog.getText(self, "员工登录", "请输入工号：")
            if not ok1: return
            phone_or_email, ok2 = QInputDialog.getText(self, "员工登录", "请输入手机号或邮箱：")
            if not ok2: return

            success, msg, staff = self.staff_service.login(employee_no, phone_or_email)
            QMessageBox.information(self, "登录信息", msg)
            if success:
                self.current_staff = staff
                self.role = staff["role"]
                self.label.setText(f"欢迎 {staff['name']}，角色：{self.role}")
                self.show_role_buttons()
                return
        QMessageBox.warning(self, "登录失败", "登录失败，请稍后再试")

    def show_role_buttons(self):
        # 隐藏登录按钮
        self.login_btn.hide()
        self.logout_btn.show()
        # 根据角色显示按钮
        if self.role in ("客服", "管理员"):
            self.buttons["查询用户信息"].show()
            self.buttons["代理用户改签"].show()
        if self.role == "管理员":
            self.buttons["统计航班数据"].show()
            self.buttons["调整航班信息"].show()
            self.buttons["新增客服或调度员"].show()
        if self.role == "调度员":
            self.buttons["调整航班信息"].show()

    def logout(self):
        self.current_staff = None
        self.role = None
        self.label.setText("请先登录")
        self.login_btn.show()
        self.logout_btn.hide()
        for btn in self.buttons.values():
            btn.hide()

    # ================= 功能实现 =================

    def search_user(self):
        id_card, ok = QInputDialog.getText(self, "查询用户", "请输入用户身份证号：")
        if not ok: return
        success, message, user = self.user_service.search_user(id_card)
        QMessageBox.information(self, "查询结果", message)
        if success and user:
            msg = (
                f"用户ID: {user['user_id']}\n"
                f"姓名: {user['name']}\n"
                f"身份证号: {user['id_card']}\n"
                f"电话: {user.get('phone','')}\n"
                f"邮箱: {user.get('email','')}"
            )
            QMessageBox.information(self, "用户信息", msg)

    def reschedule_ticket(self):
        order_id, ok1 = QInputDialog.getInt(self, "改签", "请输入订单ID：")
        if not ok1: return
        new_schedule_id, ok2 = QInputDialog.getInt(self, "改签", "请输入新排班ID：")
        if not ok2: return
        success, message = self.staff_service.reschedule_user_ticket(order_id, new_schedule_id, self.current_staff["staff_id"])
        QMessageBox.information(self, "改签结果", message)

    def show_flight_stats(self):
        stats = self.flight_service.search_schedules()
        if not stats:
            QMessageBox.information(self, "航班统计", "暂无航班数据")
            return
        # 用 QTableWidget 显示
        table = QTableWidget()
        table.setWindowTitle("航班排班统计")
        table.setRowCount(len(stats))
        table.setColumnCount(9)
        headers = ["排班ID","航班号","出发地","目的地","出发日期","已订座位","总座位数","剩余座位","状态"]
        table.setHorizontalHeaderLabels(headers)
        for i, s in enumerate(stats):
            table.setItem(i, 0, QTableWidgetItem(str(s["schedule_id"])))
            table.setItem(i, 1, QTableWidgetItem(str(s["flight_no"])))
            table.setItem(i, 2, QTableWidgetItem(str(s["origin"])))
            table.setItem(i, 3, QTableWidgetItem(str(s["destination"])))
            table.setItem(i, 4, QTableWidgetItem(s["flight_date"].strftime("%Y-%m-%d")))
            table.setItem(i, 5, QTableWidgetItem(str(s["booked_seats"])))
            table.setItem(i, 6, QTableWidgetItem(str(s["capacity"])))
            table.setItem(i, 7, QTableWidgetItem(str(s["remaining_seats"])))
            table.setItem(i, 8, QTableWidgetItem(s["status"]))
        table.resizeColumnsToContents()
        table.resize(900, 400)
        table.show()
        self.table_window = table  # 防止被垃圾回收

    def adjust_flights(self):
        while True:
            options = [
                "新增航班",
                "修改航班信息",
                "删除航班",
                "新增排班",
                "修改排班状态",
                "删除排班",
                "返回上级菜单"
            ]
            choice, ok = QInputDialog.getItem(self, "航班调整操作", "请选择操作：", options, 0, False)
            if not ok or choice == "返回上级菜单":
                break

            # ------------------ 新增航班 ------------------
            if choice == "新增航班":
                flight_no, ok1 = QInputDialog.getText(self, "新增航班", "航班号：")
                if not ok1: continue
                origin, ok2 = QInputDialog.getText(self, "新增航班", "出发地：")
                if not ok2: continue
                destination, ok3 = QInputDialog.getText(self, "新增航班", "目的地：")
                if not ok3: continue
                plane_model, ok4 = QInputDialog.getText(self, "新增航班", "机型：")
                if not ok4: continue
                capacity, ok5 = QInputDialog.getInt(self, "新增航班", "座位数：")
                if not ok5: continue

                success, message, flight_id = self.flight_service.add_flight(
                    flight_no=flight_no,
                    origin=origin,
                    destination=destination,
                    plane_model=plane_model,
                    capacity=capacity
                )
                QMessageBox.information(self, "新增航班", message)

            # ------------------ 修改航班信息 ------------------
            elif choice == "修改航班信息":
                flight_id, ok1 = QInputDialog.getInt(self, "修改航班", "请输入要修改的航班ID：")
                if not ok1: continue
                flight_no, _ = QInputDialog.getText(self, "修改航班", "新航班号（留空不改）：")
                flight_no = flight_no or None
                origin, _ = QInputDialog.getText(self, "修改航班", "新出发地（留空不改）：")
                origin = origin or None
                destination, _ = QInputDialog.getText(self, "修改航班", "新目的地（留空不改）：")
                destination = destination or None
                plane_model, _ = QInputDialog.getText(self, "修改航班", "新机型（留空不改）：")
                plane_model = plane_model or None
                capacity_input, ok2 = QInputDialog.getText(self, "修改航班", "新座位数（留空不改）：")
                capacity = int(capacity_input) if capacity_input else None

                success, message = self.flight_service.update_flight(
                    flight_id=flight_id,
                    flight_no=flight_no,
                    origin=origin,
                    destination=destination,
                    plane_model=plane_model,
                    capacity=capacity
                )
                QMessageBox.information(self, "修改航班", message)

            # ------------------ 删除航班 ------------------
            elif choice == "删除航班":
                flight_id, ok1 = QInputDialog.getInt(self, "删除航班", "请输入要删除的航班ID：")
                if not ok1: continue
                success, message = self.flight_service.delete_flight(flight_id=flight_id)
                QMessageBox.information(self, "删除航班", message)

            # ------------------ 新增排班 ------------------
            elif choice == "新增排班":
                flight_id, ok1 = QInputDialog.getInt(self, "新增排班", "请输入航班ID：")
                if not ok1: continue
                flight_date, ok2 = QInputDialog.getText(self, "新增排班", "排班日期(YYYY-MM-DD)：")
                if not ok2: continue
                departure_time, ok3 = QInputDialog.getText(self, "新增排班", "出发时间(YYYY-MM-DD HH:MM:SS)：")
                if not ok3: continue
                arrival_time, ok4 = QInputDialog.getText(self, "新增排班", "到达时间(YYYY-MM-DD HH:MM:SS)：")
                if not ok4: continue
                status, ok5 = QInputDialog.getText(self, "新增排班", "状态（正常/取消/延误，默认正常）：")
                if not ok5 or not status: status = "正常"
                booked_seats, ok6 = QInputDialog.getInt(self, "新增排班", "已订座位（默认0）：", value=0)
                if not ok6: booked_seats = 0

                success, message, schedule_id = self.flight_service.add_schedule(
                    flight_id=flight_id,
                    flight_date=flight_date,
                    departure_time=departure_time,
                    arrival_time=arrival_time,
                    status=status,
                    booked_seats=booked_seats
                )
                QMessageBox.information(self, "新增排班", message)

            # ------------------ 修改排班状态 ------------------
            elif choice == "修改排班状态":
                schedule_id, ok1 = QInputDialog.getInt(self, "修改排班状态", "请输入排班ID：")
                if not ok1: continue
                status, ok2 = QInputDialog.getText(self, "修改排班状态", "新状态（正常/取消/延误）：")
                if not ok2: continue
                success, message = self.flight_service.update_schedule(schedule_id=schedule_id, status=status)
                QMessageBox.information(self, "修改排班状态", message)

            # ------------------ 删除排班 ------------------
            elif choice == "删除排班":
                schedule_id, ok1 = QInputDialog.getInt(self, "删除排班", "请输入排班ID：")
                if not ok1: continue
                success, message = self.flight_service.delete_schedule(schedule_id=schedule_id), "排班删除完成"
                QMessageBox.information(self, "删除排班", message)

    def add_staff(self):
        name, ok1 = QInputDialog.getText(self, "新增员工", "请输入员工姓名：")
        if not ok1: return
        employee_no, ok2 = QInputDialog.getText(self, "新增员工", "请输入工号：")
        if not ok2: return
        role_new, ok3 = QInputDialog.getText(self, "新增员工", "请输入角色(客服/调度员)：")
        if not ok3: return
        phone, ok4 = QInputDialog.getText(self, "新增员工", "请输入电话：")
        if not ok4: return
        email, ok5 = QInputDialog.getText(self, "新增员工", "请输入邮箱：")
        if not ok5: return

        success, message, staff_id = self.staff_service.add_staff(name, employee_no, role_new, phone, email)
        if success:
            QMessageBox.information(self, "新增员工", f"新员工已添加，员工ID: {staff_id}")
        else:
            QMessageBox.warning(self, "新增员工", f"添加员工失败: {message}")
