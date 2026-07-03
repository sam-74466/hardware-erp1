import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from app.auth.login_window import LoginWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Pawar Hardware ERP")
    app.setWindowIcon(QIcon("assets/app_icon.ico"))

    login = LoginWindow()

    def on_login_success(user):
        login.close()
        from app.main_window import MainWindow
        window = MainWindow(current_user=user)
        window.showMaximized()
        app._main_window = window  # prevent garbage collection

    login.login_success.connect(on_login_success)
    login.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()