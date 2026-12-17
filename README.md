import requests
from bs4 import BeautifulSoup
from datetime import datetime

# ==================== 已幫你填好設定 ====================
TELEGRAM_BOT_TOKEN = "9076725665:AAGSmEnsm_cx0QCmz6DuJA3SjbXvcpVws2Y"
TELEGRAM_CHAT_ID = "8994953925"

# 地點設定（預設為新北市板橋區，可依需求修改經緯度）
LOCATION_NAME = "新北市板橋區"
LATITUDE = 25.0143
LONGITUDE = 121.4637

# 降雨機率門檻（超過 60% 才提醒帶傘）
RAIN_THRESHOLD = 60
# ==========================================================


def send_telegram_message(message: str) -> None:
    """透過 Telegram Bot 傳送訊息"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML",
    }
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        print("Telegram 通知傳送成功！")
    except Exception as e:
        print(f"Telegram 通知傳送失敗：{e}")


def check_rain_probability() -> str | None:
    """透過 Open-Meteo API 取得今日最高降雨機率，超過門檻則回傳提醒文字"""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "daily": "precipitation_probability_max",
        "timezone": "Asia/Taipei",
        "forecast_days": 1,
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        max_rain_prob = data["daily"]["precipitation_probability_max"][0]
        print(f"{LOCATION_NAME} 今日最高降雨機率：{max_rain_prob}%")

        if max_rain_prob is not None and max_rain_prob > RAIN_THRESHOLD:
            return (
                f"☔ <b>【帶傘提醒】</b>\n"
                f"地點：{LOCATION_NAME}\n"
                f"今日最高降雨機率達 <b>{max_rain_prob}%</b>（超過 {RAIN_THRESHOLD}%）。\n"
                f"出門記得帶傘喔！"
            )
        return None
    except Exception as e:
        print(f"取得天氣資料失敗：{e}")
        return None


def check_work_school_suspension() -> str | None:
    """查詢行政院人事行政總處停班停課公告"""
    url = "https://www.dgpa.gov.tw/typh/daily/nds.html"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.encoding = "utf-8"
        soup = BeautifulSoup(response.text, "html.parser")

        alerts = []
        for row in soup.find_all("tr"):
            cols = [col.get_text(strip=True) for col in row.find_all("td")]
            if len(cols) >= 2:
                city = cols[0]
                status = cols[1]
                if "停止上班" in status or "停止上課" in status:
                    alerts.append(f"• <b>{city}</b>：{status}")

        if alerts:
            msg = "⚠️ <b>【停班停課通知】</b>\n" + "\n".join(alerts)
            msg += f"\n\n<a href='{url}'>查看人事行政總處公告</a>"
            return msg

        print("目前無停班停課訊息。")
        return None
    except Exception as e:
        print(f"取得停班停課資料失敗：{e}")
        return None


def main() -> None:
    print(f"=== 執行時間：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===")
    messages = []

    rain_msg = check_rain_probability()
    if rain_msg:
        messages.append(rain_msg)

    suspension_msg = check_work_school_suspension()
    if suspension_msg:
        messages.append(suspension_msg)

    if messages:
        final_message = "\n\n━━━━━━━━━━━━━━\n\n".join(messages)
        send_telegram_message(final_message)
    else:
        print("目前沒有需要發送的通知。")


if __name__ == "__main__":
    main()
