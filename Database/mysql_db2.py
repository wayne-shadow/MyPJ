import pymysql  # type: ignore

def connect_to_db2():
    return pymysql.connect(
        host="35.201.196.160",
        user="root",
        password="123456",
        db="store",
        charset='utf8mb4'
    )

def create_db_if_not_exists2():
    conn = pymysql.connect(
        host="35.201.196.160",
        user="root",
        password="123456"
    )
    """
    若無 store 資料庫就建立
    """
    try:
        with conn.cursor() as cur:
            # 只在資料庫不存在時才建立
            cur.execute("CREATE DATABASE IF NOT EXISTS store")
        conn.commit()
    finally:
        conn.close()

def create_table_seven_if_not_exists2():
    # 建立 (或確認) seven_reviews 資料表
    conn = connect_to_db2()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS seven_post (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    scrape_time DATETIME NOT NULL,
                    post_url VARCHAR(255) NOT NULL UNIQUE,
                    post_content TEXT,
                    post_time VARCHAR(50),
                    likes VARCHAR(50),
                    event_dates TEXT
                ) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
        conn.commit()
    finally:
        conn.close()
    #DEFAULT CHARSET=utf8mb4  COLLATE=utf8mb4_unicode_ci; 可儲存中文或包含表情符號 (emoji) 等 4 位元組字元

def create_table_family_if_not_exists2():
    conn = connect_to_db2()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS family_post (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    scrape_time DATETIME NOT NULL,
                    post_url VARCHAR(255) NOT NULL UNIQUE,
                    post_content TEXT,
                    post_time VARCHAR(50),
                    likes VARCHAR(50),
                    event_dates TEXT
                ) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
        conn.commit()
    finally:
        conn.close()

def insert_seven_review2(scrape_time, post_url, post_content, post_time, likes, event_dates):
    """
    將單筆評論插入 playstore_reviews 表
    """
    conn = connect_to_db2()
    try:
        with conn.cursor() as cur:
            # 如果要避免重複, 這裡可用 INSERT IGNORE INTO
            sql = """
                INSERT IGNORE INTO seven_post 
                    (scrape_time, post_url, post_content, post_time, likes, event_dates)
                VALUES
                    (%s, %s, %s, %s, %s, %s)
            """
            cur.execute(sql, (scrape_time, post_url, post_content, post_time, likes, event_dates))
        conn.commit()
    finally:
        conn.close()

def insert_family_review2(scrape_time, post_url, post_content, post_time, likes, event_dates):
    """
    將單筆評論插入 playstore_reviews 表
    """
    conn = connect_to_db2()
    try:
        with conn.cursor() as cur:
            # 如果要避免重複, 這裡可用 INSERT IGNORE INTO
            sql = """
                INSERT IGNORE INTO family_post 
                    (scrape_time, post_url, post_content, post_time, likes, event_dates)
                VALUES
                    (%s, %s, %s, %s, %s, %s)
            """
            cur.execute(sql, (scrape_time, post_url, post_content, post_time, likes, event_dates))
        conn.commit()
    finally:
        conn.close()

def query_reviews2(table_name,post_time):
    """
    根據 post_time 查詢 seven_post 表
    """
    conn = connect_to_db2()
    try:
        with conn.cursor() as cur:
            sql = f"SELECT * FROM {table_name} WHERE post_time = %s"  # ✅ 正確使用 %s
            cur.execute(sql, (post_time,))  # ✅ 確保 post_time 是 tuple
            result = cur.fetchall()

        if result:
            print(f"✅ 查詢結果:")
            for row in result:
                print(row)
        else:
            print("❌ 沒有找到符合條件的資料")
        
        return result
    finally:
        conn.close()