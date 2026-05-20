import json
import requests
import time
import re

# ==========================================
# 1. BOT CONFIGURATION
# ==========================================
BOT_TOKEN = "8930918027:AAGuSw6yp354ZNiIsCHpI6dnu6NuHZ5FIZM"
TELEGRAM_CHANNEL_USERNAME = "@onlymoney0090"  

# Base URL for Telegram API
BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# ==========================================
# 2. TERABOX DOWNLOADER FUNCTION
# ==========================================
def get_terabox_download_link(terabox_url):
    """
    Terabox link se direct video download URL nikalne ka function.
    """
    try:
        # Ek common working public API ka use kar rahe hain
        api_url = f"https://terabox-downloader-five.vercel.app/api?url={terabox_url}"
        response = requests.get(api_url, timeout=15)
        
        if response.status_code == 200:
            data = response.json()
            # Alg-alag APIs alag format deti hain, ye standard format check kar raha hai
            if isinstance(data, list) and len(data) > 0:
                return data[0].get("download_link") or data[0].get("url")
            elif isinstance(data, dict):
                return data.get("download_link") or data.get("direct_link") or data.get("url")
        return None
    except Exception as e:
        print(f"Terabox API Error: {e}")
        return None

# ==========================================
# 3. CORE TELEGRAM FUNCTIONS
# ==========================================

# Message Delete Karne Ka Function
def delete_message(chat_id, message_id):
    url = f"{BASE_URL}/deleteMessage"
    body = {"chat_id": chat_id, "message_id": message_id}
    try:
        requests.post(url, json=body)
    except Exception as e:
        print(f"Delete message error: {e}")

# Channel Join Status Check Karne Ka Function
def get_channel_status(user_id):
    url = f"{BASE_URL}/getChatMember"
    params = {
        "chat_id": TELEGRAM_CHANNEL_USERNAME,
        "user_id": user_id
    }
    try:
        response = requests.get(url, params=params).json()
        print("Channel Member Status Response:", response)
        
        if response.get("ok"):
            status = response["result"]["status"]
            # member, administrator, aur creator teeno ko allow karna hai
            if status in ["member", "administrator", "creator"]:
                return "joined"
        return "not_joined"
    except Exception as e:
        print(f"Status check error: {e}")
        return "not_joined"

# Message Bhejne Ka Function
def send_message(chat_id, text, reply_markup=None, reply_to_message_id=None):
    url = f"{BASE_URL}/sendMessage"
    body = {
        "chat_id": chat_id,
        "text": text,
        "parse_mode": "HTML"
    }
    if reply_markup:
        body["reply_markup"] = reply_markup
    if reply_to_message_id:
        body["reply_to_message_id"] = reply_to_message_id
        
    try:
        response = requests.post(url, json=body)
        return response.json()
    except Exception as e:
        print(f"Send message error: {e}")
        return None

# Video Bhejne Ka Function (Asli Shaktimaan yahi hai)
def send_video(chat_id, video_url, caption=None, reply_to_message_id=None):
    url = f"{BASE_URL}/sendVideo"
    body = {
        "chat_id": chat_id,
        "video": video_url,
        "caption": caption,
        "parse_mode": "HTML"
    }
    if reply_to_message_id:
        body["reply_to_message_id"] = reply_to_message_id
        
    try:
        response = requests.post(url, json=body)
        return response.json()
    except Exception as e:
        print(f"Send video error: {e}")
        return None

# ==========================================
# 4. HANDLERS (Logic Processing)
# ==========================================

def handle_message(message):
    text = message.get("text")
    chat_id = message["chat"]["id"]
    user_id = message["from"]["id"]
    message_id = message["message_id"]

    if not text:
        return

    # /start command handle karne ke liye
    if text.startswith("/start"):
        status = get_channel_status(user_id)
        
        if status == "not_joined":
            inline_keyboard = {
                "inline_keyboard": [
                    [{"text": "📢 Join Channel", "url": f"https://t.me/{TELEGRAM_CHANNEL_USERNAME.replace('@', '')}"}],
                    [{"text": "🔄 Check Again", "callback_data": "check_join"}]
                ]
            }
            send_message(chat_id, "<b>Bhai, pehle hamara channel join karo tabhi bot chalega!</b>", reply_markup=inline_keyboard)
        else:
            send_message(chat_id, "<b>Welcome! Ab tum bot use kar sakte ho. Apna Terabox link bhejo.</b>")
            
    # Terabox link handle karne ke liye
    elif "terabox" in text or "nephobox" in text or "teraboxapp" in text or "4shared" in text:
        status = get_channel_status(user_id)
        
        if status == "not_joined":
            inline_keyboard = {
                "inline_keyboard": [
                    [{"text": "📢 Join Channel", "url": f"https://t.me/{TELEGRAM_CHANNEL_USERNAME.replace('@', '')}"}],
                    [{"text": "🔄 Check Again", "callback_data": "check_join"}]
                ]
            }
            send_message(chat_id, "<b>Bhai, pehle channel join karo! Uske baad hi link convert hoga.</b>", reply_markup=inline_keyboard)
            return

        # User ko batane ke liye ki kaam chalu hai
        status_msg = send_message(chat_id, "<b>🔄 Tera link mil gaya hai, video convert kar raha hu. Thoda sabar rakho...</b>", reply_to_message_id=message_id)
        
        # URL nikalna text me se (agar text me baki baten bhi likhi ho toh)
        urls = re.findall(r'(https?://[^\s]+)', text)
        if not urls:
            urls = [text]
            
        # Terabox se download link fetch karna
        video_dl_url = get_terabox_download_link(urls[0])
        
        if video_dl_url:
            # Video send karna
            success = send_video(chat_id, video_dl_url, caption="<b>Aapki Video Haazir Hai! 🔥\n\n📢 Powered By: @onlymoney0090</b>", reply_to_message_id=message_id)
            
            # Agar video direct send nahi hui (kuch link me issue ho), toh text link de do
            if not success or not success.get("ok"):
                send_message(chat_id, f"<b>⚠️ Video direct send nahi ho payi, aap is direct link se download/watch kar sakte ho:</b>\n\n<a href='{video_dl_url}'>👉 Click Here To Watch/Download</a>", reply_to_message_id=message_id)
            
            # Purana "converting..." wala status message delete karo
            if status_msg and status_msg.get("ok"):
                delete_message(chat_id, status_msg["result"]["message_id"])
        else:
            # Agar API se link nahi nikla
            if status_msg and status_msg.get("ok"):
                delete_message(chat_id, status_msg["result"]["message_id"])
            send_message(chat_id, "<b>❌ Sorry bhai! Is link se video nahi nikal payi. Link kharab hai ya API down hai. Baad me try karo!</b>", reply_to_message_id=message_id)

# Button clicks handle karne ke liye
def process_callback_query(callback_query):
    data = callback_query["data"]
    chat_id = callback_query["message"]["chat"]["id"]
    user_id = callback_query["from"]["id"]
    message_id = callback_query["message"]["message_id"]
    
    if data == "check_join":
        status = get_channel_status(user_id)
        if status == "joined":
            delete_message(chat_id, message_id)
            send_message(chat_id, "<b>Acha kiya join kar liya! Ab apna Terabox link bhejo.</b>")
        else:
            url = f"{BASE_URL}/answerCallbackQuery"
            requests.post(url, json={
                "callback_query_id": callback_query["id"], 
                "text": "❌ Chal jhoote! Pehle join kar, fir check daba.", 
                "show_alert": True
            })

# Main Router
def handle_request(update):
    try:
        if "message" in update:
            handle_message(update["message"])
        elif "callback_query" in update:
            process_callback_query(update["callback_query"])
    except Exception as e:
        print(f"Error handling update: {e}")

# ==========================================
# 5. POLLING LOOP
# ==========================================
if __name__ == "__main__":
    print("🤖 Bot successfully start ho gaya hai...")
    print("Pydroid 3 me running hai. Stop karne ke liye stop button dabayein.\n")
    
    offset = 0
    while True:
        try:
            url = f"{BASE_URL}/getUpdates"
            params = {"offset": offset, "timeout": 20}
            response = requests.get(url, params=params).json()
            
            if response.get("ok") and response.get("result"):
                for update in response["result"]:
                    handle_request(update)
                    offset = update["update_id"] + 1
                    
        except KeyboardInterrupt:
            print("\nBot ko band kar diya gaya hai.")
            break
        except Exception as e:
            print(f"Loop me error aaya: {e}")
            time.sleep(3)
