from PyQt6.QtWidgets import QApplication , QLabel, QPushButton,QLineEdit ,QVBoxLayout , QStackedWidget ,QWidget , QHBoxLayout,QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import sys
from template import MainWindow
import socket
import pickle
import bcrypt
import threading

class FirstPage(QWidget) :
    def __init__(self):
        super().__init__()
        self.sock = sock

        self.setStyleSheet("background-color: darkblue;")
        self.setGeometry(200, 200, 700, 400)
        

        self.stacked_widget = QStackedWidget()


        self.signin_window = SigninWindow(self.stacked_widget)
        self.signup_window = SignupWindow(self.stacked_widget , sock)

        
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
        self._username = QLineEdit()
        self._username.setPlaceholderText("Username")
        self.main_layout.addWidget(self._username, alignment=Qt.AlignmentFlag.AlignCenter)
        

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
            
        #press sign in button 
        signin_button.clicked.connect(self.press_signin)
        
        #press go sign up button
        go_signup_button.clicked.connect(self.go_to_signup)
        
    @property
    def username(self):
        return self._username.text()
    @property
    def password(self):
        return self.__password.text()
    

    def press_signin(self):
        sock = socket.socket(socket.AF_INET , socket.SOCK_STREAM)
        sock.connect(("localhost" , 1234))
    
        request = {
            "action" : "SIGNIN",
            "username" : self.username,
            "password" : self.password,
        }
        sock.sendall(request.encode('utf-8'))
        response = sock.recv(1024).decode('utf-8')

        if response.get('status') == "success":
            self.main_window = MainWindow(self.username)
            self.main_window.show()
            self.main_window.close()
        else :
            error = QMessageBox()
            error.setWindowTitle("Alert")
            error.setText("Incorrect Username")
            error.setStandardButtons(QMessageBox.StandardButton.Ok)
            error.exec()                        
        
    def go_to_signup(self):
        self.stacked_widget.setCurrentWidget(self.stacked_widget.widget(1))


class SignupWindow(QWidget) :
    def __init__(self,stacked_widget , sock):
        
        super().__init__()
        self.stacked_widget = stacked_widget
        self.sock = sock
        self.received_responses = [] 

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
        self._username = QLineEdit()
        self._username.setPlaceholderText("Username")
        self.main_layout.addWidget(self._username, alignment=Qt.AlignmentFlag.AlignCenter)
        
        #password input
        self._password = QLineEdit()
        self._password.setPlaceholderText("Password")
        self._password.setEchoMode(QLineEdit.EchoMode.Password)
        self.main_layout.addWidget(self._password, alignment=Qt.AlignmentFlag.AlignCenter)

        #biography input
        self._bio = QLineEdit()
        self._bio.setPlaceholderText("biography")
        self.main_layout.addWidget(self._bio, alignment=Qt.AlignmentFlag.AlignCenter)
        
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

        self.recv_thread = threading.Thread(target=self.receive_messages, daemon=True)
        self.recv_thread.start()



    def receive_messages(self):
        while hasattr(self, 'sock') and self.sock:
            try:
                data = self.sock.recv(4096)
                if not data:
                    print("Server closed connection properly")
                    break
                    
                data = pickle.loads(data)
                self.handle_server_response(data)
                    
            except ConnectionResetError:
                print("Server forcibly closed connection")
                break
            except Exception as e:
                print(f"Receive error: {e}")
                break

    def handle_server_response(self, data):
        self.received_responses.append(data)
        if data.get("status") == "success":
            print("Success", "Registration successful!")
            self.go_to_signin()
            QMessageBox.information(self , "Success" , "Success")
        elif data.get("status") == "error":
            QMessageBox.warning(self , "Fail" , data.get("reason"))
        elif data.get("status") == "fail":
            QMessageBox.warning(self , "Fail" , data.get("reason"))
    
    def safe_send(self, data):
        if not hasattr(self, 'sock') or not self.sock:
            return False
            
        try:
            self.sock.sendall(pickle.dumps(data))
            return True
        except Exception as e:
            print(f"Send failed: {e}")
            return False

    def signup_clicked(self):
        hashed = bcrypt.hashpw(self.password.encode('utf-8') , bcrypt.gensalt())
        try:
            request = {
                "action": "SIGNUP",
                "username": self.username,
                "password": hashed ,
                "biography": self.bio
            }
            if not self.safe_send(request):
                QMessageBox.warning(self, "Error", "Connection lost")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Signup failed: {str(e)}")


    @property
    def username(self):
        return self._username.text()
    @property
    def password(self):
        return self._password.text()
    @property
    def bio(self):
        return self._bio.text()
    
    def closeevent(self, event):
        if hasattr(self, 'sock') and self.sock:
            self.sock.close()
        event.accept()

    def go_to_signin(self):
        self.stacked_widget.setCurrentWidget(self.stacked_widget.widget(0))



if __name__ == "__main__":
    app = QApplication(sys.argv)
    sock =socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(("127.0.0.1", 1234))
    window = FirstPage()

    window.show()
    sys.exit(app.exec())
