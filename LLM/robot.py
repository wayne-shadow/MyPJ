
from langchain_openai import OpenAI, OpenAIEmbeddings
from langchain_community.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
import pymysql
from datetime import datetime, timedelta
import random
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
import openai




# 初始化 OpenAI LLM
llm = OpenAI()

# 連接到 MySQL 資料庫（使用 ettoday 資料庫）
def fetch_laws_from_db():
    with pymysql.connect(
        host="localhost",
        user="root",
        password="123456",
        database="ettoday"  # 使用 ettoday 資料庫
    ) as conn:
        with conn.cursor() as cur:
            # 從資料庫中查詢法規資料，省略 RegulationURL
            cur.execute("SELECT RegulationName, RegulationContent, AdditionalContent FROM Regulations")
            results = cur.fetchall()
            laws = [
                {"name": row[0], "content": row[1], "additional_content": row[2]} 
                for row in results
            ]
            return laws

# 使用 RecursiveCharacterTextSplitter 對文本進行分割
def split_texts_from_laws(laws):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=100,  # 每個段落的字符數
        chunk_overlap=20,  # 段落之間的重疊字符數
    )

    split_texts = []
    for law in laws:
        doc_content = law["content"]
        split_texts.extend([Document(page_content=text) for text in text_splitter.split_text(doc_content)])
    
    return split_texts

# 計算 Embeddings
def generate_embeddings(split_texts):
    embeddings_model = OpenAIEmbeddings()
    embeddings = embeddings_model.embed_documents([text.page_content for text in split_texts])
    return embeddings

# 使用分割後的文本與嵌入創建 Chroma 資料庫
def create_chroma_db(split_texts):
    embeddings_model = OpenAIEmbeddings()
    return Chroma.from_documents(split_texts, embeddings_model)

# 建立 ImageManager 類別來管理影像資料
class ImageManager:
    def __init__(self, db):
        self.images = {}
        self.db = db  # 向量資料庫，用於查詢法規

    def add_image(self, file_name, event_type):
        """新增影像，並記錄儲存時間及事件類型，並打印新增影像的資訊"""
        timestamp = (datetime.now() - timedelta(hours=random.randint(0, 48))).isoformat()
        self.images[file_name] = {
            "timestamp": timestamp,
            "event_type": event_type
        }
        print(f"新增影像: {file_name}, 儲存時間: {timestamp}, 事件類型: {event_type}")

    def display_all_images(self):
        """顯示所有影像的資訊"""
        print("所有影像資訊:")
        for image_name, details in self.images.items():
            print(f"影像名稱: {image_name}, 儲存時間: {details['timestamp']}, 事件類型: {details['event_type']}")

    def query_event(self, event_type):
        """根據事件類型查詢相關條文內容與條號(article number)"""
        query = f"事件類型: {event_type}"
        print(f"查詢事件: {query}")

        # 使用 Chroma 向量資料庫進行相似性檢索
        results = self.db.similarity_search(query)

        # 輸出相關的文本資訊與條文號碼
        print("相關的文本資訊與條號(article number):")
        for result in results:
            print(result.page_content)  # 根據結果的具體結構調整輸出

            # 查詢該條文號碼在資料庫中的完整資訊
            self.query_article_number(result.page_content)

    def query_article_number(self, content):
        """根據文本內容查詢對應的條文號(article number)"""
        with pymysql.connect(
            host="localhost",
            user="root",
            password="123456",
            database="ettoday"  # 使用 ettoday 資料庫
        ) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT RegulationName FROM Regulations WHERE RegulationContent LIKE %s", ('%' + content + '%',))
                result = cur.fetchone()
                if result:
                    article_number = result[0]
                    print(f"違反條號: {article_number}")
                else:
                    print("未找到對應的條號(article number)")

# 初始化法規數據與向量資料庫
laws = fetch_laws_from_db()
split_texts = split_texts_from_laws(laws)
chroma_db = create_chroma_db(split_texts)

# 初始化 ImageManager
manager = ImageManager(chroma_db)

# 新增影像資料
manager.add_image("image1.jpg", "未戴安全帽")
manager.add_image("image2.jpg", "高空作業未繫安全帶")
manager.add_image("image3.jpg", "砂、石等之堆積在出入口")

# 查詢影像事件
manager.query_event("未戴安全帽")
manager.query_event("高空作業未繫安全帶")
manager.query_event("砂、石等之堆積.llms")