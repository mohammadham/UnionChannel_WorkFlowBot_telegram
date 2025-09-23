#!/usr/bin/env python3
"""
ربات مدیریت کانال ماژولار - فاز 3 پیشرفته
نسخه پیشرفته با موتور قوانین بهبود یافته، سیستم cache، debugging و monitoring
"""

import threading
import time
import sys
import os
import logging

# اضافه کردن مسیر src به Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from ModularBot import run_bot
from ModularClient import run_client

# Import کردن اجزای پیشرفته
try:
    from advanced_rule_engine import advanced_engine
    from advanced_debugger import advanced_debugger
    from advanced_rule_manager import advanced_rule_manager
    ADVANCED_FEATURES = True
    print("✨ فاز 3: موتور قوانین پیشرفته فعال شد!")
except ImportError as e:
    ADVANCED_FEATURES = False
    print(f"⚠️ ویژگی‌های پیشرفته در دسترس نیست: {e}")

def setup_logging():
    """تنظیم سیستم لاگ"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('/app/advanced_bot.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )

def display_startup_info():
    """نمایش اطلاعات راه‌اندازی"""
    print("🚀 ربات مدیریت کانال ماژولار - فاز 3")
    print("=" * 60)
    print("📋 ویژگی‌های فاز 3:")
    print("  🔧 موتور قوانین پیشرفته")
    print("  ⚡ سیستم Cache و بهینه‌سازی")
    print("  🐛 سیستم Debugging پیشرفته")
    print("  🎯 15+ الگوی Regex پیش‌تعریف شده")
    print("  🔴🟠🟡🟢 سیستم اولویت‌بندی قوانین")
    print("  📊 آمارگیری و گزارش‌گیری")
    print("  🧪 قالب‌های آماده قوانین")
    print("=" * 60)
    
    if ADVANCED_FEATURES:
        # نمایش آمار موتور پیشرفته
        stats = advanced_engine.get_performance_stats()
        print(f"📈 آمار موتور قوانین:")
        print(f"  • الگوهای پیش‌تعریف: {stats['predefined_patterns_count']}")
        print(f"  • پیام‌های پردازش شده: {stats['processed_messages']}")
        print(f"  • نرخ Cache Hit: {stats['cache_hits']}")
        print("-" * 60)

def main():
    """راه‌اندازی ربات مدیریت و کلاینت فوروارد"""
    
    # تنظیم لاگ
    setup_logging()
    
    # نمایش اطلاعات
    display_startup_info()
    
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
        
        # نمایش آمار نهایی
        if ADVANCED_FEATURES:
            print("\n📊 آمار نهایی:")
            final_stats = advanced_engine.get_performance_stats()
            print(f"  • پیام‌های پردازش شده: {final_stats['processed_messages']}")
            print(f"  • پیام‌های بلاک شده: {final_stats['blocked_messages']}")
            print(f"  • اجرای قوانین: {final_stats['rule_applications']}")
            print(f"  • Cache Hits: {final_stats['cache_hits']}")
            print(f"  • خطاها: {final_stats['errors']}")
            
    except Exception as e:
        print(f"❌ خطا در اجرای برنامه: {e}")
        logging.error(f"Application error: {e}")

if __name__ == '__main__':
    main()