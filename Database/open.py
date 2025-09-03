from mysql_db1 import query_reviews
from mysql_db2 import query_reviews2

def main():
    

    while True:
        print("\n📌 請選擇操作：")
        print("1️⃣ 查詢 seven_post")
        print("2️⃣ 查詢 family_post")
        print("3️⃣ 退出")

        choice = input("請輸入選項 (1/2/3): ")

        if choice in ["1", "2"]:
            table_name = "seven_post" if choice == "1" else "family_2post"
            post_time = input(f"請輸入輸入要查詢的日期(範例: YYYY年MM月DD日) ")

            # **先查詢 DB1**
            result = query_reviews(table_name, post_time)

            # **如果 DB1 無結果，改查 DB2**
            if not result:
                print(f"❌ 快取資料庫 無結果，改查 雲端備份資料庫...")
                query_reviews2( table_name, post_time)

        elif choice == "3":
            print("🚀 退出程式")
            break

        else:
            print("❌ 無效選項，請重新輸入")


if __name__ == "__main__":
    main()
