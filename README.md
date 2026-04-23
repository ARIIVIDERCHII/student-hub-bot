# 🎓 HAL Tokyo Student Hub - LINE Bot
*Personal Assistant Bot for Students in Tokyo*

A comprehensive personal assistant LINE bot designed to streamline daily student life in Tokyo. It provides real-time academic schedules, weather forecasts, and transit delay alerts directly in the messenger.

## 🇬🇧 English

### 🌟 Features
* **📅 Dynamic Schedule Management:** Fetches the daily class schedule (Subject, Room, Teacher) from a local SQLite database based on the current day or user input.
* **⏰ Proactive Morning Push Notifications:** Uses an automated scheduler to send a daily morning briefing at 08:00 AM (JST), including the day's schedule, weather, and transit status to help maintain 100% attendance.
* **🚇 Real-time Tokyo Transit Status:** Scrapes Yahoo Transit Japan to provide live updates on delays or suspensions for major train lines (Yamanote, Marunouchi, Ginza, etc.).
* **🌦 Localized Weather Forecasts:** Integrates with the OpenWeather API to deliver current temperature and conditions for Tokyo.
* **📱 Interactive UI:** Utilizes LINE's Flex Messages and Quick Replies for a seamless, button-driven user experience without the need to type commands.

### 🛠 Tech Stack
* **Backend:** Python 3, Flask
* **Database:** SQLite3
* **APIs:** LINE Messaging API, OpenWeather API
* **Tools:** `BeautifulSoup4` (Web Scraping), `APScheduler` (Cron jobs), `python-dotenv` (Environment variables)

---

## 🇯🇵 日本語

東京での学生生活をサポートするために開発された、パーソナルアシスタントLINEボットです。時間割の確認、天気予報、そして電車の運行情報をLINE上でリアルタイムに提供します。

### 🌟 主な機能
* **📅 時間割管理:** SQLiteデータベースと連携し、指定した曜日や「今日」の授業スケジュール（科目、教室、担当教員）を瞬時に返信します。
* **⏰ モーニングPush通知:** 毎朝8:00 (JST) に、その日のスケジュール、天気、利用路線の遅延情報を自動でPush送信。無遅刻無欠席（出席率100%）をサポートします。
* **🚇 リアルタイム運行情報:** Yahoo!路線情報をスクレイピングし、関東の主要路線（山手線、丸ノ内線など）の遅延・運転見合わせ情報をリアルタイムで取得します。
* **🌦 天気予報:** OpenWeather APIを利用し、東京の現在の気温と天候状況をお知らせします。
* **📱 インタラクティブUI:** LINEの「Flex Message」や「Quick Reply」を活用し、テキスト入力なしで直感的に操作できるボタンUIを実装しています。

### 🛠 使用技術
* **バックエンド:** Python 3, Flask
* **データベース:** SQLite3
* **外部API:** LINE Messaging API, OpenWeather API
* **ライブラリ:** `BeautifulSoup4` (スクレイピング), `APScheduler` (定期実行), `python-dotenv` (環境変数管理)

---

## 🚀 Setup & Installation (開発環境の構築)

**1. Clone the repository:**
```bash
git clone [https://github.com/YourUsername/hal-student-hub-bot.git](https://github.com/YourUsername/hal-student-hub-bot.git)
cd hal-student-hub-bot
```

**2. Install dependencies:**
```bash
pip install flask line-bot-sdk requests beautifulsoup4 apscheduler python-dotenv
```

**3. Configure Environment Variables:**
Create a `.env` file in the root directory and add your secret keys:
```env
LINE_TOKEN=your_line_channel_access_token
LINE_SECRET=your_line_channel_secret
WEATHER_API_KEY=your_openweather_api_key
USER_ID=your_line_user_id
```

**4. Setup the database:**
Run the initialization script to create the `schedule.db` database.
```bash
python setup_db.py
```

**5. Run the server:**
```bash
python server.py
```