from PyQt6.QtWidgets import QApplication, QStackedWidget
import sys
import socket
from client.signin import SigninWindow
from client.signup import SignupWindow

# we should use stack widget for swap between pages
class MainApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.stacked_widget = QStackedWidget()

        sock = socket.socket(socket.AF_INET , socket.SOCK_STREAM)
        sock.connect(("127.0.0.1" , 1234))

        self.signin_window = SigninWindow(sock ,
            show_signup_callback=self.show_signup
        )
        
        self.signup_window = SignupWindow( sock , 
            show_signin_callback=self.show_signin
        )
        
        self.stacked_widget.addWidget(self.signin_window)
        self.stacked_widget.addWidget(self.signup_window)
        
    def show_signin(self):
        self.stacked_widget.setCurrentWidget(self.signin_window)
    
    def show_signup(self):
        self.stacked_widget.setCurrentWidget(self.signup_window)
        
    def run(self):
        self.stacked_widget.show()
        sys.exit(self.app.exec())

if __name__ == "__main__":
    main_app = MainApp()
    main_app.run()