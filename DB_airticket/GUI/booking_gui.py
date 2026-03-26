# GUI/booking_gui.py
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel, QInputDialog, QMessageBox, QTableWidget, QTableWidgetItem
)
from services.booking_service import BookingService
from services.orders_service import OrdersService
from datetime import datetime

class BookingGUI(QWidget):
    """
    订票界面 GUI 版
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("订票界面")
        self.booking_service = BookingService()
        self.orders_service = OrdersService()

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel("=== 订票界面 ===")
        self.layout.addWidget(self.label)

        # 按钮
        self.btn_book = QPushButton("订票")
        self.btn_reschedule = QPushButton("改签")
        self.btn_cancel = QPushButton("取消订单")
        self.btn_close = QPushButton("关闭窗口")

        self.layout.addWidget(self.btn_book)
        self.layout.addWidget(self.btn_reschedule)
        self.layout.addWidget(self.btn_cancel)
        self.layout.addWidget(self.btn_close)

        # 信号绑定
        self.btn_book.clicked.connect(self.book_ticket)
        self.btn_reschedule.clicked.connect(self.reschedule_ticket)
        self.btn_cancel.clicked.connect(self.cancel_ticket)
        self.btn_close.clicked.connect(self.close)

        self.user_id = None

    def run(self, user_id):
        self.user_id = user_id
        self.show()

    # ---------------- 订票 ----------------
    def book_ticket(self):
        if not self.user_id:
            QMessageBox.warning(self, "提示", "请先登录")
            return

        origin, ok1 = QInputDialog.getText(self, "订票", "请输入出发地：")
        if not ok1 or not origin.strip():
            QMessageBox.warning(self, "提示", "出发地不能为空")
            return
        destination, ok2 = QInputDialog.getText(self, "订票", "请输入目的地：")
        if not ok2 or not destination.strip():
            QMessageBox.warning(self, "提示", "目的地不能为空")
            return
        date_input, ok3 = QInputDialog.getText(self, "订票", "请输入出发日期 (YYYY-MM-DD)：")
        if not ok3 or not date_input.strip():
            QMessageBox.warning(self, "提示", "日期不能为空")
            return

        schedules = self.booking_service.flight_service.search_schedules(
            origin=origin.strip(),
            destination=destination.strip(),
            flight_date=date_input.strip()
        )
        schedules = [s for s in schedules if s.get('remaining_seats',0) > 0]

        if not schedules:
            QMessageBox.information(self, "提示", "未查询到符合条件的可预订航班")
            return

        # 显示可订航班表格
        table = QTableWidget()
        table.setWindowTitle("可订航班列表")
        table.setColumnCount(5)
        headers = ["排班ID", "航班号", "出发时间", "到达时间", "剩余座位"]
        table.setHorizontalHeaderLabels(headers)
        table.setRowCount(len(schedules))

        for i, s in enumerate(schedules):
            dep_time = s['departure_time'].strftime("%Y-%m-%d %H:%M") if hasattr(s['departure_time'], 'strftime') else str(s['departure_time'])
            arr_time = s['arrival_time'].strftime("%Y-%m-%d %H:%M") if hasattr(s['arrival_time'], 'strftime') else str(s['arrival_time'])
            table.setItem(i, 0, QTableWidgetItem(str(s['schedule_id'])))
            table.setItem(i, 1, QTableWidgetItem(s['flight_no']))
            table.setItem(i, 2, QTableWidgetItem(dep_time))
            table.setItem(i, 3, QTableWidgetItem(arr_time))
            table.setItem(i, 4, QTableWidgetItem(str(s['remaining_seats'])))

        table.resizeColumnsToContents()
        table.resize(700, 300)
        table.show()
        self.result_table = table  # 防止被垃圾回收

        schedule_id_str, ok4 = QInputDialog.getText(self, "订票", "请输入要预订的排班ID：")
        if not ok4:
            return
        try:
            schedule_id = int(schedule_id_str)
        except ValueError:
            QMessageBox.warning(self, "错误", "输入不合法")
            return

        selected_schedule = next((s for s in schedules if s['schedule_id'] == schedule_id), None)
        if not selected_schedule:
            QMessageBox.warning(self, "错误", "选择的排班不存在")
            return

        success, message, order_id = self.booking_service.book_ticket(self.user_id, schedule_id)
        QMessageBox.information(self, "订票结果", message)
        if success:
            QMessageBox.information(self, "订票成功", f"生成订单ID：{order_id}")

    # ---------------- 改签 ----------------
    def reschedule_ticket(self):
        if not self.user_id:
            QMessageBox.warning(self, "提示", "请先登录")
            return

        all_orders = self.orders_service.search_orders(user_id=self.user_id)
        orders = [o for o in all_orders if o.get('status') == '已预定']
        if not orders:
            QMessageBox.information(self, "提示", "暂无可改签订单")
            return

        table = QTableWidget()
        table.setWindowTitle("可改签订单列表")
        table.setColumnCount(7)
        headers = ["订单ID","航班号","出发日期","出发时间","到达时间","出发地","目的地"]
        table.setHorizontalHeaderLabels(headers)
        table.setRowCount(len(orders))
        for i, o in enumerate(orders):
            table.setItem(i, 0, QTableWidgetItem(str(o['order_id'])))
            table.setItem(i, 1, QTableWidgetItem(o['flight_no']))
            table.setItem(i, 2, QTableWidgetItem(str(o['flight_date'])))
            table.setItem(i, 3, QTableWidgetItem(str(o['departure_time'])))
            table.setItem(i, 4, QTableWidgetItem(str(o['arrival_time'])))
            table.setItem(i, 5, QTableWidgetItem(o['origin']))
            table.setItem(i, 6, QTableWidgetItem(o['destination']))
        table.resizeColumnsToContents()
        table.resize(800, 300)
        table.show()
        self.orders_table = table

        order_id_str, ok1 = QInputDialog.getText(self, "改签", "请输入要改签的订单ID：")
        if not ok1: return
        try:
            order_id = int(order_id_str)
        except ValueError:
            QMessageBox.warning(self, "错误", "输入不合法")
            return

        order = next((o for o in orders if o['order_id']==order_id), None)
        if not order:
            QMessageBox.warning(self, "错误", "选择的订单不存在或不可改签")
            return

        origin, ok2 = QInputDialog.getText(self, "改签", "请输入新航班出发地：")
        if not ok2: return
        destination, ok3 = QInputDialog.getText(self, "改签", "请输入新航班目的地：")
        if not ok3: return
        flight_date, ok4 = QInputDialog.getText(self, "改签", "请输入新航班出发日期 (YYYY-MM-DD)：")
        if not ok4: return

        schedules = self.booking_service.flight_service.search_schedules(
            origin=origin.strip(),
            destination=destination.strip(),
            flight_date=flight_date.strip()
        )
        schedules = [s for s in schedules if s.get('remaining_seats',0) > 0]

        if not schedules:
            QMessageBox.information(self, "提示", "未查询到符合条件的可改签航班")
            return

        table2 = QTableWidget()
        table2.setWindowTitle("可改签新排班列表")
        table2.setColumnCount(5)
        headers2 = ["排班ID","航班号","出发时间","到达时间","剩余座位"]
        table2.setHorizontalHeaderLabels(headers2)
        table2.setRowCount(len(schedules))
        for i, s in enumerate(schedules):
            dep_time = s['departure_time'].strftime("%Y-%m-%d %H:%M") if hasattr(s['departure_time'],'strftime') else str(s['departure_time'])
            arr_time = s['arrival_time'].strftime("%Y-%m-%d %H:%M") if hasattr(s['arrival_time'],'strftime') else str(s['arrival_time'])
            table2.setItem(i,0,QTableWidgetItem(str(s['schedule_id'])))
            table2.setItem(i,1,QTableWidgetItem(s['flight_no']))
            table2.setItem(i,2,QTableWidgetItem(dep_time))
            table2.setItem(i,3,QTableWidgetItem(arr_time))
            table2.setItem(i,4,QTableWidgetItem(str(s['remaining_seats'])))
        table2.resizeColumnsToContents()
        table2.resize(700, 300)
        table2.show()
        self.new_schedules_table = table2

        new_schedule_id_str, ok5 = QInputDialog.getText(self, "改签", "请输入要改签的新排班ID：")
        if not ok5: return
        try:
            new_schedule_id = int(new_schedule_id_str)
        except ValueError:
            QMessageBox.warning(self, "错误", "输入不合法")
            return

        new_schedule = next((s for s in schedules if s['schedule_id']==new_schedule_id), None)
        if not new_schedule:
            QMessageBox.warning(self, "错误", "选择的新排班不存在")
            return

        success,message = self.booking_service.reschedule_ticket(
            order_id=order_id,
            new_schedule_id=new_schedule_id,
            user_id=self.user_id,
            staff_id=None
        )
        QMessageBox.information(self, "改签结果", message)

    # ---------------- 取消订单 ----------------
    def cancel_ticket(self):
        if not self.user_id:
            QMessageBox.warning(self, "提示", "请先登录")
            return

        all_orders = self.orders_service.search_orders(user_id=self.user_id)
        orders = [o for o in all_orders if o.get('status')=='已预定']
        if not orders:
            QMessageBox.information(self, "提示", "暂无可取消订单")
            return

        table = QTableWidget()
        table.setWindowTitle("可取消订单列表")
        table.setColumnCount(5)
        headers = ["订单ID","航班号","出发时间","到达时间","状态"]
        table.setHorizontalHeaderLabels(headers)
        table.setRowCount(len(orders))
        for i, o in enumerate(orders):
            table.setItem(i,0,QTableWidgetItem(str(o['order_id'])))
            table.setItem(i,1,QTableWidgetItem(o['flight_no']))
            table.setItem(i,2,QTableWidgetItem(str(o['departure_time'])))
            table.setItem(i,3,QTableWidgetItem(str(o['arrival_time'])))
            table.setItem(i,4,QTableWidgetItem(o['status']))
        table.resizeColumnsToContents()
        table.resize(700,300)
        table.show()
        self.cancel_table = table

        order_id_str, ok = QInputDialog.getText(self, "取消订单", "请输入要取消的订单ID：")
        if not ok: return
        try:
            order_id = int(order_id_str)
        except ValueError:
            QMessageBox.warning(self, "错误", "输入不合法")
            return

        success,message = self.booking_service.cancel_ticket(order_id)
        QMessageBox.information(self, "取消结果", message)
