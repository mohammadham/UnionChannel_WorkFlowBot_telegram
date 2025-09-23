#!/usr/bin/env python3
"""
ابزار Debug برای موتور قوانین
"""

import sys
import os
import json
from datetime import datetime

# اضافه کردن مسیر src به Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from database import db
from rule_engine import rule_engine

class RuleDebugger:
    """ابزار debugging برای قوانین"""
    
    def __init__(self):
        self.debug_logs = []
    
    def debug_message_processing(self, message_text: str, source_channel_id: int, 
                                workflow_template_before: str = "", 
                                workflow_template_after: str = ""):
        """Debug کامل پردازش پیام"""
        
        print(f"🐛 شروع Debug پردازش پیام:")
        print(f"📝 متن اصلی: '{message_text}'")
        print(f"📍 کانال منبع ID: {source_channel_id}")
        print("-" * 50)
        
        # مرحله 1: بررسی قوانین تبلیغات کلی
        print("1️⃣ بررسی قوانین تبلیغات کلی:")
        ads_enabled = db.get_setting('ads_enabled', '1') == '1'
        print(f"   فیلتر تبلیغات فعال: {ads_enabled}")
        
        if ads_enabled:
            ad_rules = db.get_ad_rules()
            print(f"   تعداد قوانین تبلیغات: {len(ad_rules)}")
            
            blocked_by_ads = rule_engine._check_ad_rules(message_text)
            print(f"   بلاک شده توسط قوانین تبلیغات: {blocked_by_ads}")
            
            if blocked_by_ads:
                for rule in ad_rules:
                    if rule.lower() in message_text.lower():
                        print(f"   ❌ قانون تطبیق: '{rule}'")
                        return None
        else:
            print("   فیلتر تبلیغات غیرفعال")
        
        # مرحله 2: دریافت قوانین کانال
        print("\n2️⃣ دریافت قوانین کانال:")
        rules = db.get_channel_rules(source_channel_id)
        print(f"   تعداد قوانین یافت شده: {len(rules)}")
        
        if not rules:
            print("   هیچ قانونی برای این کانال تعریف نشده")
            final_text = rule_engine._apply_workflow_template(
                message_text, workflow_template_before, workflow_template_after
            )
            print(f"✅ نتیجه نهایی: '{final_text}'")
            return final_text
        
        # نمایش قوانین
        for rule in rules:
            print(f"   📝 قانون ID {rule['id']}: {rule['rule_type']}")
            print(f"      داده: {json.dumps(rule['rule_data'], ensure_ascii=False, indent=8)}")
        
        # مرحله 3: پردازش قوانین
        print("\n3️⃣ پردازش قوانین:")
        current_text = message_text
        tags = []
        
        # مرتب‌سازی قوانین بر اساس اولویت
        sorted_rules = sorted(rules, key=lambda x: rule_engine._get_rule_priority(x['rule_type']))
        print(f"   ترتیب اجرای قوانین: {[r['rule_type'] for r in sorted_rules]}")
        
        for i, rule in enumerate(sorted_rules, 1):
            rule_type = rule['rule_type']
            rule_data = rule['rule_data']
            
            print(f"\n   🔄 قانون {i}: {rule_type}")
            print(f"      متن قبل: '{current_text}'")
            
            if rule_type == 'block_if_contains' or rule_type == 'block_links':
                should_block = rule_engine.rule_processors[rule_type](current_text, rule_data)
                print(f"      نتیجه بررسی بلاک: {should_block}")
                if should_block:
                    print(f"   ❌ پیام بلاک شد توسط قانون {rule_type}")
                    return None
            
            elif rule_type == 'add_tags':
                found_tags = rule_engine.rule_processors[rule_type](current_text, rule_data)
                print(f"      تگ‌های یافت شده: {found_tags}")
                tags.extend(found_tags)
            
            else:
                # قوانین تغییر متن
                result = rule_engine.rule_processors[rule_type](current_text, rule_data)
                print(f"      متن بعد: '{result}'")
                if result is None:
                    print(f"   ❌ پیام بلاک شد توسط قانون {rule_type}")
                    return None
                current_text = result
        
        # مرحله 4: اعمال قالب ورک فلو
        print(f"\n4️⃣ اعمال قالب ورک فلو:")
        print(f"   قالب قبل: '{workflow_template_before}'")
        print(f"   قالب بعد: '{workflow_template_after}'")
        
        final_text = rule_engine._apply_workflow_template(
            current_text, workflow_template_before, workflow_template_after
        )
        print(f"   متن با قالب: '{final_text}'")
        
        # مرحله 5: اضافه کردن تگ‌ها
        print(f"\n5️⃣ اضافه کردن تگ‌ها:")
        print(f"   تگ‌های جمع‌آوری شده: {tags}")
        
        if tags:
            unique_tags = list(set(tags))
            tags_text = " " + " ".join([f"#{tag}" for tag in unique_tags])
            final_text += tags_text
            print(f"   تگ‌های اضافه شده: '{tags_text}'")
        
        print(f"\n✅ نتیجه نهایی: '{final_text}'")
        return final_text
    
    def test_specific_rule(self, rule_id: int, test_text: str):
        """تست قانون خاص"""
        print(f"🧪 تست قانون ID {rule_id}:")
        print(f"📝 متن تست: '{test_text}'")
        
        # دریافت قانون
        conn = db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM channel_rules WHERE id = ?", (rule_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            print("❌ قانون یافت نشد")
            return
        
        rule = dict(row)
        rule['rule_data'] = json.loads(rule['rule_data'])
        
        print(f"📋 نوع قانون: {rule['rule_type']}")
        print(f"📄 داده قانون: {json.dumps(rule['rule_data'], ensure_ascii=False, indent=2)}")
        
        # اجرای قانون
        rule_type = rule['rule_type']
        rule_data = rule['rule_data']
        
        if rule_type in rule_engine.rule_processors:
            result = rule_engine.rule_processors[rule_type](test_text, rule_data)
            print(f"✅ نتیجه: {result}")
        else:
            print(f"❌ پردازشگر برای نوع قانون {rule_type} یافت نشد")
    
    def compare_engines(self, message_text: str, source_channel_id: int):
        """مقایسه نتیجه موتور فعلی با موتور جدید"""
        print(f"🔄 مقایسه موتورهای قوانین:")
        print(f"📝 متن: '{message_text}'")
        print("-" * 50)
        
        # موتور فعلی
        print("🔧 موتور فعلی:")
        try:
            current_result = rule_engine.process_message(message_text, source_channel_id)
            print(f"   نتیجه: {current_result}")
        except Exception as e:
            print(f"   خطا: {e}")
            current_result = None
        
        # موتور debug (همان موتور فعلی ولی با جزئیات)
        print("\n🐛 موتور Debug:")
        debug_result = self.debug_message_processing(message_text, source_channel_id)
        
        # مقایسه
        print("\n📊 مقایسه نتایج:")
        if current_result == debug_result:
            print("✅ نتایج یکسان")
        else:
            print("❌ نتایج متفاوت")
            print(f"   موتور فعلی: {current_result}")
            print(f"   موتور Debug: {debug_result}")

def main():
    """تابع اصلی برای تست debugging"""
    print("🐛 ابزار Debug موتور قوانین")
    print("=" * 50)
    
    debugger = RuleDebugger()
    
    # یافتن کانال با قوانین
    workflows = db.get_workflows()
    test_source = None
    
    for wf in workflows:
        sources = db.get_source_channels(wf['id'])
        for source in sources:
            rules = db.get_channel_rules(source['id'])
            if rules:
                test_source = source
                print(f"🎯 کانال تست: {source['channel_url']} ({len(rules)} قانون)")
                break
        if test_source:
            break
    
    if not test_source:
        print("❌ هیچ کانال منبع با قوانین یافت نشد")
        return
    
    # تست‌های مختلف
    test_messages = [
        "خبر مهم از BBC: وضعیت اقتصادی بهبود یافته است",
        "تبلیغات ویژه! فروش محصولات جدید", 
        "گزارش فناوری: [تصویر] پیشرفت‌های جدید در AI",
        "اخبار فوری از دنیای تکنولوژی"
    ]
    
    for i, test_msg in enumerate(test_messages, 1):
        print(f"\n{'='*60}")
        print(f"🧪 تست {i}/{len(test_messages)}")
        print(f"{'='*60}")
        
        debugger.debug_message_processing(test_msg, test_source['id'])
        
        print(f"\n{'='*60}")

if __name__ == '__main__':
    main()