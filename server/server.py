import socket
import threading
import pickle
from database10 import DatabaseManager

client_handlers = []
handlers_lock = threading.Lock()

host = '127.0.0.1'
port = 1234

class ChatServer(threading.Thread):
    def __init__(self, conn: socket.socket, addr):
        super().__init__(daemon=True)
        self.conn = conn
        self.addr = addr
        self.username = None
        self.db = DatabaseManager()
        self.running = True
        
        # ایجاد فایل‌های خواندن/نوشتن با بافرینگ خطی
        self.reader = conn.makefile('rb')  # حالت باینری برای پیکل
        self.writer = conn.makefile('wb')  # حالت باینری برای پیکل
    
    def run(self):
        try:
            while self.running:
                try:
                    # دریافت داده با پیکل
                    data = pickle.load(self.reader)
                    self.handle_request(data)
                except (EOFError, ConnectionResetError):
                    break
                except Exception as e:
                    print(f"Error handling client {self.addr}: {e}")
                    break
        finally:
            self.cleanup()

    def send_data(self, data):
        try:
            pickle.dump(data, self.writer)
            self.writer.flush()  # اطمینان از ارسال فوری داده
        except Exception as e:
            print(f"Send error: {e}")
            self.running = False

    def handle_request(self, request):
        action = request.get('action')
        
        if action == "MESSAGE":
            self.handle_message(request)
        elif action == "SIGNIN":
            self.handle_signin(request.get('username'), request.get('password'))
        elif action == "SIGNUP":
            self.handle_signup(
                request.get('username'),
                request.get('password'),
                request.get('bio')
            )
        elif action == "HISTORY":
            self.handle_history(request)

    def handle_message(self, request):
        try:
            if not self.validate_user(request['sender']):
                return
                
            # ذخیره پیام در دیتابیس
            self.db.add_message_to_db(
                request['sender'],
                request['receiver'],
                request['message']
            )
            
            # ارسال پیام به دریافت کننده
            self.broadcast(request)
        except Exception as e:
            print(f"Message handling error: {e}")

    def handle_signin(self, username, password):
        try:
            if self.db.verify_user(username, password):
                self.username = username
                with handlers_lock:
                    client_handlers.append(self)
                self.send_data({"status": "success"})
            else:
                self.send_data({"status": "fail", "reason": "Invalid credentials"})
        except Exception as e:
            print(f"Signin error: {e}")
            self.send_data({"status": "error", "reason": str(e)})

    def handle_signup(self, username, password, bio):
        try:
            
            if self.db.add_user(username, password, bio , None):
                self.send_data({"status": "success"})
            else :
                self.send_data({"status": "fail", "reason": "Username exists"})
        except Exception as e:
            print(f"Signup error: {e}")
            self.send_data({"status": "error", "reason": str(e)})

    def handle_history(self, request):
        try:
            history = self.db.history_chat(request)
            self.send_data(history)
        except Exception as e:
            print(f"History error: {e}")
            self.send_data({"status": "error", "reason": str(e)})

    def broadcast(self, message):
        target_user = message['receiver']
        with handlers_lock:
            for handler in client_handlers.copy():
                if handler.username == target_user:
                    try:
                        handler.send_data(message)
                    except Exception:
                        handler.cleanup()

    def validate_user(self, username):
        return username == self.username

    def cleanup(self):
        self.running = False
        try:
            self.writer.close()
            self.reader.close()
            self.conn.close()
        except Exception:
            pass
            
        with handlers_lock:
            if self in client_handlers:
                client_handlers.remove(self)
                
        if self.username:
            print(f"{self.username} disconnected")

def server_connect():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            server.bind((host, port))
            server.listen()
            print(f"Server started on {host}:{port}")

            while True:
                try:
                    conn, addr = server.accept()
                    print(f"New connection from {addr}")
                    handler = ChatServer(conn, addr)
                    handler.start()
                except KeyboardInterrupt:
                    break
                except Exception as e:
                    print(f"Connection error: {e}")
        finally:
            print("Shutting down server")
            with handlers_lock:
                for handler in client_handlers.copy():
                    handler.cleanup()

if __name__ == "__main__":
    server_connect()