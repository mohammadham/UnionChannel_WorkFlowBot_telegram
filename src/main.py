#!/usr/bin/env python3
"""
ربات مدیریت کانال ماژولار
نسخه پیشرفته با قابلیت مدیریت چندین ورک فلو
"""

import threading
import time
import sys
import os

# اضافه کردن مسیر src به Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from ModularBot import run_bot
from ModularClient import run_client

def main():
    """راه‌اندازی ربات مدیریت و کلاینت فوروارد"""
    
    print("🤖 راه‌اندازی ربات مدیریت کانال ماژولار")
    print("=" * 50)
    
    # شروع ربات مدیریت در thread جداگانه
    bot_thread = threading.Thread(target=run_bot, daemon=True)
    bot_thread.start()
    print("✅ ربات مدیریت راه‌اندازی شد")
    
    # کمی صبر کنیم تا ربات راه‌اندازی شود
    time.sleep(5)
    
    # شروع کلاینت فوروارد در thread اصلی
    print("✅ کلاینت فوروارد در حال راه‌اندازی...")
    
    try:
        run_client()
    except KeyboardInterrupt:
        print("\n🛑 خروج از برنامه...")
    except Exception as e:
        print(f"❌ خطا در اجرای برنامه: {e}")

if __name__ == '__main__':
    main()