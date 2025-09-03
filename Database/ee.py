import pymysql  # type: ignore

def connect_to_db():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="123456",
        db="ettoday",
        charset='utf8mb4'
    )

def create_db_if_not_exists():
    conn = pymysql.connect(
        host="localhost",
        user="root",
        password="123456"
    )
    """
    若無 ettodey 資料庫就建立
    """
    try:
        with conn.cursor() as cur:
            # 只在資料庫不存在時才建立
            cur.execute("CREATE DATABASE IF NOT EXISTS ettoday")
        conn.commit()
    finally:
        conn.close()

def create_table_seven_if_not_exists():
    # 建立 (或確認) seven_reviews 資料表
    conn = connect_to_db()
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

def create_table_family_if_not_exists():
    conn = connect_to_db()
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

def insert_seven_review(scrape_time, post_url, post_content, post_time, likes, event_dates):
    """
    將單筆評論插入 playstore_reviews 表
    """
    conn = connect_to_db()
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

def insert_family_review(scrape_time, post_url, post_content, post_time, likes, event_dates):
    """
    將單筆評論插入 playstore_reviews 表
    """
    conn = connect_to_db()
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

