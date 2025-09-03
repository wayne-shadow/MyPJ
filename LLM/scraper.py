import requests
from bs4 import BeautifulSoup
from ee import insert_ettoday, drop_and_create_db, show_news, drop_and_create_table


def ex():
    # URL 設定為您提供的工安網站頁面
    url = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0060014"

    # 發送 HTTP GET 請求
    response = requests.get(url)

    # 確保請求成功
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')

        # 根據 <div class="row"> 來解析
        rows = soup.find_all('div', class_='row')

        data1 = []  # 儲存每條法規標題
        data2 = []  # 儲存每條法規條文內容
        data3 = []  # 儲存每條法規 URL
        data4 = []  # 儲存每條法規附加內容

        for row in rows:
            # 嘗試提取法規標題，並確保它存在
            col_no = row.find('div', class_='col-no')
            if col_no:
                title_tag = col_no.find('a')
                if title_tag:
                    title = title_tag.get_text(strip=True)
                    article_url = "https://law.moj.gov.tw" + title_tag['href']  # 拼接 URL
                    data1.append(title)
                    data3.append(article_url)
                else:
                    # 如果沒找到 <a> 標籤，跳過此條記錄
                    continue

            # 提取法規內容（必定有 line-0000 show-number）
            content_tags = row.find_all('div', class_='line-0000 show-number')  # 提取所有條文
            content_text = ' '.join([content.get_text(strip=True) for content in content_tags])

            # 如果有 line-0004，則附加內容
            content_tags_2 = row.find_all('div', class_='line-0004')  # 提取所有附加條文
            if content_tags_2:
                content_text += ' ' + ' '.join([content.get_text(strip=True) for content in content_tags_2])

            # 儲存最終的內容，無論是否有 line-0004，都會儲存
            data2.append(content_text)

            # 這裡假設附加內容就是某些額外的條文，可以根據需求進一步調整
            data4.append("")  # 假設附加內容為空字符串

        # 將資料傳遞到資料庫插入
        for i in range(len(data1)):
            insert_ettoday(data1[i], data3[i], data2[i], data4[i])


if __name__ == "__main__":
    print("Starting web scraper...")
    drop_and_create_db()  # 創建資料庫
    drop_and_create_table()  # 創建資料表
    ex()  # 執行爬蟲
    show_news()  # 顯示最新新聞
