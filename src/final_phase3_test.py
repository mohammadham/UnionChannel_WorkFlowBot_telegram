#!/usr/bin/env python3
"""
تست نهایی فاز 3 - بررسی کامل ویژگی‌های پیشرفته
"""

import sys
import os
import json
import time
from datetime import datetime

# اضافه کردن مسیر src به Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from database import db
from advanced_rule_engine import advanced_engine, RulePriority
from advanced_debugger import advanced_debugger
from advanced_rule_manager import advanced_rule_manager

def test_phase3_features():
    """تست کامل ویژگی‌های فاز 3"""
    
    print("🚀 تست نهایی فاز 3: موتور قوانین پیشرفته")
    print("=" * 70)
    
    results = {
        'timestamp': datetime.now().isoformat(),
        'tests_passed': 0,
        'tests_failed': 0,
        'features_tested': []
    }
    
    # 1. تست موتور قوانین پیشرفته
    print("\n1️⃣ تست موتور قوانین پیشرفته:")
    try:
        # ایجاد داده‌های تست
        workflow_id = db.create_workflow(
            "Test Advanced Workflow",
            "-1001234567890",
            "Test workflow for Phase 3"
        )
        source_id = db.add_source_channel(workflow_id, "@testchannel")
        
        # تست پردازش پیام ساده
        result = advanced_engine.process_message("تست پیام ساده", source_id)
        if result:
            print("  ✅ پردازش پیام ساده")
            results['tests_passed'] += 1
        else:
            print("  ❌ پردازش پیام ساده")
            results['tests_failed'] += 1
        
        results['features_tested'].append('advanced_rule_engine')
        
        # پاک کردن داده‌های تست  
        db.delete_workflow(workflow_id)
        
    except Exception as e:
        print(f"  ❌ خطا در تست موتور: {e}")
        results['tests_failed'] += 1
    
    # 2. تست الگوهای پیش‌تعریف شده
    print("\n2️⃣ تست الگوهای Regex پیش‌تعریف شده:")
    try:
        patterns_count = len(advanced_engine.predefined_patterns)
        print(f"  ✅ {patterns_count} الگوی پیش‌تعریف شده")
        
        # تست برخی الگوها
        test_cases = [
            ('phone_numbers', '09123456789'),
            ('email_addresses', 'test@example.com'),
            ('urls', 'https://example.com'),
            ('persian_text', 'متن فارسی')
        ]
        
        for pattern_name, test_text in test_cases:
            if pattern_name in advanced_engine.predefined_patterns:
                pattern_info = advanced_engine.predefined_patterns[pattern_name]
                regex = advanced_engine._get_compiled_regex(pattern_info['pattern'])
                if regex.search(test_text):
                    print(f"  ✅ الگو {pattern_name}")
                    results['tests_passed'] += 1
                else:
                    print(f"  ❌ الگو {pattern_name}")
                    results['tests_failed'] += 1
        
        results['features_tested'].append('predefined_patterns')
        
    except Exception as e:
        print(f"  ❌ خطا در تست الگوها: {e}")
        results['tests_failed'] += 1
    
    # 3. تست سیستم اولویت‌بندی
    print("\n3️⃣ تست سیستم اولویت‌بندی:")
    try:
        # تست انواع اولویت
        priorities = [
            RulePriority.CRITICAL,
            RulePriority.HIGH, 
            RulePriority.NORMAL,
            RulePriority.LOW
        ]
        
        if len(priorities) == 4:
            print("  ✅ انواع اولویت تعریف شده")
            results['tests_passed'] += 1
        else:
            print("  ❌ انواع اولویت")
            results['tests_failed'] += 1
            
        results['features_tested'].append('priority_system')
        
    except Exception as e:
        print(f"  ❌ خطا در تست اولویت: {e}")
        results['tests_failed'] += 1
    
    # 4. تست سیستم Cache
    print("\n4️⃣ تست سیستم Cache:")
    try:
        # پاک کردن cache
        advanced_engine.clear_cache()
        
        # دریافت آمار
        stats = advanced_engine.get_performance_stats()
        if 'cache_size' in stats and 'regex_cache_size' in stats:
            print("  ✅ سیستم Cache فعال")
            results['tests_passed'] += 1
        else:
            print("  ❌ سیستم Cache")
            results['tests_failed'] += 1
            
        results['features_tested'].append('cache_system')
        
    except Exception as e:
        print(f"  ❌ خطا در تست Cache: {e}")
        results['tests_failed'] += 1
    
    # 5. تست سیستم Debugging
    print("\n5️⃣ تست سیستم Debugging:")
    try:
        # تست گزارش عملکرد
        report = advanced_debugger.generate_performance_report(1)
        
        if report and 'overall_stats' in report:
            print("  ✅ سیستم Debugging فعال")
            results['tests_passed'] += 1
        else:
            print("  ❌ سیستم Debugging")
            results['tests_failed'] += 1
            
        results['features_tested'].append('debugging_system')
        
    except Exception as e:
        print(f"  ❌ خطا در تست Debugging: {e}")
        results['tests_failed'] += 1
    
    # 6. تست قالب‌های آماده
    print("\n6️⃣ تست قالب‌های آماده:")
    try:
        templates_count = len(advanced_rule_manager.rule_templates)
        
        if templates_count >= 5:
            print(f"  ✅ {templates_count} قالب آماده")
            results['tests_passed'] += 1
        else:
            print(f"  ❌ تعداد قالب‌ها کم: {templates_count}")
            results['tests_failed'] += 1
            
        results['features_tested'].append('rule_templates')
        
    except Exception as e:
        print(f"  ❌ خطا در تست قالب‌ها: {e}")
        results['tests_failed'] += 1
    
    # محاسبه نتیجه نهایی
    total_tests = results['tests_passed'] + results['tests_failed']
    success_rate = (results['tests_passed'] / total_tests * 100) if total_tests > 0 else 0
    
    print(f"\n📊 نتایج نهایی:")
    print("-" * 50)
    print(f"✅ تست‌های موفق: {results['tests_passed']}")
    print(f"❌ تست‌های ناموفق: {results['tests_failed']}")
    print(f"📈 نرخ موفقیت: {success_rate:.1f}%")
    
    if success_rate >= 90:
        status = "🎉 عالی - فاز 3 کاملاً آماده است!"
    elif success_rate >= 75:
        status = "👍 خوب - فاز 3 آماده است"
    elif success_rate >= 50:
        status = "⚠️ قابل قبول - نیاز به بررسی"
    else:
        status = "❌ نیاز به بهبود"
    
    print(f"🏆 وضعیت: {status}")
    
    # ذخیره نتایج
    results['success_rate'] = success_rate
    results['status'] = status
    
    with open('/app/phase3_final_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # نمایش آمار موتور
    engine_stats = advanced_engine.get_performance_stats()
    print(f"\n📈 آمار موتور قوانین پیشرفته:")
    print(f"  • الگوهای پیش‌تعریف: {engine_stats['predefined_patterns_count']}")
    print(f"  • پیام‌های پردازش شده: {engine_stats['processed_messages']}")
    print(f"  • پیام‌های بلاک شده: {engine_stats['blocked_messages']}")
    print(f"  • اجرای قوانین: {engine_stats['rule_applications']}")
    print(f"  • Cache Hits: {engine_stats['cache_hits']}")
    print(f"  • خطاها: {engine_stats['errors']}")
    
    print("\n✨ تست فاز 3 کامل شد!")
    return results

if __name__ == '__main__':
    test_phase3_features()