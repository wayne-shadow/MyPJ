import pymysql # type: ignore
def connect_to_db():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="123456",
        db="ettoday"
    )

def drop_and_create_db():
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="123456"
    )
    cur = conn.cursor()

    cur.execute("DROP DATABASE IF EXISTS ettoday")
    cur.execute("CREATE DATABASE ettoday")
    conn.commit()
    conn.close()

def drop_and_create_table():
    conn = connect_to_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS news (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255),
            content VARCHAR(255)
        )
    """)
    conn.commit()

def insert_ettoday(data):
    connection = connect_to_db()
    cursor = connection.cursor()

    # 插入資料（title 和 date）
    cursor.executemany('''INSERT INTO news (title, content) 
                          VALUES (%s, %s)''', data)
    
    connection.commit()
    connection.close()

def show_news():
    try:
        conn = connect_to_db()
        cur = conn.cursor()

        # 查詢資料庫，選擇 title 和 content
        cur.execute("SELECT title, content FROM news")
        results = cur.fetchall()

        # 確保每條記錄都有兩個字段：title 和 content
        for row in results:
            if len(row) >= 2:  # 檢查每條記錄有足夠的欄位
                print(f"Title: {row[0]}")  # 訪問第一列（title）
                print(f"Content: {row[1]}")  # 訪問第二列（content）
                print("---")
            else:
                print("Error: Row doesn't contain enough data")
                print("---")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()