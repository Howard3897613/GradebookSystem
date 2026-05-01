import sqlite3

def init_db():
    conn = sqlite3.connect('grades_system.db')
    c = conn.cursor()
    
    # Create Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  role TEXT NOT NULL)''')
    
    # Create Grades table
    c.execute('''CREATE TABLE IF NOT EXISTS grades
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT NOT NULL,
                  subject TEXT NOT NULL,
                  score INTEGER NOT NULL,
                  FOREIGN KEY(username) REFERENCES users(username))''')
    
    # Insert test data
    try:
        c.execute("INSERT INTO users (username, password, role) VALUES ('teacher1', 'password123', 'teacher')")
        c.execute("INSERT INTO users (username, password, role) VALUES ('student1', 'password123', 'student')")
        
        c.execute("INSERT INTO grades (username, subject, score) VALUES ('student1', 'Math', 90)")
        c.execute("INSERT INTO grades (username, subject, score) VALUES ('student1', 'English', 85)")
        print("資料庫初始化成功，已匯入測試資料。")
    except sqlite3.IntegrityError:
        print("測試資料已存在。")
        
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
