import os #import thư viện os để lấy biến môi trường
from flask import Flask, request #import flask  
import requests #import thư viện requests để gửi request đến telegram bot
from dotenv import load_dotenv #import thư viện dùng để load biến môi trường
from datetime import timedelta #timport thư viện datetime để chuyển đổi thời gian
from apig_wsgi import make_lambda_handler

load_dotenv() #load biến môi trường từ file (mặc định là .env) nếu muốn tên khác thì load_dotenv(.env1) và ghi vào os.environ (dict toàn cục)

app = Flask(__name__)
lambda_handler = make_lambda_handler(app)
api_url = f"https://api.telegram.org/bot{os.environ['TELEGRAM_BOT_TOKEN']}/sendMessage"

@app.route('/sessions', methods=['POST'])
def webhook():
    data = request.get_json(silent=True)
    if data is None:
        return 'Invalid JSON', 400
    action = data.get('action')
    user = data.get('user')
    remote_ip = data.get('remip')
    try:
        if action == 'tunnel-up': 
            notification_up(user, remote_ip)  
        elif action == 'tunnel-down':
            reason = data.get('reason')
            duration = data.get('duration')
            sent_byte = data.get('sentbyte')
            received_byte = data.get('rcvdbyte')
            notification_down(user, remote_ip, reason, duration, sent_byte, received_byte)
        return 'OK', 200
    except Exception as e:
        print(f"Error processing webhook: {e}")
        return 'Internal error', 500

def notification_up(user, remote_ip):
    message = f"New VPN session established:\nUsername: {user}\nRemote_IP: {remote_ip}"
    payload = {
        "chat_id": os.environ['TELEGRAM_CHAT_ID'],
        "text": message
    }
    response = requests.post(api_url, json=payload, timeout=10)
    response.raise_for_status()
    return response

def format_bytes(byte_value):
    if byte_value is None:
        return "N/A"
    byte_value = int(byte_value)
    if byte_value < 1024 ** 3:
        return f"{round(byte_value / (1024 ** 2), 2)} MiB"
    return f"{round(byte_value / (1024 ** 3), 2)} GiB"

def notification_down(user, remote_ip, reason, duration, sent_byte, received_byte):
    duration = str(timedelta(seconds=int(duration)))  #convert seconds to HH:MM:SS format
    sent_byte = format_bytes(sent_byte)
    received_byte = format_bytes(received_byte)
    message = f"VPN session ended.\nUser: {user}\nRemote_IP: {remote_ip}\nDuration: {duration}\nReason: {reason}\nSent bytes: {sent_byte}\nReceived bytes: {received_byte}"
    payload = {
        "chat_id": os.environ['TELEGRAM_CHAT_ID'],
        "text": message
    }
    response = requests.post(api_url, json=payload, timeout=10)
    response.raise_for_status()
    return response

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)