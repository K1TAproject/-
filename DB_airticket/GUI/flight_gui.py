from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QPushButton, QLabel, QInputDialog, QMessageBox, QTableWidget, QTableWidgetItem
)
from services.flight_service import FlightService

class FlightGUI(QWidget):
    """
    航班查询界面 GUI 版
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("航班查询")
        self.flight_service = FlightService()
        self.result_tables = []  # 存储 QTableWidget 防止被垃圾回收

        # 布局
        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.label = QLabel("=== 航班查询界面 ===")
        self.layout.addWidget(self.label)

        # 按钮
        self.btn_origin = QPushButton("按出发地查询")
        self.btn_destination = QPushButton("按目的地查询")
        self.btn_route = QPushButton("按出发地+目的地查询")
        self.btn_route_date = QPushButton("按出发地+目的地+日期查询")
        self.btn_close = QPushButton("关闭查询窗口")

        self.layout.addWidget(self.btn_origin)
        self.layout.addWidget(self.btn_destination)
        self.layout.addWidget(self.btn_route)
        self.layout.addWidget(self.btn_route_date)
        self.layout.addWidget(self.btn_close)

        # 信号绑定
        self.btn_origin.clicked.connect(self.query_by_origin)
        self.btn_destination.clicked.connect(self.query_by_destination)
        self.btn_route.clicked.connect(self.query_by_route)
        self.btn_route_date.clicked.connect(self.query_by_route_and_date)
        self.btn_close.clicked.connect(self.close)

    # ---------------- 查询方法 ----------------

    def query_by_origin(self):
        origin, ok = QInputDialog.getText(self, "按出发地查询", "请输入出发地：")
        if not ok or not origin.strip():
            QMessageBox.warning(self, "提示", "出发地不能为空。")
            return
        results = self.flight_service.search_schedules(origin=origin.strip())
        self.show_results(results)

    def query_by_destination(self):
        destination, ok = QInputDialog.getText(self, "按目的地查询", "请输入目的地：")
        if not ok or not destination.strip():
            QMessageBox.warning(self, "提示", "目的地不能为空。")
            return
        results = self.flight_service.search_schedules(destination=destination.strip())
        self.show_results(results)

    def query_by_route(self):
        origin, ok1 = QInputDialog.getText(self, "按出发地+目的地查询", "请输入出发地：")
        if not ok1 or not origin.strip():
            QMessageBox.warning(self, "提示", "出发地不能为空。")
            return
        destination, ok2 = QInputDialog.getText(self, "按出发地+目的地查询", "请输入目的地：")
        if not ok2 or not destination.strip():
            QMessageBox.warning(self, "提示", "目的地不能为空。")
            return
        results = self.flight_service.search_schedules(origin=origin.strip(), destination=destination.strip())
        self.show_results(results)

    def query_by_route_and_date(self):
        origin, ok1 = QInputDialog.getText(self, "按出发地+目的地+日期查询", "请输入出发地：")
        if not ok1 or not origin.strip():
            QMessageBox.warning(self, "提示", "出发地不能为空。")
            return
        destination, ok2 = QInputDialog.getText(self, "按出发地+目的地+日期查询", "请输入目的地：")
        if not ok2 or not destination.strip():
            QMessageBox.warning(self, "提示", "目的地不能为空。")
            return
        flight_date, ok3 = QInputDialog.getText(self, "按出发地+目的地+日期查询", "请输入日期 (YYYY-MM-DD)：")
        if not ok3 or not flight_date.strip():
            QMessageBox.warning(self, "提示", "日期不能为空。")
            return
        results = self.flight_service.search_schedules(
            origin=origin.strip(),
            destination=destination.strip(),
            flight_date=flight_date.strip()
        )
        self.show_results(results)

    # ---------------- 显示结果 ----------------

    def show_results(self, results):
        if not results:
            QMessageBox.information(self, "查询结果", "未查询到相关航班。")
            return

        table = QTableWidget()
        table.setWindowTitle("查询结果")
        table.setColumnCount(5)
        headers = ["排班ID", "航班号", "出发时间", "到达时间", "状态 / 剩余座位"]
        table.setHorizontalHeaderLabels(headers)
        table.setRowCount(len(results))

        for i, r in enumerate(results):
            table.setItem(i, 0, QTableWidgetItem(str(r.get('schedule_id', ''))))
            table.setItem(i, 1, QTableWidgetItem(str(r.get('flight_no', ''))))
            table.setItem(i, 2, QTableWidgetItem(str(r.get('departure_time', ''))))
            table.setItem(i, 3, QTableWidgetItem(str(r.get('arrival_time', ''))))
            status = f"{r.get('status', '未知')} / {r.get('remaining_seats', '未知')}"
            table.setItem(i, 4, QTableWidgetItem(status))

        table.resizeColumnsToContents()
        table.resize(700, 300)
        table.show()

        # 保持引用，防止窗口被垃圾回收
        self.result_tables.append(table)
