import re
import ee  # 匯入 ee.py (資料庫管理)
import mysql_db1
import mysql_db2
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
from datetime import datetime

# **初始化 MySQL 資料庫**
ee.create_db_if_not_exists()
ee.create_table_family_if_not_exists()

mysql_db1.create_db_if_not_exists1()
mysql_db1.create_table_family_if_not_exists()

mysql_db2.create_db_if_not_exists2()
mysql_db2.create_table_family_if_not_exists2()

mysql_db1.create_auto_delete_event()

print("✅ 資料庫、表格、MySQL Event 初始化完成")
# **Selenium 設定**
chrome_options = Options()
chrome_options.add_argument("--headless")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

# **登入 IG**
IG_USERNAME = "IG帳號"
IG_PASSWORD = "IG密碼"

driver.get("https://www.instagram.com/accounts/login/")
time.sleep(5)

username_input = driver.find_element(By.NAME, "username")
password_input = driver.find_element(By.NAME, "password")

username_input.send_keys(IG_USERNAME)
password_input.send_keys(IG_PASSWORD)
password_input.send_keys(Keys.RETURN)

time.sleep(10)

if "accounts/login" in driver.current_url:
    print("❌ 登入失敗")
    driver.quit()
    exit()

print("✅ 登入成功！")

# **進入 IG family 官方帳號**
driver.get("https://www.instagram.com/familymart_tw/")
time.sleep(5)

# **滾動頁面直到載入 210 篇貼文**
max_scrolls = 100
scroll_count = 0
post_links = set()

while len(post_links) < 210 and scroll_count < max_scrolls:
    driver.execute_script("window.scrollBy(0, 3500);")
    time.sleep(2)

    soup = BeautifulSoup(driver.page_source, "html.parser")
    new_links = {a["href"] for a in soup.find_all("a", href=True) if "/p/" in a["href"]}
    post_links.update(new_links)

    scroll_count += 1

    if scroll_count % 30 == 0:
        print(f"⏳ 已滾動 {scroll_count} 次，休息 5 秒...")
        time.sleep(5)

print(f"📢 已載入 {len(post_links)} 篇貼文，開始篩選 2024 年的貼文")

# **正則表達式來擷取活動時間**
event_pattern = re.compile(r"([\d]{1,2}/[\d]{1,2}[-~至, ]+(?:[\d]{1,2}/[\d]{1,2}|明年[\d]{1,2}/[\d]{1,2}))")

# **篩選 2024 年的貼文**
found_posts = []
checked_count = 0
required_posts = 10

for link in post_links:
    if len(found_posts) >= required_posts:
        break

    post_url = "https://www.instagram.com" + link
    driver.get(post_url)
    time.sleep(2)

    post_soup = BeautifulSoup(driver.page_source, "html.parser")

    # **貼文時間**
    time_element = post_soup.find("time")
    post_time = time_element["title"] if time_element and "title" in time_element.attrs else "❌ 無法取得貼文時間"

    # **只處理 2024 年的貼文**
    if "2024年" not in post_time:
        continue  # **跳過非 2024 年的貼文**

    found_posts.append(post_url)
    print(f"✅ 已找到第 {len(found_posts)} 篇 2024 年的貼文: {post_url}")

    # **貼文內容**
    caption_element = post_soup.find("h1", {"class": "_ap3a _aaco _aacu _aacx _aad7 _aade"})
    caption_text = caption_element.text.strip() if caption_element else "❌ 無法取得貼文內容"

    # **按讚數**
    like_element = post_soup.find("span", {"class": "html-span xdj266r x11i5rnm xat24cr x1mh8g0r xexx8yu x4uap5 x18d9i69 xkhd6sd x1hl2dhg x16tdsg8 x1vvkbs"})
    like_count = like_element.text if like_element else "❌ 無法取得按讚數"

    # **活動時間**
    events = []
    if caption_element:
        text_parts = " ".join([t.strip() for t in caption_element.stripped_strings if t.strip()])
        events = event_pattern.findall(text_parts)

    if not events:
        title_element = post_soup.find("title")
        if title_element:
            title_text = title_element.text.strip()
            events = event_pattern.findall(title_text)

    if not events:
        meta_og_title = post_soup.find("meta", property="og:title")
        if meta_og_title and "content" in meta_og_title.attrs:
            meta_text = meta_og_title["content"]
            events = event_pattern.findall(meta_text)

    # **將「明年01/07」轉換為「2025/01/07」**
    current_year = datetime.now().year
    formatted_events = [event.replace("明年", str(current_year + 1)) for event in events]
    event_dates = ", ".join(formatted_events) if formatted_events else "❌ 此為商品廣告"

    # **爬取時間**
    scrape_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # **存入 MySQL**
    try:
        ee.insert_family_review(scrape_time, post_url, caption_text, post_time, like_count, event_dates)
        mysql_db1.insert_family_review1(scrape_time, post_url, caption_text, post_time, like_count, event_dates)
        mysql_db2.insert_family_review2(scrape_time, post_url, caption_text, post_time, like_count, event_dates)
        print(f"✅ 已存入: {post_url} 到三個資料庫")
    except Exception as e:
        print(f"❌ 存入失敗: {post_url}，錯誤訊息: {e}")

# **關閉瀏覽器**
driver.quit()

print(f"🎉 爬取完成，共存入 {len(found_posts)} 篇 2024 年的貼文")
