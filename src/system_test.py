#!/usr/bin/env python3
"""
تست کامل سیستم ماژولار
"""

import sys
import os

# اضافه کردن مسیر src به Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from database import db
from rule_engine import rule_engine
from channel_validator import channel_validator
import config

def test_database():
    """تست پایگاه داده"""
    print("🗄️ تست پایگاه داده:")
    print("-" * 30)
    
    try:
        # تست workflows
        workflows = db.get_workflows(active_only=False)
        print(f"✅ {len(workflows)} ورک فلو یافت شد")
        
        # تست source channels
        total_sources = 0
        for wf in workflows:
            sources = db.get_source_channels(wf['id'], active_only=False)
            total_sources += len(sources)
        print(f"✅ {total_sources} کانال منبع یافت شد")
        
        # تست rules
        total_rules = 0
        for wf in workflows:
            sources = db.get_source_channels(wf['id'], active_only=False)
            for source in sources:
                rules = db.get_channel_rules(source['id'], active_only=False)
                total_rules += len(rules)
        print(f"✅ {total_rules} قانون یافت شد")
        
        # تست ad rules
        ad_rules = db.get_ad_rules(active_only=False)
        print(f"✅ {len(ad_rules)} قانون تبلیغات یافت شد")
        
        print("✅ پایگاه داده عملکرد صحیح دارد\n")
        return True
        
    except Exception as e:
        print(f"❌ خطا در پایگاه داده: {e}\n")
        return False

def test_rule_engine():
    """تست موتور قوانین"""
    print("⚙️ تست موتور قوانین:")
    print("-" * 30)
    
    try:
        workflows = db.get_workflows()
        if not workflows:
            print("❌ هیچ ورک فلویی یافت نشد\n")
            return False
        
        # پیدا کردن ورک فلو با قوانین
        test_workflow = None
        test_source = None
        
        for wf in workflows:
            sources = db.get_source_channels(wf['id'])
            for source in sources:
                rules = db.get_channel_rules(source['id'])
                if rules:
                    test_workflow = wf
                    test_source = source
                    break
            if test_source:
                break
        
        if not test_source:
            print("❌ هیچ کانال منبع با قوانین یافت نشد\n")
            return False
        
        # تست متن‌های مختلف
        test_cases = [
            {
                'text': 'خبر مهم از BBC درباره اقتصاد',
                'expected': 'pass'  # انتظار پردازش موفق
            },
            {
                'text': 'تبلیغات ویژه! فروش محصولات جدید',
                'expected': 'block'  # انتظار بلاک شدن
            },
            {
                'text': 'گزارش [تصویر] از مراسم',
                'expected': 'modified'  # انتظار تغییر متن
            }
        ]
        
        passed_tests = 0
        for i, test_case in enumerate(test_cases, 1):
            result = rule_engine.process_message(
                test_case['text'], 
                test_source['id'],
                test_workflow.get('template_before', ''),
                test_workflow.get('template_after', '')
            )
            
            if test_case['expected'] == 'block' and result is None:
                print(f"✅ تست {i}: پیام به درستی بلاک شد")
                passed_tests += 1
            elif test_case['expected'] == 'pass' and result is not None:
                print(f"✅ تست {i}: پیام به درستی پردازش شد")
                passed_tests += 1
            elif test_case['expected'] == 'modified' and result != test_case['text']:
                print(f"✅ تست {i}: پیام به درستی تغییر کرد")
                passed_tests += 1
            else:
                print(f"❌ تست {i}: نتیجه غیرمنتظره")
        
        print(f"📊 {passed_tests}/{len(test_cases)} تست موفق\n")
        return passed_tests == len(test_cases)
        
    except Exception as e:
        print(f"❌ خطا در موتور قوانین: {e}\n")
        return False

def test_channel_validator():
    """تست اعتبارسنجی کانال"""
    print("🔍 تست اعتبارسنجی کانال:")
    print("-" * 30)
    
    try:
        # تست فرمت‌های مختلف
        test_urls = [
            "https://t.me/bbcrznews",
            "@bbcrznews", 
            "bbcrznews",
            "t.me/bbcrznews",
            "-1002546879743"
        ]
        
        valid_count = 0
        for url in test_urls:
            is_valid, result = channel_validator.validate_channel_format(url)
            if is_valid:
                print(f"✅ {url} -> {result}")
                valid_count += 1
            else:
                print(f"❌ {url} -> {result}")
        
        print(f"📊 {valid_count}/{len(test_urls)} فرمت معتبر")
        
        # تست دسترسی به کانال تست
        test_channel = config.MyChannel
        has_access, msg = channel_validator.check_bot_access(test_channel)
        if has_access:
            print(f"✅ دسترسی به کانال تست: {msg}")
        else:
            print(f"⚠️ عدم دسترسی به کانال تست: {msg}")
        
        print()
        return True
        
    except Exception as e:
        print(f"❌ خطا در اعتبارسنجی: {e}\n")
        return False

def test_bot_status():
    """تست وضعیت ربات"""
    print("🤖 تست وضعیت ربات:")
    print("-" * 30)
    
    try:
        import requests
        
        # تست ربات تلگرام
        url = f"https://api.telegram.org/bot{config.bot_token}/getMe"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                bot_info = data['result']
                print(f"✅ ربات فعال: @{bot_info.get('username', 'unknown')}")
                print(f"   نام: {bot_info.get('first_name', 'نامشخص')}")
                print(f"   ID: {bot_info.get('id', 'نامشخص')}")
            else:
                print(f"❌ خطا در دریافت اطلاعات ربات: {data}")
                return False
        else:
            print(f"❌ خطای HTTP: {response.status_code}")
            return False
        
        print()
        return True
        
    except Exception as e:
        print(f"❌ خطا در تست ربات: {e}\n")
        return False

def generate_report():
    """تولید گزارش کامل سیستم"""
    print("📊 گزارش کامل سیستم:")
    print("=" * 50)
    
    # آمار کلی
    workflows = db.get_workflows(active_only=False)
    active_workflows = [wf for wf in workflows if wf['is_active']]
    
    total_sources = 0
    active_sources = 0
    total_rules = 0
    
    for wf in workflows:
        sources = db.get_source_channels(wf['id'], active_only=False)
        active_src = db.get_source_channels(wf['id'], active_only=True)
        total_sources += len(sources)
        active_sources += len(active_src)
        
        for source in sources:
            rules = db.get_channel_rules(source['id'], active_only=False)
            total_rules += len(rules)
    
    ad_rules = db.get_ad_rules(active_only=False)
    
    print(f"📈 آمار کلی:")
    print(f"   🔄 ورک فلوها: {len(active_workflows)}/{len(workflows)} فعال")
    print(f"   📱 کانال‌های منبع: {active_sources}/{total_sources} فعال")
    print(f"   📝 قوانین کانال‌ها: {total_rules}")
    print(f"   🚫 قوانین تبلیغات: {len(ad_rules)}")
    print()
    
    # جزئیات ورک فلوها
    print("📋 جزئیات ورک فلوها:")
    for wf in workflows:
        status = "🟢" if wf['is_active'] else "🔴"
        sources = db.get_source_channels(wf['id'], active_only=False)
        print(f"   {status} {wf['name']}")
        print(f"      📍 هدف: {wf['target_channel']}")
        print(f"      ⏱ بازه: {wf['check_interval']}s")
        print(f"      📱 منابع: {len(sources)}")
        
        for source in sources:
            src_status = "🟢" if source['is_active'] else "🔴"  
            rules_count = len(db.get_channel_rules(source['id'], active_only=False))
            print(f"         {src_status} {source['channel_url']} ({rules_count} قانون)")
        print()

def main():
    """تابع اصلی تست"""
    print("🧪 تست کامل سیستم ربات ماژولار")
    print("=" * 60)
    
    # اجرای تست‌ها
    tests_results = []
    
    tests_results.append(("پایگاه داده", test_database()))
    tests_results.append(("موتور قوانین", test_rule_engine()))
    tests_results.append(("اعتبارسنجی کانال", test_channel_validator()))
    tests_results.append(("وضعیت ربات", test_bot_status()))
    
    # خلاصه نتایج
    print("📋 خلاصه نتایج تست:")
    print("-" * 30)
    
    passed_tests = 0
    for test_name, result in tests_results:
        status = "✅ موفق" if result else "❌ ناموفق"
        print(f"{status} {test_name}")
        if result:
            passed_tests += 1
    
    print(f"\n📊 نتیجه کلی: {passed_tests}/{len(tests_results)} تست موفق")
    
    if passed_tests == len(tests_results):
        print("🎉 تمام تست‌ها موفقیت‌آمیز بود!")
    else:
        print("⚠️ برخی تست‌ها ناموفق بود. لطفاً مشکلات را بررسی کنید.")
    
    print()
    
    # گزارش کامل
    generate_report()
    
    print("✨ تست کامل پایان یافت!")

if __name__ == '__main__':
    main()