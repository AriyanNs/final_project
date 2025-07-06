from PyQt6.QtWidgets import QApplication, QLabel, QPushButton, QLineEdit, QVBoxLayout, QWidget, QHBoxLayout, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
import sys
import socket
import pickle
import threading
from client.adding_details import MainWindow
from PyQt6.QtCore import QThread, pyqtSignal ,QTimer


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
                # receiving data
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


class SignupWindow(QWidget):
    def __init__(self, sock , show_signin_callback):
        super().__init__()
        self.show_signin = show_signin_callback
        self.sock = sock

        self.received_responses = []
        
        #start thread
        self.receiver = ReceiverThread(self.sock)
        self.receiver.message_received.connect(self.handle_server_response)
        self.receiver.start()
        
        self.setup_ui()
    

    def setup_ui(self):
        self.setStyleSheet("background-color: darkblue;")
        self.setGeometry(200, 200, 700, 400)
        self.main_layout = QVBoxLayout()

        # sign up label
        self.__label1 = QLabel("Sign Up")
        self.__label1.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.__label1)

        # messenger label with font
        self.__label2 = QLabel("Messenger")
        messenger_font = QFont("Montserrat", 20, QFont.Weight.Bold)
        self.__label2.setFont(messenger_font)
        self.__label2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.__label2)

        # username input
        self._username = QLineEdit()
        self._username.setPlaceholderText("Username")
        self.main_layout.addWidget(self._username, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # password input
        self._password = QLineEdit()
        self._password.setPlaceholderText("Password")
        self._password.setEchoMode(QLineEdit.EchoMode.Password)
        self.main_layout.addWidget(self._password, alignment=Qt.AlignmentFlag.AlignCenter)

        # biography input
        self._bio = QLineEdit()
        self._bio.setPlaceholderText("biography")
        self.main_layout.addWidget(self._bio, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # buttons layout
        button_layout = QHBoxLayout()
        signup_button = QPushButton("Sign Up")
        go_signin_button = QPushButton("Go to Sign In")

        button_layout.addWidget(signup_button)
        button_layout.addWidget(go_signin_button)

        self.main_layout.addLayout(button_layout)
        self.setLayout(self.main_layout)
        
        #connecting buttons
        go_signin_button.clicked.connect(self.go_to_signin)
        signup_button.clicked.connect(self.signup_clicked)
    @property
    def username(self):
        return self._username.text()
    
    @property
    def password(self):
        return self._password.text()
    
    @property
    def bio(self):
        return self._bio.text()
    

    def receive_messages(self):
        while True:
            try:
                data = self.sock.recv(4096).encode('utf-8')
                data.split("|")
                print(data)
                if not data:
                    break
        
                self.received_responses.append(data)
                
            except Exception as e:
                print(f"Receive error: {e}")
                break
    
    #handling server responses for sign in and sign up
    def handle_server_start(self, data):
        self.received_responses.append(data)
        if data.strip() == "success" :
            QMessageBox.information(self, "Success", "Registration successful!")
            self.main_window = MainWindow(self.username)
            self.main_window.show()
            self.close()

        elif data.startswith("error|") :
            QMessageBox.warning(self, "Error", "reason" + "Unknown error")
    
    def safe_send(self, data):
        if not hasattr(self, 'sock') or not self.sock:
            return False
            
        try:
            data_to_send = data + "\n"
            print(f"Sending: {data_to_send}")
            self.sock.sendall(data_to_send.encode('utf-8'))
            return True
        except Exception as e:
            print(f"Send failed: {e}")
            return False

    #make request for server
    def signup_clicked(self):
        try:
            bio = self.bio if self.bio else " "
            request = f"SIGNUP|{self.username}|{self.password}|{bio}"

            if not self.safe_send(request):
                QMessageBox.warning(self, "Error", "Connection lost")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Signup failed: {str(e)}")

    def closeEvent(self, event):
        if hasattr(self, 'receiver') and self.receiver.isRunning():
            self.receiver.stop()
        if hasattr(self, 'sock') and self.sock:
            try:
                self.sock.close()
            except:
                pass
        event.accept()

    def go_to_signin(self):
        self.show_signin()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    def show_signin():
        print("Switching to signin window")
    
    window = SignupWindow(show_signin)
    window.show()
    sys.exit(app.exec())
    