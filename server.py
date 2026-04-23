import os
from dotenv import load_dotenv

# Загружаем ключи из скрытого файла .env
load_dotenv()
import sqlite3
import requests
import random
from datetime import datetime
from bs4 import BeautifulSoup
from flask import Flask, request, abort
from linebot import LineBotApi, WebhookHandler
from linebot.exceptions import InvalidSignatureError
from linebot.models import (
    MessageEvent, TextMessage, TextSendMessage, FlexSendMessage,
    QuickReply, QuickReplyButton, MessageAction
)
from apscheduler.schedulers.background import BackgroundScheduler

app = Flask(__name__)

# ==========================================
# 1. НАСТРОЙКИ (ВСТАВЬ СВОИ ДАННЫЕ)
# ==========================================
# ==========================================
# 1. НАСТРОЙКИ (Ключи берутся из .env)
# ==========================================
LINE_TOKEN = os.getenv('LINE_TOKEN')
LINE_SECRET = os.getenv('LINE_SECRET')
WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')
USER_ID = os.getenv('USER_ID')

line_bot_api = LineBotApi(LINE_TOKEN)
handler = WebhookHandler(LINE_SECRET)

# ==========================================
# 2. ДАННЫЕ МЕТРО
# ==========================================
TOKYO_METRO_DATA = {
    "山手線": ["新宿駅", "渋谷駅", "東京駅", "池袋駅", "品川駅"],
    "丸ノ内線": ["新宿駅", "東京駅", "銀座駅", "中野坂上駅"],
    "大江戸線": ["新宿西口駅", "六本木駅", "都庁前駅", "練馬駅"],
    "銀座線": ["渋谷駅", "銀座駅", "表参道駅", "浅草駅"],
    "中央線": ["新宿駅", "中野駅", "立川駅", "八王子駅"]
}
ALL_STATIONS = [s for stations in TOKYO_METRO_DATA.values() for s in stations]

# ==========================================
# 3. ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ==========================================
def get_weather():
    city = "Tokyo"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric&lang=ja"
    try:
        res = requests.get(url).json()
        temp = res['main']['temp']
        desc = res['weather'][0]['description']
        return f"📍 東京の天気\n🌡 気温: {temp}°C\n☁️ 状況: {desc}"
    except:
        return "天気情報の取得に失敗しました。"

def check_line_delay(target_line):
    try:
        url = "https://transit.yahoo.co.jp/diainfo/area/4"
        res = requests.get(url)
        res.encoding = res.apparent_encoding 
        soup = BeautifulSoup(res.text, 'html.parser')
        for tr in soup.find_all('tr'):
            text = tr.text
            if ('遅延' in text or '見合わせ' in text) and target_line in text:
                return f"⚠️ 【{target_line}】現在、遅延またはトラブルが発生しています。"
        return f"✅ 【{target_line}】現在、平常運転です。"
    except:
        return "運行情報の取得に失敗しました。"

def get_menu_flex():
    return {
      "type": "bubble",
      "hero": {
        "type": "image",
        "url": "https://i.postimg.cc/ZRQf0mYB/5fdf585f-e5ef-4236-9d42-eb5c769eb2aa.jpg",
        "size": "full", "aspectRatio": "20:13", "aspectMode": "cover"
      },
      "body": {
        "type": "box", "layout": "vertical", "contents": [
          {"type": "text", "text": "HAL Tokyo Hub", "weight": "bold", "size": "xl"},
          {"type": "text", "text": "パーソナルアシスタント", "size": "sm", "color": "#aaaaaa"}
        ]
      },
      "footer": {
        "type": "box", "layout": "vertical", "spacing": "sm", "contents": [
          {
            "type": "button", 
            "style": "primary", 
            "color": "#1DB954", 
            "height": "sm", 
            "action": {"type": "message", "label": "📅 スケジュール", "text": "スケジュール"}
          },
          {
            "type": "button", 
            "style": "primary", 
            "color": "#00A4CD", 
            "height": "sm", 
            "action": {"type": "message", "label": "🌦 天気予報", "text": "天気"}
          },
          {
            "type": "button", 
            "style": "primary", 
            "color": "#E60012", 
            "height": "sm", 
            "action": {"type": "message", "label": "🚇 路線情報", "text": "路線"}
          }
        ]
      }
    }
# Функция форматирования расписания из БД
def get_schedule_reply(target_day_en, display_name):
    try:
        conn = sqlite3.connect('schedule.db')
        cursor = conn.cursor()
        cursor.execute('SELECT period, subject_code, room, teacher FROM schedule WHERE day_of_week = ? ORDER BY period ASC', (target_day_en,))
        rows = cursor.fetchall()
        conn.close()
        
        if not rows:
            return f"✅ {display_name} は授業がありません。休みです！"
            
        reply = f"📅 {display_name} のスケジュール:\n\n"
        for row in rows:
            period, subject, room, teacher = row
            teacher_name = teacher if teacher else "自習"
            reply += f"📍 {period}限目: {subject}\n👨‍🏫 担当: {teacher_name}\n🚪 教室: {room}\n----------\n"
        return reply
    except:
        return "データベースエラー（schedule.db）が発生しました。"

# ==========================================
# 4. УТРЕННИЙ PUSH (8:00)
# ==========================================
def send_morning_push():
    target_day = datetime.now().strftime('%A')
    if target_day in ['Saturday', 'Sunday']: return

    try:
        conn = sqlite3.connect('schedule.db')
        cursor = conn.cursor()
        cursor.execute('SELECT period, subject_code, room, teacher FROM schedule WHERE day_of_week = ? ORDER BY period ASC', (target_day,))
        rows = cursor.fetchall()
        conn.close()

        if rows:
            msg = f"おはようございます！目標の出席率100%を目指して頑張りましょう！🔥\n\n📅 本日の予定:\n\n"
            for row in rows:
                period, subject, room, teacher = row
                teacher_name = teacher if teacher else "自習"
                msg += f"📍 {period}限目: {subject}\n👨‍🏫 担当: {teacher_name}\n🚪 教室: {room}\n----------\n"
            msg += f"\n{get_weather()}"
            line_bot_api.push_message(USER_ID, TextSendMessage(text=msg))
    except Exception as e:
        print(f"Push Error: {e}")

scheduler = BackgroundScheduler(timezone="Asia/Tokyo")
scheduler.add_job(send_morning_push, 'cron', day_of_week='mon-fri', hour=8, minute=0)
scheduler.start()

# ==========================================
# 5. ОБРАБОТКА WEBHOOK
# ==========================================
@app.route("/callback", methods=['POST'])
def callback():
    signature = request.headers['X-Line-Signature']
    body = request.get_data(as_text=True)
    try: handler.handle(body, signature)
    except InvalidSignatureError: abort(400)
    return 'OK'

@handler.add(MessageEvent, message=TextMessage)
def handle_message(event):
    user_text = event.message.text.strip()

    # 1. МЕНЮ
    if user_text.lower() in ["menu", "start", "メニュー", "開始"]:
        line_bot_api.reply_message(event.reply_token, FlexSendMessage(alt_text="Menu", contents=get_menu_flex()))

    # 2. ПОГОДА
    elif user_text == "天気":
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=get_weather()))

    # 3. РАСПИСАНИЕ: ВЫБОР ДНЯ
    elif user_text == "スケジュール":
        buttons = [
            QuickReplyButton(action=MessageAction(label="今日", text="今日")),
            QuickReplyButton(action=MessageAction(label="月曜日", text="月曜日")),
            QuickReplyButton(action=MessageAction(label="火曜日", text="火曜日")),
            QuickReplyButton(action=MessageAction(label="水曜日", text="水曜日")),
            QuickReplyButton(action=MessageAction(label="木曜日", text="木曜日")),
            QuickReplyButton(action=MessageAction(label="金曜日", text="金曜日"))
        ]
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text="いつのスケジュールを確認しますか？👇", quick_reply=QuickReply(items=buttons)))

    # 4. РАСПИСАНИЕ: ВЫДАЧА ДАННЫХ
    elif user_text in ["今日", "today", "月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "monday", "tuesday", "wednesday", "thursday", "friday"]:
        days_map = {
            '月曜日': 'Monday', 'monday': 'Monday',
            '火曜日': 'Tuesday', 'tuesday': 'Tuesday',
            '水曜日': 'Wednesday', 'wednesday': 'Wednesday',
            '木曜日': 'Thursday', 'thursday': 'Thursday',
            '金曜日': 'Friday', 'friday': 'Friday'
        }
        
        if user_text in ["今日", "today"]:
            target_day_en = datetime.now().strftime('%A')
            display_name = "今日"
        else:
            target_day_en = days_map[user_text.lower()]
            display_name = user_text
            
        reply = get_schedule_reply(target_day_en, display_name)
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=reply))

    # 5. МЕТРО: ВЫБОР ЛИНИИ
    elif user_text == "路線":
        buttons = [QuickReplyButton(action=MessageAction(label=line, text=line)) for line in TOKYO_METRO_DATA.keys()]
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text="路線を選択してください👇", quick_reply=QuickReply(items=buttons)))

    # 6. МЕТРО: СТАТУС + ВЫБОР СТАНЦИИ
    elif user_text in TOKYO_METRO_DATA.keys():
        status = check_line_delay(user_text)
        stations = TOKYO_METRO_DATA[user_text]
        buttons = [QuickReplyButton(action=MessageAction(label=s, text=s)) for s in stations]
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=f"{status}\n\n駅を選択して到着時間を確認します👇", quick_reply=QuickReply(items=buttons)))

    # 7. МЕТРО: ПРИБЫТИЕ
    elif user_text in ALL_STATIONS:
        time = random.choice([2, 4, 7, 10])
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text=f"🚇 {user_text}\n次の電車は約 {time} 分後に到着します。"))

    else:
        line_bot_api.reply_message(event.reply_token, TextSendMessage(text="「メニュー」と入力してください。"))

if __name__ == "__main__":
    app.run(port=8080)