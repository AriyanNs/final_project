from PyQt6.QtWidgets import QApplication , QLabel, QPushButton,QLineEdit ,QVBoxLayout , QStackedWidget ,QWidget , QHBoxLayout,QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import sys

import bcrypt

import sqlite3

conn = sqlite3.connect("users.db")
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    biography TEXT
);
''')
conn.commit()
conn.close()

class User:
    def __init__(self, username, password, biography):
        self._username = username
        self._password = password
        self._biography = biography

    @property
    def username(self):
        return self._username

    @property
    def password(self):
        return self._password

    def username_find(self):

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
    
        cursor.execute("SELECT * FROM users WHERE username = ?", (self.username,))
        record = cursor.fetchone()

        conn.close()

        return record
    
    def new_user(self) :
        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        try :
            cursor.execute("INSERT INTO  users (username , password , biography) VALUES (? , ? , ?)" , (self._username , self._password.decode('utf-8') , self._biography))
            conn.commit()
            return True
        
        except sqlite3.IntegrityError :
            return False
        finally:
            conn.close()

class FirstPage(QWidget) :
    def __init__(self):
        super().__init__()

        self.setStyleSheet("background-color: darkblue;")
        self.setGeometry(200, 200, 700, 400)
        

        self.stacked_widget = QStackedWidget()


        self.signin_window = SigninWindow(self.stacked_widget)
        self.signup_window = SignupWindow(self.stacked_widget)

        
        self.stacked_widget.addWidget(self.signin_window)
        self.stacked_widget.addWidget(self.signup_window)
        
        
        layout = QVBoxLayout()
        layout.addWidget(self.stacked_widget)
        self.setLayout(layout)

        
        self.stacked_widget.setCurrentWidget(self.signin_window)


class SigninWindow(QWidget) :        
    def __init__ (self ,stacked_widget) :
        super().__init__()
        self.stacked_widget = stacked_widget
        
        
        self.setStyleSheet("background-color: darkblue;")
        self.setGeometry(200, 200, 700, 400)
        self.main_layout = QVBoxLayout()
        
        #sign in label
        self.__label1 = QLabel("Sign In")
        self.__label1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.__label1)

        #messenger label with font
        self.__label2 = QLabel("Messenger")
        messenger_font = QFont("Montserrat" , 20 , QFont.Weight.Bold)
        self.__label2.setFont(messenger_font)
        self.__label2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.__label2)

        #username input
        self.__username = QLineEdit()
        self.__username.setPlaceholderText("Username")
        self.main_layout.addWidget(self.__username, alignment=Qt.AlignmentFlag.AlignCenter)
        

        #password input
        self.__password = QLineEdit()
        self.__password.setPlaceholderText("Password")
        self.__password.setEchoMode(QLineEdit.EchoMode.Password)
        self.main_layout.addWidget(self.__password, alignment=Qt.AlignmentFlag.AlignCenter)


        #buttons layout
        button_layout  = QHBoxLayout()
        signin_button = QPushButton("Sign In")
        go_signup_button = QPushButton("Go to Sign Up")

        button_layout.addWidget(signin_button)
        button_layout.addWidget(go_signup_button)

        self.main_layout.addLayout(button_layout)
        self.setLayout(self.main_layout)

        #hash password which user give for comparing
        password_bytes = self.__password.text().encode('utf-8')
        salt = bcrypt.gensalt()
        self.__hashed_password = bcrypt.hashpw(password_bytes , salt)
        
        #user that person give
        user = User(self.__username.text() , self.__hashed_password , None)

        def press_signin():
            if user.username_find():
                pass
            
            else :
                error = QMessageBox()
                error.setWindowTitle("Alert")
                error.setText("Incorrect Username")
                error.setStandardButtons(QMessageBox.StandardButton.Ok)
                error.exec()                        
        
        #press sign in button 
        signin_button.clicked.connect(press_signin)
        
        #press go sign up button
        go_signup_button.clicked.connect(self.go_to_signup)
    
    def go_to_signup(self):
        self.stacked_widget.setCurrentWidget(self.stacked_widget.widget(1))


class SignupWindow(QWidget) :
    def __init__(self,stacked_widget):
        super().__init__()
        self.stacked_widget = stacked_widget
        

        self.setStyleSheet("background-color: darkblue;")
        self.setGeometry(200, 200, 700, 400)
        self.main_layout = QVBoxLayout()

        #sign up label
        self.__label1 = QLabel("Sign Up")
        self.__label1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.__label1)


        #messenger label with font
        self.__label2 = QLabel("Messenger")
        messenger_font = QFont("Montserrat" , 20 , QFont.Weight.Bold)
        self.__label2.setFont(messenger_font)
        self.__label2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.__label2)

        #username input
        self.__username = QLineEdit()
        self.__username.setPlaceholderText("Username")
        self.main_layout.addWidget(self.__username, alignment=Qt.AlignmentFlag.AlignCenter)
        
        #password input
        self.__password = QLineEdit()
        self.__password.setPlaceholderText("Password")
        self.__password.setEchoMode(QLineEdit.EchoMode.Password)
        self.main_layout.addWidget(self.__password, alignment=Qt.AlignmentFlag.AlignCenter)

        #biography input
        self.__bio = QLineEdit()
        self.__bio.setPlaceholderText("biography")
        self.main_layout.addWidget(self.__bio, alignment=Qt.AlignmentFlag.AlignCenter)
        
        #buttons layout
        button_layout  = QHBoxLayout()
        signup_button = QPushButton("Sign Up")
        go_signin_button = QPushButton("Go to Sign In")

        button_layout.addWidget(signup_button)
        button_layout.addWidget(go_signin_button)

        self.main_layout.addLayout(button_layout)
        self.setLayout(self.main_layout)
        
        #press go sign in button
        go_signin_button.clicked.connect(self.go_to_signin)
        
        #press sign up button 
        
        signup_button.clicked.connect(self.signup_clicked)
        
    def go_to_signin(self):
        self.stacked_widget.setCurrentWidget(self.stacked_widget.widget(0))

    def signup_clicked(self) :
        #hashing password
        password_bytes = self.__password.text().encode('utf-8')
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(password_bytes , salt)
        
        user = User(self.__username.text() , hashed_password , self.__bio.text())
        user.new_user()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FirstPage()
    window.show()
    sys.exit(app.exec())
