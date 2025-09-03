import pymysql  # type: ignore
from datetime import datetime, timedelta

def connect_to_db1():
    return pymysql.connect(
        host="34.80.249.50",
        user="root",
        password="123456",
        db="store",
        charset='utf8mb4'
    )

def create_db_if_not_exists1():
    conn = pymysql.connect(
        host="34.80.249.50",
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

def create_table_seven_if_not_exists():
    conn = connect_to_db1()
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
                    event_dates TEXT,
                    expire_time DATETIME NOT NULL  -- 新增過期時間欄位
                ) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
        conn.commit()
    finally:
        conn.close()

def create_table_family_if_not_exists():
    conn = connect_to_db1()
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
                    event_dates TEXT,
                    expire_time DATETIME NOT NULL  -- 新增過期時間欄位
                ) DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
            """)
        conn.commit()
    finally:
        conn.close()




def insert_seven_review1(scrape_time, post_url, post_content, post_time, likes, event_dates):
    """
    將單筆評論插入 seven_post 表，並設定 12 小時後過期
    """
    conn = connect_to_db1()
    try:
        with conn.cursor() as cur:
            expire_time = datetime.now() + timedelta(hours=12)  # 設定 12 小時後過期
            sql = """
                INSERT IGNORE INTO seven_post 
                    (scrape_time, post_url, post_content, post_time, likes, event_dates, expire_time)
                VALUES
                    (%s, %s, %s, %s, %s, %s, %s)
            """
            cur.execute(sql, (scrape_time, post_url, post_content, post_time, likes, event_dates, expire_time))
        conn.commit()
    finally:
        conn.close()

def insert_family_review1(scrape_time, post_url, post_content, post_time, likes, event_dates):
    """
    將單筆評論插入 family_post 表，並設定 12 小時後過期
    """
    conn = connect_to_db1()
    try:
        with conn.cursor() as cur:
            expire_time = datetime.now() + timedelta(hours=12)  # 設定 12 小時後過期
            sql = """
                INSERT IGNORE INTO family_post 
                    (scrape_time, post_url, post_content, post_time, likes, event_dates, expire_time)
                VALUES
                    (%s, %s, %s, %s, %s, %s, %s)
            """
            cur.execute(sql, (scrape_time, post_url, post_content, post_time, likes, event_dates, expire_time))
        conn.commit()
    finally:
        conn.close()


def query_reviews(table_name,post_time):
    """
    根據 post_time 查詢 seven_post 表
    """
    conn = connect_to_db1()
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



# 建立 MySQL Event，定期刪除過期資料
def create_auto_delete_event():
    """
    建立 MySQL Event，每小時自動刪除過期資料
    """
    conn = connect_to_db1()
    try:
        with conn.cursor() as cur:
            # 啟用 EVENT SCHEDULER
            

            # 刪除舊的 event（如果已存在）
            cur.execute("DROP EVENT IF EXISTS delete_expired_seven_post")
            cur.execute("DROP EVENT IF EXISTS delete_expired_family_post")

            # 建立新的 EVENT，每小時刪除過期資料
            cur.execute("""
                CREATE EVENT delete_expired_seven_post
                ON SCHEDULE EVERY 1 HOUR
                DO
                  DELETE FROM seven_post WHERE expire_time < NOW();
            """)

            cur.execute("""
                CREATE EVENT delete_expired_family_post
                ON SCHEDULE EVERY 1 HOUR
                DO
                  DELETE FROM family_post WHERE expire_time < NOW();
            """)

        conn.commit()
    finally:
        conn.close()