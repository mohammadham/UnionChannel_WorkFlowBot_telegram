#!/usr/bin/env python3
"""
نسخه تست ربات مدیریت (بدون کلاینت فوروارد)
"""

import sys
import os

# اضافه کردن مسیر src به Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from ModularBot import run_bot

def main():
    """راه‌اندازی فقط ربات مدیریت برای تست"""
    
    print("🤖 راه‌اندازی ربات مدیریت (حالت تست)")
    print("=" * 50)
    print("📝 کلاینت فوروارد غیرفعال است - فقط رابط مدیریت کار می‌کند")
    print("🔧 برای فعال کردن کلاینت، لطفاً api_id و api_hash معتبر قرار دهید")
    print("=" * 50)
    
    try:
        run_bot()
    except KeyboardInterrupt:
        print("\n🛑 خروج از ربات...")
    except Exception as e:
        print(f"❌ خطا در اجرای ربات: {e}")

if __name__ == '__main__':
    main()