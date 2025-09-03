import pymysql  # type: ignore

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
        CREATE TABLE IF NOT EXISTS Regulations (
            ID INT AUTO_INCREMENT PRIMARY KEY,  -- 使用 AUTO_INCREMENT
            RegulationName TEXT,
            RegulationURL TEXT,
            RegulationContent TEXT,
            AdditionalContent TEXT
        )
    """)
    conn.commit()

def insert_ettoday(article_name, article_url, article_content, additional_content):
    connection = connect_to_db()
    cursor = connection.cursor()

    # 插入資料（不包含 ID 欄位）
    cursor.execute('''
            INSERT INTO Regulations (RegulationName, RegulationURL, RegulationContent, AdditionalContent)
            VALUES (%s, %s, %s, %s)
            ''', (article_name, article_url, article_content, additional_content))
    
    connection.commit()
    connection.close()

def show_news():
    try:
        conn = connect_to_db()
        cur = conn.cursor()

        # 查詢資料庫，選擇 title 和 content
        cur.execute("SELECT RegulationName, RegulationURL, RegulationContent, AdditionalContent FROM Regulations")
        results = cur.fetchall()

        # 確保每條記錄都有兩個字段：title 和 content
        for row in results:
             if len(row) >= 4:  # 確保每條記錄有足夠的欄位
                print(f"Regulation Name: {row[0]}")  # 訪問第一列（RegulationName）
                print(f"Regulation Content: {row[2]}")  # 訪問第三列（RegulationContent）
                print(f"Additional Content: {row[3]}")  # 訪問第四列（AdditionalContent）
                
                print("---")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if conn:
            conn.close()
