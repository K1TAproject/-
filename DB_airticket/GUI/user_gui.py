from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel, QInputDialog, QMessageBox, QTableWidget, QTableWidgetItem
)
from GUI.booking_gui import BookingGUI
from GUI.flight_gui import FlightGUI
from services.user_service import UserService
from services.orders_service import OrdersService

class UserGUI(QWidget):
    """
    用户界面 GUI 版（整合 booking_gui 和 flight_gui）
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("用户界面")
        self.user_service = UserService()
        self.orders_service = OrdersService()
        self.booking_gui = BookingGUI()
        self.flight_gui = None  # 延迟创建 FlightGUI
        self.current_user_id = None  # 当前登录用户ID

        # 主布局
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel("=== 用户操作界面 ===")
        self.layout.addWidget(self.label)

        # 按钮
        self.login_btn = QPushButton("登录")
        self.register_btn = QPushButton("注册新用户")
        self.query_flights_btn = QPushButton("查询航班")
        self.user_functions_label = QLabel("=== 登录后功能 ===")
        self.book_btn = QPushButton("订票 / 改签 / 取消")
        self.query_orders_btn = QPushButton("查询个人订单")
        self.logout_btn = QPushButton("注销")

        # 未登录按钮
        self.layout.addWidget(self.login_btn)
        self.layout.addWidget(self.register_btn)
        self.layout.addWidget(self.query_flights_btn)

        # 登录后功能按钮（先隐藏）
        self.layout.addWidget(self.user_functions_label)
        self.user_functions_label.hide()
        self.layout.addWidget(self.book_btn)
        self.book_btn.hide()
        self.layout.addWidget(self.query_orders_btn)
        self.query_orders_btn.hide()
        self.layout.addWidget(self.logout_btn)
        self.logout_btn.hide()

        # 信号绑定
        self.login_btn.clicked.connect(self.login)
        self.register_btn.clicked.connect(self.register)
        self.query_flights_btn.clicked.connect(self.query_flights)
        self.book_btn.clicked.connect(self.book_ticket)
        self.query_orders_btn.clicked.connect(self.query_orders)
        self.logout_btn.clicked.connect(self.logout)

    # ================== 功能实现 ==================

    def login(self):
        name, ok1 = QInputDialog.getText(self, "用户登录", "请输入姓名：")
        if not ok1: return
        id_card, ok2 = QInputDialog.getText(self, "用户登录", "请输入身份证号：")
        if not ok2: return

        success, message, user = self.user_service.login(name, id_card)
        QMessageBox.information(self, "登录结果", message)
        if success:
            self.current_user_id = user["user_id"]
            self.label.setText(f"欢迎您，{user['name']}！（用户ID：{self.current_user_id}）")
            self.show_user_functions()

    def register(self):
        name, ok1 = QInputDialog.getText(self, "注册新用户", "请输入姓名：")
        if not ok1: return
        id_card, ok2 = QInputDialog.getText(self, "注册新用户", "请输入身份证号：")
        if not ok2: return
        phone, ok3 = QInputDialog.getText(self, "注册新用户", "请输入手机号：")
        if not ok3: return
        email, ok4 = QInputDialog.getText(self, "注册新用户", "请输入邮箱：")
        if not ok4: return

        success, message, user_id = self.user_service.register_user(
            name=name,
            id_card=id_card,
            phone=phone,
            email=email
        )
        QMessageBox.information(self, "注册结果", message)

    def query_flights(self):
        # 延迟创建 FlightGUI，点击按钮才显示
        if self.flight_gui is None:
            self.flight_gui = FlightGUI()
        self.flight_gui.show()
        self.flight_gui.raise_()  # 保证窗口在最前面

    def show_user_functions(self):
        # 隐藏未登录按钮
        self.login_btn.hide()
        self.register_btn.hide()
        self.query_flights_btn.hide()

        # 显示登录后按钮
        self.user_functions_label.show()
        self.book_btn.show()
        self.query_orders_btn.show()
        self.logout_btn.show()

    def logout(self):
        self.current_user_id = None
        self.label.setText("=== 用户操作界面 ===")
        # 隐藏登录后按钮
        self.user_functions_label.hide()
        self.book_btn.hide()
        self.query_orders_btn.hide()
        self.logout_btn.hide()
        # 显示未登录按钮
        self.login_btn.show()
        self.register_btn.show()
        self.query_flights_btn.show()

    def book_ticket(self):
        if self.current_user_id is not None:
            self.booking_gui.run(user_id=self.current_user_id)

    def query_orders(self):
        if self.current_user_id is None:
            QMessageBox.warning(self, "提示", "请先登录")
            return

        orders = self.orders_service.search_orders(user_id=self.current_user_id)
        if not orders:
            QMessageBox.information(self, "我的订单", "暂无订单")
            return

        # 用 QTableWidget 展示订单
        table = QTableWidget()
        table.setWindowTitle("我的订单列表")
        table.setRowCount(len(orders))
        table.setColumnCount(4)
        headers = ["订单ID", "航班ID", "状态", "预订时间"]
        table.setHorizontalHeaderLabels(headers)

        for i, o in enumerate(orders):
            table.setItem(i, 0, QTableWidgetItem(str(o['order_id'])))
            table.setItem(i, 1, QTableWidgetItem(str(o['schedule_id'])))
            table.setItem(i, 2, QTableWidgetItem(str(o['status'])))
            table.setItem(i, 3, QTableWidgetItem(o['booking_time'].strftime("%Y-%m-%d %H:%M:%S")))

        table.resizeColumnsToContents()
        table.resize(600, 300)
        table.show()
        self.orders_table = table  # 防止被垃圾回收
