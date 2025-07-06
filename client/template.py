import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QListWidget, QPushButton, QMessageBox, QFileDialog, QLabel, QListWidgetItem, QLineEdit)
from PyQt6.QtGui import QIcon, QColor
from PyQt6.QtCore import QSize, Qt , pyqtSignal , QThread
import shutil
import os
import random
import socket

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class ReceiverThread(QThread):
    message_received = pyqtSignal(str)

    def __init__(self, sock):
        super().__init__()
        self.sock = sock
        self.running = True

    def run(self):
        while self.running:
            try:
                msg = self.sock.recv(1024).decode('utf-8')
                if msg:
                    self.message_received.emit(msg.strip())
                else:
                    break
            except:
                break

    def stop(self):
        self.running = False
        self.quit()


class MainWindow(QMainWindow):
    def __init__(self , username):
        super().__init__()
        self.setWindowTitle("Messenger")
        self.setGeometry(100, 100, 800, 600)
        self.username = username

        self.all_contacts = []
        self.messaged_contacts = []
        self.messages = {}
        self.current_contact = None

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QHBoxLayout(main_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        main_widget.setStyleSheet("background-color: #1C2526;")

        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(10, 10, 10, 10)

        nav_widget = QWidget()
        nav_layout = QHBoxLayout(nav_widget)
        self.settings_button = QPushButton()
        self.profile_button = QPushButton()
        self.contacts_button = QPushButton()

        button_style = """
            QPushButton {
                background-color: #4A4A4A;
                border: none;
                border-radius: 20px;
                min-width: 40px;
                min-height: 40px;
            }
            QPushButton:hover {
                background-color: #5A5A5A;
            }
        """
        self.settings_button.setStyleSheet(button_style)
        self.profile_button.setStyleSheet(button_style)
        self.contacts_button.setStyleSheet(button_style)

        self.settings_button.setIcon(
            QIcon(os.path.join(BASE_DIR, "settings_icon.png")))
        self.settings_button.setIconSize(QSize(32, 32))
        self.profile_button.setIcon(
            QIcon(os.path.join(BASE_DIR, "profile_icon.png")))
        self.profile_button.setIconSize(QSize(32, 32))
        self.contacts_button.setIcon(
            QIcon(os.path.join(BASE_DIR, "contacts_icon.png")))
        self.contacts_button.setIconSize(QSize(32, 32))

        self.profile_button.clicked.connect(self.choose_image)
        self.contacts_button.clicked.connect(self.show_contacts)

        nav_layout.addWidget(self.settings_button)
        nav_layout.addWidget(self.profile_button)
        nav_layout.addWidget(self.contacts_button)
        nav_layout.addStretch()
        left_layout.addWidget(nav_widget)

        left_layout.addWidget(QLabel("Recent Chats"))
        self.recent_chats_list = QListWidget()
        self.recent_chats_list.setStyleSheet("""
            QListWidget {
                background-color: #3C3C3C;  
                border: none;
            }
            QListWidget::item {
                background-color: #4A4A4A; 
                border-radius: 10px;
                margin: 5px;
                padding: 10px;
                color: #FFFFFF;
            }
            QListWidget::item:selected {
                background-color: #5A5A5A;
            }
        """)
        self.recent_chats_list.itemClicked.connect(self.show_chat)
        self.update_recent_chats()
        left_layout.addWidget(self.recent_chats_list)
        layout.addWidget(left_widget, 1)

        self.right_widget = QWidget()
        right_layout = QVBoxLayout(self.right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)
        self.right_widget.setStyleSheet("background-color: transparent;")

        self.chat_widget = QWidget()
        chat_layout = QVBoxLayout(self.chat_widget)
        chat_layout.setContentsMargins(0, 0, 0, 0)
        chat_layout.setSpacing(0)
        self.chat_display = QListWidget()
        self.chat_display.setStyleSheet("""
            QListWidget {
                background-color: #2E2E2E; 
                border: none;
            }
            QListWidget::item {
                margin: 5px 10px;
                padding: 10px;
                border-radius: 10px;
                max-width: 60%;
                color: #FFFFFF;
            }
        """)
        chat_layout.addWidget(self.chat_display, 1)
        input_widget = QWidget()
        input_layout = QHBoxLayout(input_widget)
        input_layout.setContentsMargins(10, 10, 10, 10)
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Type a message...")
        self.message_input.setStyleSheet("""
            padding: 8px;
            border-radius: 5px;
            background-color: #E0E0E0; 
            color: #000000;
        """)
        self.send_button = QPushButton("Send")
        self.send_button.setStyleSheet("""
            background-color: #4682B4;
            color: white;
            border: none;
            padding: 8px;
            border-radius: 5px;
        """)
        self.send_button.clicked.connect(self.send_message)
        input_layout.addWidget(self.message_input)
        input_layout.addWidget(self.send_button)
        chat_layout.addWidget(input_widget)
        self.chat_widget.hide()
        right_layout.addWidget(self.chat_widget)

        self.contacts_widget = QWidget()
        contacts_layout = QVBoxLayout(self.contacts_widget)
        contacts_layout.setContentsMargins(10, 10, 10, 10)
        contacts_layout.addWidget(QLabel("All Contacts"))
        self.contacts_list = QListWidget()
        self.contacts_list.setStyleSheet("""
            QListWidget {
                background-color: #3C3C3C;  
                border: none;
            }
            QListWidget::item {
                background-color: #4A4A4A; 
                border-radius: 10px;
                margin: 5px;
                padding: 10px;
                color: #FFFFFF;
            }
            QListWidget::item:selected {
                background-color: #5A5A5A;
            }
        """)
        self.contacts_list.itemClicked.connect(self.start_chat)
        self.update_contacts_list()
        contacts_layout.addWidget(self.contacts_list)
        self.add_contact_button = QPushButton("Add Contact")
        self.add_contact_button.setStyleSheet("""
            background-color: #4A4A4A;
            border: 1px solid #5A5A5A;
            padding: 8px;
            border-radius: 5px;
            color: #FFFFFF;
        """)
        self.add_contact_button.setIcon(
            QIcon(os.path.join(BASE_DIR, "add_icon.png")))
        self.add_contact_button.setIconSize(QSize(32, 32))
        self.add_contact_button.clicked.connect(self.add_new_contact)
        contacts_layout.addWidget(self.add_contact_button)
        self.contacts_widget.hide()
        right_layout.addWidget(self.contacts_widget)

        layout.addWidget(self.right_widget, 3)

    def update_recent_chats(self):
        self.recent_chats_list.clear()
        if not self.messaged_contacts:
            self.recent_chats_list.addItem("No recent chats")
        else:
            for contact in self.messaged_contacts:
                self.recent_chats_list.addItem(contact)

    def update_contacts_list(self):
        self.contacts_list.clear()
        for contact in self.all_contacts:
            self.contacts_list.addItem(contact)

    def show_contacts(self):
        self.chat_widget.hide()
        self.contacts_widget.show()

    def show_chat(self, item):
        if item.text() == "No recent chats":
            return
        self.contacts_widget.hide()
        self.chat_widget.show()
        self.current_contact = item.text()
        self.update_chat_display()

    def start_chat(self, item):
        contact = item.text()
        if contact not in self.messaged_contacts:
            self.messaged_contacts.append(contact)
            self.messages[contact] = []
            self.update_recent_chats()
        self.current_contact = contact
        self.contacts_widget.hide()
        self.chat_widget.show()
        self.update_chat_display()

    def update_chat_display(self):
        self.chat_display.clear()
        if self.current_contact in self.messages:
            for msg in self.messages[self.current_contact]:
                item = QListWidgetItem()
                item.setText(msg["text"])
                if msg["sender"] == "user":
                    item.setBackground(QColor("#87CEEB"))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                else:
                    item.setBackground(QColor("#90EE90"))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft)
                self.chat_display.addItem(item)
        self.chat_display.scrollToBottom()

    def send_message(self):
        message = self.message_input.text().strip()
        if not message or not self.current_contact:
            return
        while True:
            client_sock = socket.socket(socket.AF_INET , socket.SOCK_STREAM)
            client_sock.connect(("localhost" , 1234))
            client_sock.send({
                "action" : "MESSAGE_REQUEST",
                "sender" : self.username,
                "receiver" : self.current_contact,
                "message" : message
            }.encode("utf-8"))
            break        
        
        self.update_chat_display()
        if self.current_contact not in self.messaged_contacts:
            self.messaged_contacts.append(self.current_contact)
            self.update_recent_chats()


        # if self.current_contact not in self.messages:
        #     self.messages[self.current_contact] = []
        # self.messages[self.current_contact].append(
        #     {"sender": "user", "text": message})
        # self.update_chat_display()
        # self.message_input.clear()
        # if random.random() < 0.5:
        #     self.messages[self.current_contact].append({
        #         "sender": "other",
        #         "text": f"Reply from {self.current_contact}"
        #     })
        #     self.update_chat_display()
        # if self.current_contact not in self.messaged_contacts:
        #     self.messaged_contacts.append(self.current_contact)
        #     self.update_recent_chats()

############################
    def add_new_contact(self):
        new_contact = f"Contact_{len(self.all_contacts) + 1}"
        self.all_contacts.append(new_contact)
        self.update_contacts_list()
        QMessageBox.information(
            self, "Success", f"Contact {new_contact} added!")

    def choose_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Profile Picture",
            "",
            "Image Files (*.png *.jpg *.jpeg)"
        )
        if file_path:
            dest = os.path.join(BASE_DIR, "profile.jpg")
            try:
                shutil.copyfile(file_path, dest)
                QMessageBox.information(
                    self, "Success", "Profile picture updated!")
            except Exception as e:
                QMessageBox.warning(
                    self, "Error", f"Could not update picture:\n{e}")


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
