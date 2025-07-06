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
        super().__init__()
        self.conn = conn
        self.addr = addr
        self.username = None
        self.reader = conn.makefile('r' , encoding='utf-8')
        self.writer = conn.makefile('w' , encoding='utf-8')
        self.running = True 
        self.thread = None
        self.db = DatabaseManager()
    

    def run(self):
        try:
            with handlers_lock:
                client_handlers.append(self)

            while self.running :
                line = self.reader.readline()
                if not line :
                    break
                print(f"received :{line}")
                try:
                    self.handle_request(line)
                except Exception as e :
                    print(f"handling error : {e}")
        except Exception as e :
            print(f"error : {e}")

    #sending responses for clients
    def send_data(self, data):
        try:
            self.writer.write(data + "\n")
            self.writer.flush()  
        except Exception as e:
            print(f"Send error: {e}")
            self.running = False

    #managing requests which clients send
    def handle_request(self, request):


        # if action == "MESSAGE":
        #      self.handle_message(request)
        if request.startswith("SIGNIN"):
            self.handle_signin(request)
        if request.startswith("SIGNUP"):
            self.handle_signup(request)
        # elif action == "HISTORY":
        #     self.handle_history(request)


    def handle_message(self, request):
        try:
            if not self.validate_user(request['sender']):
                return
                

            self.db.add_message_to_db(
                # request['sender'],
                # request['receiver'],
                # request['message']
            )
            

            self.broadcast(request)
        except Exception as e:
            print(f"Message handling error: {e}")

    def handle_signin(self, request):
        try:
            parts = request.split("|")#parsing requet for database
            username , password = parts[1] , parts[2]
        
            if self.db.verify_user(username, password):
                self.username = username
                with handlers_lock:
                    client_handlers.append(self)
                self.send_data("success".strip())
            else:
                self.send_data("error|Username Exists !")
        except Exception as e:
            print(f"Signin error: {e}")
            self.send_data(f"error|{e}")

    def handle_signup(self,request):
        try:            
            parts = request.split("|")
            username , password , bio = parts[1] , parts[2] , parts[3]
            
            if self.db.add_user(username, password , bio , None):
                self.send_data("success")
                with handlers_lock:
                    client_handlers.append(self)
            else :
                self.send_data("error|username_exists")

        except Exception as e:
            print(f"Signup error: {e}")
            self.send_data(f"error|{e}")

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

    #close connection for sign out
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