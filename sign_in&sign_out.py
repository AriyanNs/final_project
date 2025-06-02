from PyQt6.QtWidgets import QApplication , QLabel, QPushButton,QLineEdit ,QVBoxLayout , QStackedWidget ,QWidget , QHBoxLayout
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import sys

class SigninWindow(QWidget) :
    def __init__ (self) :
        super().__init__()
        
        self.setStyleSheet("background-color: darkblue;")
        self.setGeometry(200, 200, 700, 400)
        self.main_layout = QVBoxLayout()

        #sign in label
        self.label1 = QLabel("Sign In")
        self.label1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.label1)

        #messenger label with font
        self.label2 = QLabel("Messenger")
        messenger_font = QFont("Montserrat" , 20 , QFont.Weight.Bold)
        self.label2.setFont(messenger_font)
        self.label2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.label2)

        #username input
        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")
        self.main_layout.addWidget(self.username, alignment=Qt.AlignmentFlag.AlignCenter)
        
        
        #password input
        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.main_layout.addWidget(self.password, alignment=Qt.AlignmentFlag.AlignCenter)


        #buttons layout
        button_layout  = QHBoxLayout()
        signin_button = QPushButton("Sign In")
        go_signup_button = QPushButton("Go to Sign Up")

        button_layout.addWidget(signin_button)
        button_layout.addWidget(go_signup_button)

        self.main_layout.addLayout(button_layout)
        self.setLayout(self.main_layout)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SigninWindow()
    window.show()
    sys.exit(app.exec())

