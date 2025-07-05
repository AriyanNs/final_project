import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QPushButton, QMessageBox, QFileDialog, QLabel,
    QListWidgetItem, QLineEdit, QDialog, QInputDialog
)
from PyQt6.QtGui import QIcon, QColor, QPixmap, QPainter, QBrush
from PyQt6.QtCore import QSize, Qt
import shutil
import os
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class ProfileDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("My Profile")
        self.setFixedSize(400, 300)
        layout = QVBoxLayout(self)
        self.setStyleSheet("background-color: #2C2C2C; color: white;")

        self.pic_label = QLabel()
        self.pic_label.setFixedSize(100, 100)
        self.pic_label.setStyleSheet("border-radius: 50px; background-color: #888888;")
        layout.addWidget(self.pic_label, alignment=Qt.AlignmentFlag.AlignHCenter)
        self.update_profile_pic()

        self.username_display = QLineEdit()
        self.username_display.setReadOnly(True)
        self.username_display.setStyleSheet("padding: 8px; background-color: #3C3C3C; border-radius: 5px;")
        layout.addWidget(QLabel("Username:"))
        layout.addWidget(self.username_display)

        self.bio_display = QLineEdit()
        self.bio_display.setReadOnly(True)
        self.bio_display.setStyleSheet("padding: 8px; background-color: #3C3C3C; border-radius: 5px;")
        layout.addWidget(QLabel("Bio:"))
        layout.addWidget(self.bio_display)

        self.update_fields()

    def update_profile_pic(self):
        pic_path = os.path.join(BASE_DIR, "profile.jpg")
        if os.path.exists(pic_path):
            pixmap = QPixmap(pic_path).scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatioByExpanding, Qt.TransformationMode.SmoothTransformation)
            mask = QPixmap(100, 100)
            mask.fill(Qt.GlobalColor.transparent)
            painter = QPainter(mask)
            painter.setBrush(QBrush(pixmap))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(0, 0, 100, 100)
            painter.end()
            self.pic_label.setPixmap(mask)

    def update_fields(self):
        self.username_display.setText(self.parent().username)
        self.bio_display.setText(self.parent().bio)


class ContactDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("All Contacts")
        self.setFixedSize(400, 500)
        self.setStyleSheet("background-color: #2C2C2C; color: white;")
        layout = QVBoxLayout(self)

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
        layout.addWidget(self.contacts_list)

        self.add_contact_button = QPushButton("Add Contact")
        self.add_contact_button.setStyleSheet("background-color: #4A4A4A; padding: 8px; border-radius: 5px;")
        self.add_contact_button.clicked.connect(self.open_add_contact_dialog)
        layout.addWidget(self.add_contact_button)

        self.update_contacts()

    def update_contacts(self):
        self.contacts_list.clear()
        for contact in self.parent().all_contacts:
            self.contacts_list.addItem(contact)

    def start_chat(self, item):
        self.parent().start_chat(item)
        self.close()

    def open_add_contact_dialog(self):
        dialog = AddContactDialog(self.parent())
        dialog.exec()
        self.update_contacts()


class AddContactDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("Add New Contact")
        self.setFixedSize(300, 200)
        layout = QVBoxLayout(self)
        self.setStyleSheet("background-color: #2C2C2C; color: white;")

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Contact Name")
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Phone Number")
        self.add_button = QPushButton("Add")

        for w in [self.name_input, self.phone_input]:
            w.setStyleSheet("padding: 8px; background-color: #3C3C3C; border-radius: 5px;")
            layout.addWidget(w)

        self.add_button.setStyleSheet("padding: 8px; background-color: #4682B4; color: white; border-radius: 5px;")
        layout.addWidget(self.add_button)

        self.add_button.clicked.connect(self.add_contact)

    def add_contact(self):
        name = self.name_input.text().strip()
        phone = self.phone_input.text().strip()
        if not name or not phone:
            QMessageBox.warning(self, "Error", "Both fields must be filled.")
        else:
            self.parent().all_contacts.append(name)
            self.parent().update_contacts_list()
            QMessageBox.information(self, "Success", f"Contact {name} added!")
            self.close()

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setFixedSize(400, 400)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        self.setStyleSheet("background-color: #2C2C2C; color: white;")

        self.username_btn = QPushButton("Change Username")
        self.password_btn = QPushButton("Change Password")
        self.bio_btn = QPushButton("Change Bio")
        self.pic_btn = QPushButton("Change Profile Picture")
        self.logout_btn = QPushButton("Log Out")

        for btn in [self.username_btn, self.password_btn, self.bio_btn, self.pic_btn, self.logout_btn]:
            btn.setStyleSheet("padding: 8px; background-color: #3C3C3C; border-radius: 5px;")
            layout.addWidget(btn)

        self.username_btn.clicked.connect(self.change_username)
        self.password_btn.clicked.connect(self.change_password)
        self.bio_btn.clicked.connect(self.change_bio)
        self.pic_btn.clicked.connect(self.change_picture)
        self.logout_btn.clicked.connect(self.logout)

    def change_username(self):
        text, ok = QInputDialog.getText(self, "Change Username", "Enter new username:")
        if ok and text.strip():
            self.parent().username = text.strip()
            QMessageBox.information(self, "Success", "Username updated!")

    def change_password(self):
        p1, ok1 = QInputDialog.getText(self, "Change Password", "New password:", QLineEdit.EchoMode.Password)
        if not ok1 or not p1.strip():
            return
        p2, ok2 = QInputDialog.getText(self, "Confirm Password", "Repeat new password:", QLineEdit.EchoMode.Password)
        if not ok2 or p1 != p2:
            QMessageBox.warning(self, "Error", "Passwords do not match.")
        else:
            QMessageBox.information(self, "Success", "Password updated!")

    def change_bio(self):
        text, ok = QInputDialog.getText(self, "Change Bio", "New bio (max 100 characters):")
        if ok and len(text.strip()) <= 100:
            self.parent().bio = text.strip()
            QMessageBox.information(self, "Success", "Bio updated!")

    def change_picture(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Profile Picture", "", "Image Files (*.png *.jpg *.jpeg)")
        if file_path:
            dest = os.path.join(BASE_DIR, "profile.jpg")
            try:
                shutil.copyfile(file_path, dest)
                QMessageBox.information(self, "Success", "Profile picture updated!")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Could not update picture:\n{e}")

    def logout(self):
        confirm = QMessageBox.question(self, "Confirm Logout", "Are you sure you want to log out?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if confirm == QMessageBox.StandardButton.Yes:
            QMessageBox.information(self, "Logged Out", "You have been logged out.")
            self.close()



class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chat App")
        self.setGeometry(100, 100, 800, 600)

        self.username = "user123"
        self.bio = "No bio yet"

        self.all_contacts = ["Alice", "Bob", "Charlie"]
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
        for btn in [self.settings_button, self.profile_button, self.contacts_button]:
            btn.setStyleSheet(button_style)

        self.settings_button.setIcon(QIcon(os.path.join(BASE_DIR, "settings_icon.png")))
        self.profile_button.setIcon(QIcon(os.path.join(BASE_DIR, "profile_icon.png")))
        self.contacts_button.setIcon(QIcon(os.path.join(BASE_DIR, "contacts_icon.png")))
        for btn in [self.settings_button, self.profile_button, self.contacts_button]:
            btn.setIconSize(QSize(32, 32))

        self.settings_button.clicked.connect(self.show_settings)
        self.profile_button.clicked.connect(self.show_profile)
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
                color: #FFFFFF;
            }
        """)
        chat_layout.addWidget(self.chat_display, 1)

        input_widget = QWidget()
        input_layout = QHBoxLayout(input_widget)
        input_layout.setContentsMargins(10, 10, 10, 10)
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Type a message...")
        self.message_input.setStyleSheet("padding: 8px; border-radius: 5px; background-color: #E0E0E0; color: #000000;")
        self.send_button = QPushButton("Send")
        self.send_button.setStyleSheet("background-color: #4682B4; color: white; border: none; padding: 8px; border-radius: 5px;")
        self.send_button.clicked.connect(self.send_message)
        input_layout.addWidget(self.message_input)
        input_layout.addWidget(self.send_button)
        chat_layout.addWidget(input_widget)
        self.chat_widget.hide()
        right_layout.addWidget(self.chat_widget)
        layout.addWidget(self.right_widget, 3)
    def update_recent_chats(self):
        self.recent_chats_list.clear()
        if not self.messaged_contacts:
            self.recent_chats_list.addItem("No recent chats")
        else:
            for contact in self.messaged_contacts:
                self.recent_chats_list.addItem(contact)

    def update_contacts_list(self):
        pass  

    def show_chat(self, item):
        if item.text() == "No recent chats":
            return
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
        self.chat_widget.show()
        self.update_chat_display()

    def update_chat_display(self):
        self.chat_display.clear()
        if self.current_contact in self.messages:
            for msg in self.messages[self.current_contact]:
                item = QListWidgetItem(msg["text"])
                if msg["sender"] == "user":
                    item.setBackground(QColor("#4682B4"))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignRight)
                else:
                    item.setBackground(QColor("#3CB371"))
                    item.setTextAlignment(Qt.AlignmentFlag.AlignLeft)
                item.setSizeHint(item.sizeHint())
                self.chat_display.addItem(item)
        self.chat_display.scrollToBottom()

    def send_message(self):
        message = self.message_input.text().strip()
        if not message or not self.current_contact:
            return
        if self.current_contact not in self.messages:
            self.messages[self.current_contact] = []
        self.messages[self.current_contact].append({"sender": "user", "text": message})
        self.update_chat_display()
        self.message_input.clear()
        if random.random() < 0.5:
            self.messages[self.current_contact].append({
                "sender": "other",
                "text": f"Reply from {self.current_contact}"
            })
            self.update_chat_display()
        if self.current_contact not in self.messaged_contacts:
            self.messaged_contacts.append(self.current_contact)
            self.update_recent_chats()

    def show_settings(self):
        dialog = SettingsDialog(self)
        dialog.exec()

    def show_profile(self):
        dialog = ProfileDialog(self)
        dialog.exec()

    def show_contacts(self):
        dialog = ContactDialog(self)
        dialog.exec()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
