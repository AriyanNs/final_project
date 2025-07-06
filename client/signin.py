from PyQt6.QtWidgets import QApplication , QLabel, QPushButton,QLineEdit ,QVBoxLayout , QStackedWidget ,QWidget , QHBoxLayout,QMessageBox
from PyQt6.QtCore import Qt , pyqtSignal , QThread
from PyQt6.QtGui import QFont
import sys
from client.adding_details import MainWindow
import socket


class ReceiverThread(QThread):
    message_received = pyqtSignal(str)

    def __init__(self, sock):
        super().__init__()
        self.sock = sock
        self.running = True


    def run(self):
        buffer = ""
        while self.running:
            try:
                #receiving requests
                data = self.sock.recv(4096).decode('utf-8')
                if not data:
                    break
                
                buffer += data
                

                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    line = line
                    if line: 
                        self.message_received.emit(line)
                        
            except socket.timeout:
                continue
            except Exception as e:
                print(f"Receive error: {e}")
                break

    def stop(self):
        self.running = False
        self.quit()

class SigninWindow(QWidget) :        
    def __init__ (self,sock , show_signup_callback) :
        super().__init__()

        self.sock = sock

        self.received_responses = []
        self.show_signup = show_signup_callback
        
        #making thread for user
        self.receiver = ReceiverThread(self.sock)
        self.receiver.message_received.connect(self.handle_server_start)
        self.receiver.start()
        
        self.setup_ui()

    def setup_ui(self) :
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
        self._password = QLineEdit()
        self._password.setPlaceholderText("Password")
        self._password.setEchoMode(QLineEdit.EchoMode.Password)
        self.main_layout.addWidget(self._password, alignment=Qt.AlignmentFlag.AlignCenter)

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
        go_signup_button.clicked.connect(self.press_go_to_signup)

    # use getter for security of class
    @property
    def username(self):
        return self._username.text()
    @property
    def password(self):
        return self._password.text()
    
    def receive_messages(self):
        while True:
            try:
                data = self.sock.recv(4096).encode('utf-8')
                data.split("|")
                print(data)
                if not data:
                    break
                        
            except Exception as e:
                print(f"Receive error: {e}")
                break

    #handling server responses for sign in and sign up
    def handle_server_start(self, data):
        if data.strip() == "success":
            print("Success", "Signed in Successful!")

            self.main_window = MainWindow(self.username)
            self.main_window.show()
            self.close()
            QMessageBox.information(self , "Success" , "Success")

        elif data.startswith("error"):
            error = QMessageBox()
            error.setWindowTitle("Alert")
            error.setText(data[6:])
            error.setStandardButtons(QMessageBox.StandardButton.Ok)
            error.exec()
    
    #send without break
    def safe_send(self, data):
        if not hasattr(self, 'sock') or not self.sock:
            return False
            
        try:
            print(f"Sending: {data + "\n".strip()}")
            self.sock.sendall(data + "\n".encode('utf-8'))
            return True
        except Exception as e:
            print(f"Send failed: {e}")
            return False
    
    #make request for server
    def press_signin(self):
        try:
            request = f"SIGNIN|{self.username}|{self.password}"

            if not self.safe_send(request):
                QMessageBox.warning(self, "Error", "Connection lost")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Signup failed: {e}")
    
    #close event for threads
    def closeEvent(self, event):
        if hasattr(self, 'receiver') and self.receiver.isRunning():
            self.receiver.stop()
        if hasattr(self, 'sock') and self.sock:
            try:
                self.sock.close()
            except:
                pass
        event.accept()
    
    def press_go_to_signup(self):
        self.show_signup()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SigninWindow()
    window.show()
    sys.exit(app.exec())
