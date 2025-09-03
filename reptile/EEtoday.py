from selenium.webdriver.chrome.service import Service # type: ignore
from shutil import which

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import requests
from bs4 import BeautifulSoup # type: ignore
from ee import insert_ettoday, drop_and_create_db, show_news, drop_and_create_table
 

def ex():
    url = "https://travel.ettoday.net/category/%E5%8F%B0%E5%8C%97/"

    response = requests.get(url)

    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')

        a_tags = soup.find_all('div',class_='box_0 clearfix')

    data1 = []

    for obj in a_tags:
    # 尋找每個 a 標籤
        list_child = obj.findChildren("h3")
        for h3_tag in list_child:
        # 查找每個 h3 標籤內的 <a> 標籤
            aa_tag = h3_tag.findChild("a")
            if aa_tag:
                tt = aa_tag.get_text(strip=True)  # 提取 <a> 標籤中的純文本
                data1.append(tt)

#print(data1)


    data2 =[]
    for obj in a_tags:
    # 尋找所有 p tag
        list_child = obj.findChildren("p")

    # 過濾時間
        for bb_tag in list_child:
            if bb_tag:
                tt = bb_tag.get_text(strip=True)
                data2.append(tt)

    date = list(zip(data1,data2))
    insert_ettoday(date)

if __name__ == "__main__":
    print("Starting web scraper...")
    drop_and_create_db()
    drop_and_create_table()
    ex()
    show_news()
    
