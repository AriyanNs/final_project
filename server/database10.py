import sqlite3
import bcrypt

class DatabaseManager:
    def __init__(self) :
        with sqlite3.connect("users.db") as conn :
            conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                bio TEXT,
                profile_image BLOB
            );
            """)
            conn.commit()
        
        with sqlite3.connect("messages.db") as conn2 :
            conn2.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender TEXT UNIQUE NOT NULL,
                receiver TEXT UNIQUE NOT NULL,
                message TEXT NOT NULL
            );
            """)
            conn2.commit()
    
    def add_user(self , username , password , bio , profile_image = None):
        conn = sqlite3.connect("users.db")
        if self.verify_user(username , password) :
            return False
        with sqlite3.connect("users.db") as conn :
            conn.execute("INSERT INTO users (username , password , bio , profile_image) VALUES (? , ? , ? , ?)",
                    (username , password , bio , profile_image)
        )
            conn.commit()   
            return True
        return False
    

    def verify_user(self , username , password):
        with sqlite3.connect("users.db") as conn :
            cursor = conn.cursor()
            cursor.execute(
                "SELECT password FROM users WHERE username = ?",
                (username,)
            )
        result = cursor.fetchone()

        if result :
            if password == result :
                return True 
        return False
    
    def add_message_to_db(self , sender , receiver , message):
        with sqlite3.connect("messages.db") as conn :
            try :
                conn.execute(
                    "INSERT INTO messages (sender , reciever , message) VALUES (? , ? ,?)",
                    (sender , receiver , message)
                )
                conn.commit()
                return True
            except sqlite3.IntegrityError :
                False
    
    def history_chat(self , user , other_user):
        with sqlite3.connect("messages.db") as conn :
            try :
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT sender, message, timestamp FROM messages WHERE (sender = ? AND receiver = ?) OR (sender = ? AND receiver = ?) ORDER BY timestamp",
                    (user, other_user, other_user, user)
                )
                x = cursor.fetchall()

                # Combine all messages
                all_messages = []
                for sender , message in x:
                    all_messages.append(f"{sender}: {message}")
                    
                # Sort messages by timestamp if you have a timestamp column
                # Or keep them in the order they were retrieved
                
                # Join all messages with newlines
                history = "\n".join(all_messages)
                
                return history                


                
            except sqlite3.IntegrityError :
                False
