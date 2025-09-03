import openai

from dotenv import load_dotenv
load_dotenv()

class ChatBot:
    def __init__(self, model="gpt-4"):
        """
        初始化聊天機器人
        """
        self.model = model
        self.messages = [
            {"role": "system", "content": """
             你是一個餐廳的智能點餐機器人。
             請記住顧客點的餐點，並在適當時機提供個人化推薦。
             保持友善且專業的態度。
             在對話結束時，請總結這次對話中顧客點的所有餐點，並且幽默地評論一下顧客的選擇。
             """
            }
        ]
        self.greeting()

    def greeting(self):
        """
        顯示歡迎詞
        """
        print("Bot: 您好！歡迎光臨我們的餐廳。請問需要點什麼呢？")

    def get_user_input(self):
        """
        獲取使用者輸入
        """
        return input("You: ")

    def append_message(self, role, content):
        """
        將訊息加入歷史紀錄
        """
        self.messages.append({"role": role, "content": content})

    def call_openai_api(self, user_message=None):
        """
        呼叫 OpenAI API 獲取回應
        """
        try:
            if user_message:
                self.append_message("user", user_message)
            
            response = openai.chat.completions.create(
                model=self.model,
                messages=self.messages,
                max_tokens=150,
                temperature=0.7
            )
            bot_response = response.choices[0].message.content
            self.append_message("assistant", bot_response)
            return bot_response
        except Exception as e:
            return f"發生錯誤: {str(e)}"

    def summarize_order(self):
        """
        總結點單內容
        """
        summary_prompt = """
        請總結這次對話中顧客點的所有餐點，並且用輕鬆幽默的語氣評論一下顧客的選擇。
        記得要提到具體的餐點名稱。
        如果沒有點任何餐點，請說明這點。
        """
        self.append_message("user", summary_prompt)
        try:
            response = openai.chat.completions.create(
                model=self.model,
                messages=self.messages,
                max_tokens=200,
                temperature=0.7
            )
            summary = response.choices[0].message.content
            return summary
        except Exception as e:
            return f"總結時發生錯誤: {str(e)}"

    def run(self):
        """
        開始對話
        """
        while True:
            user_input = self.get_user_input()
            if user_input.lower() == "bye":
                # 結束對話時總結
                summary = self.summarize_order()
                print(f"Bot: {summary}")
                print("Bot: 期待您的下次光臨，再見！")
                break

            bot_response = self.call_openai_api(user_input)
            print(f"Bot: {bot_response}")

if __name__ == "__main__":
    chatbot = ChatBot()
    chatbot.run()