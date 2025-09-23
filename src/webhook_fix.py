#!/usr/bin/env python3
import requests
import config

def delete_webhook():
    """حذف webhook فعال"""
    try:
        url = f"https://api.telegram.org/bot{config.bot_token}/deleteWebhook"
        response = requests.get(url)
        
        if response.status_code == 200:
            data = response.json()
            if data['ok']:
                print("✅ Webhook حذف شد")
                return True
            else:
                print(f"❌ خطا در حذف webhook: {data}")
                return False
        else:
            print(f"❌ خطا در درخواست: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ خطا: {e}")
        return False

if __name__ == '__main__':
    delete_webhook()