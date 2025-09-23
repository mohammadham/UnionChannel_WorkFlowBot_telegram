#!/usr/bin/env python3
"""
ایجاد نمونه ورک فلو برای نمایش
"""

import sys
import os

# اضافه کردن مسیر src به Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from database import db
from rule_engine import rule_engine
import config

def create_sample_workflow():
    """ایجاد ورک فلو نمونه برای تست"""
    
    print("🚀 ایجاد ورک فلو نمونه...")
    
    # ایجاد ورک فلو خبری
    try:
        workflow_id = db.create_workflow(
            name="ورک فلو خبری نمونه",
            target_channel="-1002546879743",
            description="ورک فلو نمونه برای تست و نمایش قابلیت‌ها",
            check_interval=300  # 5 دقیقه
        )
        print(f"✅ ورک فلو ایجاد شد - ID: {workflow_id}")
    except Exception as e:
        print(f"❌ خطا در ایجاد ورک فلو: {e}")
        return None
    
    # اضافه کردن کانال منبع نمونه
    try:
        source_id = db.add_source_channel(workflow_id, "https://t.me/bbcrznews")
        if source_id > 0:
            print(f"✅ کانال منبع اضافه شد - ID: {source_id}")
            
            # اضافه کردن قوانین نمونه
            
            # 1. قانون جایگزینی
            rule_id = rule_engine.add_replace_rule(
                source_id, "BBC", "شبکه خبری", 
                case_sensitive=False, use_regex=False
            )
            print(f"✅ قانون جایگزینی اضافه شد - ID: {rule_id}")
            
            # 2. قانون بلاک کردن
            rule_id = rule_engine.add_block_rule(
                source_id, ["تبلیغات", "آگهی", "فروش"], use_regex=False
            )
            print(f"✅ قانون بلاک اضافه شد - ID: {rule_id}")
            
            # 3. قانون حذف متن
            rule_id = rule_engine.add_remove_rule(
                source_id, ["[تصویر]", "[ویدیو]"], 
                case_sensitive=False, use_regex=False
            )
            print(f"✅ قانون حذف متن اضافه شد - ID: {rule_id}")
            
            # 4. قانون تگ
            rule_id = rule_engine.add_tag_rule(
                source_id, ["خبر", "اخبار", "گزارش"], "خبری"
            )
            print(f"✅ قانون تگ اضافه شد - ID: {rule_id}")
            
            # 5. قانون بلاک لینک
            rule_id = rule_engine.add_link_block_rule(
                source_id, 
                block_external=True, 
                block_telegram=False,
                allowed_domains=["bbc.com", "bbc.co.uk"],
                allowed_telegram_channels=["bbcrznews"]
            )
            print(f"✅ قانون بلاک لینک اضافه شد - ID: {rule_id}")
            
        else:
            print("❌ خطا در اضافه کردن کانال منبع")
            
    except Exception as e:
        print(f"❌ خطا در تنظیم کانال منبع: {e}")
    
    # اضافه کردن کانال منبع دوم
    try:
        source_id2 = db.add_source_channel(workflow_id, "https://t.me/ITResan")
        if source_id2 > 0:
            print(f"✅ کانال منبع دوم اضافه شد - ID: {source_id2}")
            
            # قوانین برای کانال IT
            rule_id = rule_engine.add_tag_rule(
                source_id2, ["فناوری", "تکنولوژی", "نرم افزار"], "فناوری"
            )
            print(f"✅ قانون تگ برای کانال IT اضافه شد - ID: {rule_id}")
            
    except Exception as e:
        print(f"❌ خطا در کانال دوم: {e}")
    
    print("\n🎉 ورک فلو نمونه کامل شد!")
    return workflow_id

def show_workflow_status():
    """نمایش وضعیت ورک فلوها"""
    print("\n📊 وضعیت ورک فلوها:")
    print("=" * 40)
    
    workflows = db.get_workflows(active_only=False)
    for wf in workflows:
        status = "🟢 فعال" if wf['is_active'] else "🔴 غیرفعال"
        print(f"{status} {wf['name']}")
        print(f"   📍 کانال هدف: {wf['target_channel']}")
        print(f"   ⏱ بازه بررسی: {wf['check_interval']} ثانیه")
        
        sources = db.get_source_channels(wf['id'], active_only=False)
        print(f"   📱 {len(sources)} کانال منبع:")
        
        for source in sources:
            source_status = "🟢" if source['is_active'] else "🔴"
            rules_count = len(db.get_channel_rules(source['id'], active_only=False))
            print(f"      {source_status} {source['channel_url']} ({rules_count} قانون)")
        
        print()

def test_rule_engine():
    """تست موتور قوانین"""
    print("\n🔧 تست موتور قوانین:")
    print("=" * 40)
    
    workflows = db.get_workflows()
    if not workflows:
        print("❌ هیچ ورک فلویی یافت نشد")
        return
    
    workflow = workflows[0]
    sources = db.get_source_channels(workflow['id'])
    
    if not sources:
        print("❌ هیچ کانال منبعی یافت نشد")
        return
    
    source = sources[0]
    
    # متن‌های تست
    test_messages = [
        "خبر مهم از BBC: وضعیت اقتصادی بهبود یافته است",
        "تبلیغات ویژه! فروش محصولات جدید",
        "گزارش فناوری: [تصویر] پیشرفت‌های جدید در AI",
        "اخبار فوری از دنیای تکنولوژی"
    ]
    
    for i, test_msg in enumerate(test_messages, 1):
        print(f"\n🧪 تست {i}:")
        print(f"📝 متن اصلی: {test_msg}")
        
        result = rule_engine.process_message(
            test_msg, 
            source['id'],
            workflow.get('template_before', ''),
            workflow.get('template_after', '')
        )
        
        if result is None:
            print("🚫 نتیجه: پیام بلاک شد")
        else:
            print(f"✅ متن نهایی: {result}")

def main():
    """تابع اصلی"""
    print("🎯 ایجاد و تست ورک فلو نمونه")
    print("=" * 50)
    
    # ایجاد ورک فلو نمونه
    workflow_id = create_sample_workflow()
    
    # نمایش وضعیت
    show_workflow_status()
    
    # تست موتور قوانین
    test_rule_engine()
    
    print("\n✨ تمام!")
    print("💬 حالا می‌توانید با ربات تلگرام ارتباط برقرار کنید:")
    print(f"🤖 {config.bot_token.split(':')[0]}")

if __name__ == '__main__':
    main()