from PyQt5.QtWidgets import QApplication, QMainWindow, QPushButton, QVBoxLayout, QWidget
import sys
from GUI.user_gui import UserGUI
from GUI.staff_gui import StaffGUI

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("机票预订系统")

        layout = QVBoxLayout()

        self.user_button = QPushButton("用户入口")
        self.staff_button = QPushButton("工作人员入口")
        self.exit_button = QPushButton("退出系统")

        layout.addWidget(self.user_button)
        layout.addWidget(self.staff_button)
        layout.addWidget(self.exit_button)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # 信号绑定
        self.user_button.clicked.connect(self.open_user_gui)
        self.staff_button.clicked.connect(self.open_staff_gui)
        self.exit_button.clicked.connect(self.close)

    def open_user_gui(self):
        self.user_window = UserGUI()
        self.user_window.show()

    def open_staff_gui(self):
        self.staff_window = StaffGUI()
        self.staff_window.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
