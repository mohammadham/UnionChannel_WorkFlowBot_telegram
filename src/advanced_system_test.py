#!/usr/bin/env python3
"""
تست سیستم پیشرفته - فاز 3
Comprehensive Advanced Testing System
"""

import sys
import os
import json
import time
import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any

# اضافه کردن مسیر src به Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from database import db
from advanced_rule_engine import advanced_engine, RulePriority
from advanced_debugger import advanced_debugger
from advanced_rule_manager import advanced_rule_manager
import config

class AdvancedSystemTester:
    """تست‌کننده پیشرفته سیستم"""
    
    def __init__(self):
        self.test_results = {
            'passed': 0,
            'failed': 0,
            'skipped': 0,
            'errors': []
        }
        
        # داده‌های تست
        self.test_messages = {
            'persian_news': 'خبر مهم از بی‌بی‌سی فارسی: وضعیت اقتصادی کشور بهبود یافته است.',
            'english_text': 'Breaking news from BBC: Economic situation has improved significantly.',
            'spam_message': 'تبلیغات ویژه! فروش فوری محصولات جدید! کلیک کنید رایگان!',
            'phone_number': 'برای اطلاعات بیشتر با شماره 09123456789 تماس بگیرید.',
            'mixed_content': 'گزارش تکنولوژی: پیشرفت‌های جدید در AI و machine learning',
            'with_links': 'مطالب جدید در https://example.com و کانال @testchannel',
            'long_text': 'این یک متن طولانی است که برای تست عملکرد موتور قوانین روی متن‌های بزرگ استفاده می‌شود. ' * 10,
            'short_text': 'کوتاه',
            'emoji_text': '🔥 خبر داغ: پیشرفت بزرگ در فناوری! 🚀⭐',
            'price_text': 'قیمت جدید: 1,500,000 تومان - تخفیف ویژه!',
        }
    
    def run_comprehensive_tests(self) -> Dict[str, Any]:
        """اجرای تست‌های جامع"""
        print("🧪 شروع تست‌های جامع سیستم پیشرفته")
        print("=" * 70)
        
        test_suite_results = {}
        
        # 1. تست پایگاه داده
        print("\n1️⃣ تست پایگاه داده:")
        test_suite_results['database'] = self._test_database()
        
        # 2. تست موتور قوانین پیشرفته
        print("\n2️⃣ تست موتور قوانین پیشرفته:")
        test_suite_results['advanced_engine'] = self._test_advanced_engine()
        
        # 3. تست سیستم اولویت‌بندی
        print("\n3️⃣ تست سیستم اولویت‌بندی:")
        test_suite_results['priority_system'] = self._test_priority_system()
        
        # 4. تست الگوهای regex پیش‌تعریف شده
        print("\n4️⃣ تست الگوهای Regex:")
        test_suite_results['regex_patterns'] = self._test_regex_patterns()
        
        # 5. تست سیستم cache
        print("\n5️⃣ تست سیستم Cache:")
        test_suite_results['cache_system'] = self._test_cache_system()
        
        # 6. تست سیستم debugging
        print("\n6️⃣ تست سیستم Debugging:")
        test_suite_results['debugging_system'] = self._test_debugging_system()
        
        # 7. تست عملکرد (Performance)
        print("\n7️⃣ تست عملکرد:")
        test_suite_results['performance'] = self._test_performance()
        
        # 8. تست قوانین شرطی
        print("\n8️⃣ تست قوانین شرطی:")
        test_suite_results['conditional_rules'] = self._test_conditional_rules()
        
        # تولید گزارش نهایی
        final_report = self._generate_final_report(test_suite_results)
        
        return final_report
    
    def _test_database(self) -> Dict[str, Any]:
        """تست پایگاه داده"""
        results = {'passed': 0, 'failed': 0, 'details': []}
        
        try:
            # تست اتصال پایگاه داده
            conn = db.get_connection()
            conn.close()
            results['passed'] += 1
            results['details'].append("✅ اتصال پایگاه داده موفق")
            print("  ✅ اتصال پایگاه داده")
            
            # تست workflows
            workflows = db.get_workflows(active_only=False)
            results['passed'] += 1
            results['details'].append(f"✅ {len(workflows)} ورک فلو یافت شد")
            print(f"  ✅ {len(workflows)} ورک فلو یافت شد")
            
            # تست جداول debugging
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='rule_execution_logs'")
            if cursor.fetchone():
                results['passed'] += 1
                results['details'].append("✅ جدول لاگ‌های اجرا موجود")
                print("  ✅ جدول لاگ‌های اجرا")
            else:
                results['failed'] += 1
                results['details'].append("❌ جدول لاگ‌های اجرا موجود نیست")
                print("  ❌ جدول لاگ‌های اجرا")
            
            conn.close()
            
        except Exception as e:
            results['failed'] += 1
            results['details'].append(f"❌ خطا در تست پایگاه داده: {e}")
            print(f"  ❌ خطا: {e}")
        
        return results
    
    def _test_advanced_engine(self) -> Dict[str, Any]:
        """تست موتور قوانین پیشرفته"""
        results = {'passed': 0, 'failed': 0, 'details': []}
        
        # ایجاد ورک فلو و کانال تست
        test_workflow_id = self._create_test_workflow()
        test_source_id = self._create_test_source_channel(test_workflow_id)
        
        # تست انواع مختلف قوانین
        test_cases = [
            {
                'name': 'پردازش پیام ساده',
                'message': self.test_messages['persian_news'],
                'expected_type': 'processed'
            },
            {
                'name': 'بلاک پیام اسپم',
                'message': self.test_messages['spam_message'],
                'expected_type': 'blocked'
            },
            {
                'name': 'پردازش متن مختلط',
                'message': self.test_messages['mixed_content'],
                'expected_type': 'processed'
            }
        ]
        
        for test_case in test_cases:
            try:
                result = advanced_engine.process_message(
                    test_case['message'],
                    test_source_id,
                    "🔸 قبل از پیام",
                    "🔸 بعد از پیام"
                )
                
                if test_case['expected_type'] == 'blocked' and result is None:
                    results['passed'] += 1
                    results['details'].append(f"✅ {test_case['name']}: پیام به درستی بلاک شد")
                    print(f"  ✅ {test_case['name']}")
                elif test_case['expected_type'] == 'processed' and result is not None:
                    results['passed'] += 1
                    results['details'].append(f"✅ {test_case['name']}: پیام به درستی پردازش شد")
                    print(f"  ✅ {test_case['name']}")
                else:
                    results['failed'] += 1
                    results['details'].append(f"❌ {test_case['name']}: نتیجه غیرمنتظره")
                    print(f"  ❌ {test_case['name']}")
                    
            except Exception as e:
                results['failed'] += 1
                results['details'].append(f"❌ {test_case['name']}: خطا - {e}")
                print(f"  ❌ {test_case['name']}: {e}")
        
        # پاک کردن داده‌های تست
        self._cleanup_test_data(test_workflow_id)
        
        return results
    
    def _test_priority_system(self) -> Dict[str, Any]:
        """تست سیستم اولویت‌بندی"""
        results = {'passed': 0, 'failed': 0, 'details': []}
        
        try:
            # ایجاد قوانین با اولویت‌های مختلف
            test_workflow_id = self._create_test_workflow()
            test_source_id = self._create_test_source_channel(test_workflow_id)
            
            # قانون اولویت بالا
            high_priority_rule = {
                'rule_type': 'block_if_contains',
                'rule_data': {
                    'patterns': [{'text': 'تبلیغات', 'use_regex': False}],
                    'priority': RulePriority.HIGH
                }
            }
            
            # قانون اولویت پایین
            low_priority_rule = {
                'rule_type': 'add_tags',
                'rule_data': {
                    'tag_rules': [{'keywords': ['تست'], 'tag': 'test'}],
                    'priority': RulePriority.LOW
                }
            }
            
            db.add_channel_rule(test_source_id, high_priority_rule['rule_type'], high_priority_rule['rule_data'])
            db.add_channel_rule(test_source_id, low_priority_rule['rule_type'], low_priority_rule['rule_data'])
            
            # تست مرتب‌سازی
            rules = db.get_channel_rules(test_source_id)
            sorted_rules = advanced_engine._sort_rules_by_priority(rules)
            
            if len(sorted_rules) >= 2:
                first_rule_priority = sorted_rules[0]['rule_data'].get('priority', RulePriority.NORMAL)
                second_rule_priority = sorted_rules[1]['rule_data'].get('priority', RulePriority.NORMAL)
                
                if first_rule_priority <= second_rule_priority:
                    results['passed'] += 1
                    results['details'].append("✅ مرتب‌سازی اولویت قوانین صحیح")
                    print("  ✅ مرتب‌سازی اولویت قوانین")
                else:
                    results['failed'] += 1
                    results['details'].append("❌ مرتب‌سازی اولویت قوانین نادرست")
                    print("  ❌ مرتب‌سازی اولویت قوانین")
            
            # تست مدیریت اولویت
            success = advanced_rule_manager.auto_sort_rule_priorities(test_source_id)
            if success:
                results['passed'] += 1
                results['details'].append("✅ مرتب‌سازی خودکار اولویت‌ها")
                print("  ✅ مرتب‌سازی خودکار")
            else:
                results['failed'] += 1
                results['details'].append("❌ مرتب‌سازی خودکار اولویت‌ها")
                print("  ❌ مرتب‌سازی خودکار")
            
            self._cleanup_test_data(test_workflow_id)
            
        except Exception as e:
            results['failed'] += 1
            results['details'].append(f"❌ خطا در تست اولویت‌بندی: {e}")
            print(f"  ❌ خطا: {e}")
        
        return results
    
    def _test_regex_patterns(self) -> Dict[str, Any]:
        """تست الگوهای regex پیش‌تعریف شده"""
        results = {'passed': 0, 'failed': 0, 'details': []}
        
        pattern_tests = [
            {
                'pattern': 'phone_numbers',
                'test_text': 'شماره تماس: 09123456789',
                'should_match': True
            },
            {
                'pattern': 'email_addresses', 
                'test_text': 'ایمیل: test@example.com',
                'should_match': True
            },
            {
                'pattern': 'urls',
                'test_text': 'سایت: https://example.com',
                'should_match': True
            },
            {
                'pattern': 'telegram_channels',
                'test_text': 'کانال @testchannel را دنبال کنید',
                'should_match': True
            },
            {
                'pattern': 'persian_text',
                'test_text': 'متن فارسی',
                'should_match': True
            }
        ]
        
        for test_case in pattern_tests:
            try:
                pattern_name = test_case['pattern']
                if pattern_name in advanced_engine.predefined_patterns:
                    pattern_info = advanced_engine.predefined_patterns[pattern_name]
                    regex = advanced_engine._get_compiled_regex(pattern_info['pattern'])
                    
                    match_found = bool(regex.search(test_case['test_text']))
                    
                    if match_found == test_case['should_match']:
                        results['passed'] += 1
                        results['details'].append(f"✅ الگو {pattern_name}: تطبیق صحیح")
                        print(f"  ✅ الگو {pattern_name}")
                    else:
                        results['failed'] += 1
                        results['details'].append(f"❌ الگو {pattern_name}: تطبیق نادرست")
                        print(f"  ❌ الگو {pattern_name}")
                else:
                    results['failed'] += 1
                    results['details'].append(f"❌ الگو {pattern_name}: یافت نشد")
                    print(f"  ❌ الگو {pattern_name}: یافت نشد")
                    
            except Exception as e:
                results['failed'] += 1
                results['details'].append(f"❌ الگو {test_case['pattern']}: خطا - {e}")
                print(f"  ❌ الگو {test_case['pattern']}: {e}")
        
        return results
    
    def _test_cache_system(self) -> Dict[str, Any]:
        """تست سیستم cache"""
        results = {'passed': 0, 'failed': 0, 'details': []}
        
        try:
            # پاک کردن cache
            advanced_engine.clear_cache()
            
            # ایجاد داده‌های تست
            test_workflow_id = self._create_test_workflow()
            test_source_id = self._create_test_source_channel(test_workflow_id)
            
            # اولین بار - بدون cache
            start_time = time.time()
            result1 = advanced_engine.process_message("تست cache", test_source_id)
            first_time = time.time() - start_time
            
            # دومین بار - با cache
            start_time = time.time()
            result2 = advanced_engine.process_message("تست cache", test_source_id)
            second_time = time.time() - start_time
            
            # بررسی عملکرد cache
            if second_time < first_time * 0.8:  # انتظار حداقل 20% بهبود
                results['passed'] += 1
                results['details'].append(f"✅ بهبود عملکرد cache: {first_time:.4f}s -> {second_time:.4f}s")
                print(f"  ✅ بهبود عملکرد cache")
            else:
                results['failed'] += 1
                results['details'].append(f"❌ عدم بهبود cache: {first_time:.4f}s -> {second_time:.4f}s")
                print(f"  ❌ عدم بهبود cache")
            
            # بررسی آمار cache
            stats = advanced_engine.get_performance_stats()
            if stats['cache_hits'] > 0:
                results['passed'] += 1
                results['details'].append(f"✅ cache hits: {stats['cache_hits']}")
                print(f"  ✅ cache hits: {stats['cache_hits']}")
            else:
                results['failed'] += 1
                results['details'].append("❌ عدم ثبت cache hits")
                print("  ❌ عدم ثبت cache hits")
            
            self._cleanup_test_data(test_workflow_id)
            
        except Exception as e:
            results['failed'] += 1
            results['details'].append(f"❌ خطا در تست cache: {e}")
            print(f"  ❌ خطا: {e}")
        
        return results
    
    def _test_debugging_system(self) -> Dict[str, Any]:
        """تست سیستم debugging"""
        results = {'passed': 0, 'failed': 0, 'details': []}
        
        try:
            # ایجاد داده‌های تست
            test_workflow_id = self._create_test_workflow()
            test_source_id = self._create_test_source_channel(test_workflow_id)
            
            # تست debugging
            debug_report = advanced_debugger.debug_message_processing(
                self.test_messages['persian_news'],
                test_source_id
            )
            
            # بررسی گزارش debug
            if debug_report['success']:
                results['passed'] += 1
                results['details'].append("✅ گزارش debug موفق")
                print("  ✅ گزارش debug")
            else:
                results['failed'] += 1
                results['details'].append("❌ گزارش debug ناموفق")
                print("  ❌ گزارش debug")
            
            if len(debug_report['processing_steps']) > 0:
                results['passed'] += 1
                results['details'].append(f"✅ {len(debug_report['processing_steps'])} مرحله پردازش ثبت شد")
                print(f"  ✅ {len(debug_report['processing_steps'])} مرحله پردازش")
            else:
                results['failed'] += 1
                results['details'].append("❌ هیچ مرحله پردازش ثبت نشد")
                print("  ❌ عدم ثبت مراحل پردازش")
            
            # تست گزارش عملکرد
            performance_report = advanced_debugger.generate_performance_report(1)
            if performance_report and 'overall_stats' in performance_report:
                results['passed'] += 1
                results['details'].append("✅ گزارش عملکرد تولید شد")
                print("  ✅ گزارش عملکرد")
            else:
                results['failed'] += 1
                results['details'].append("❌ گزارش عملکرد تولید نشد")
                print("  ❌ گزارش عملکرد")
            
            self._cleanup_test_data(test_workflow_id)
            
        except Exception as e:
            results['failed'] += 1
            results['details'].append(f"❌ خطا در تست debugging: {e}")
            print(f"  ❌ خطا: {e}")
        
        return results
    
    def _test_performance(self) -> Dict[str, Any]:
        """تست عملکرد"""
        results = {'passed': 0, 'failed': 0, 'details': []}
        
        try:
            # ایجاد داده‌های تست
            test_workflow_id = self._create_test_workflow()
            test_source_id = self._create_test_source_channel(test_workflow_id)
            
            # تست سرعت پردازش
            messages_to_test = 100
            start_time = time.time()
            
            processed_count = 0
            for i in range(messages_to_test):
                test_message = f"تست عملکرد شماره {i}: {self.test_messages['persian_news']}"
                result = advanced_engine.process_message(test_message, test_source_id)
                if result is not None:
                    processed_count += 1
            
            total_time = time.time() - start_time
            messages_per_second = messages_to_test / total_time
            
            # هدف: حداقل 100 پیام در ثانیه
            if messages_per_second >= 100:
                results['passed'] += 1
                results['details'].append(f"✅ سرعت پردازش: {messages_per_second:.1f} پیام/ثانیه")
                print(f"  ✅ سرعت: {messages_per_second:.1f} پیام/ثانیه")
            else:
                results['failed'] += 1
                results['details'].append(f"❌ سرعت پایین: {messages_per_second:.1f} پیام/ثانیه")
                print(f"  ❌ سرعت پایین: {messages_per_second:.1f} پیام/ثانیه")
            
            # تست حافظه
            stats = advanced_engine.get_performance_stats()
            cache_size = stats['cache_size'] + stats['regex_cache_size']
            
            # حداکثر 1000 ورودی cache
            if cache_size <= 1000:
                results['passed'] += 1
                results['details'].append(f"✅ اندازه cache مناسب: {cache_size}")
                print(f"  ✅ cache size: {cache_size}")
            else:
                results['failed'] += 1
                results['details'].append(f"❌ cache بزرگ: {cache_size}")
                print(f"  ❌ cache بزرگ: {cache_size}")
            
            self._cleanup_test_data(test_workflow_id)
            
        except Exception as e:
            results['failed'] += 1
            results['details'].append(f"❌ خطا در تست عملکرد: {e}")
            print(f"  ❌ خطا: {e}")
        
        return results
    
    def _test_conditional_rules(self) -> Dict[str, Any]:
        """تست قوانین شرطی"""
        results = {'passed': 0, 'failed': 0, 'details': []}
        
        try:
            # ایجاد داده‌های تست
            test_workflow_id = self._create_test_workflow()
            test_source_id = self._create_test_source_channel(test_workflow_id)
            
            # قانون شرطی: اگر 'BBC' داشت، جایگزین کن
            conditional_rule_data = {
                'conditions': [{
                    'type': 'contains',
                    'value': 'BBC'
                }],
                'actions': [{
                    'type': 'replace',
                    'old': 'BBC',
                    'new': 'بی‌بی‌سی'
                }],
                'priority': RulePriority.NORMAL
            }
            
            db.add_channel_rule(test_source_id, 'conditional', conditional_rule_data)
            
            # تست پیام با شرط
            result1 = advanced_engine.process_message('خبر از BBC', test_source_id)
            if result1 and 'بی‌بی‌سی' in result1:
                results['passed'] += 1
                results['details'].append("✅ قانون شرطی: شرط برآورده شد")
                print("  ✅ قانون شرطی برآورده")
            else:
                results['failed'] += 1
                results['details'].append("❌ قانون شرطی: شرط برآورده نشد")
                print("  ❌ قانون شرطی")
            
            # تست پیام بدون شرط
            result2 = advanced_engine.process_message('خبر عادی', test_source_id)
            if result2 and 'خبر عادی' in result2:
                results['passed'] += 1
                results['details'].append("✅ قانون شرطی: عدم اجرا صحیح")
                print("  ✅ عدم اجرای قانون شرطی")
            else:
                results['failed'] += 1
                results['details'].append("❌ قانون شرطی: اجرای غیرضروری")
                print("  ❌ اجرای غیرضروری قانون")
            
            self._cleanup_test_data(test_workflow_id)
            
        except Exception as e:
            results['failed'] += 1
            results['details'].append(f"❌ خطا در تست قوانین شرطی: {e}")
            print(f"  ❌ خطا: {e}")
        
        return results
    
    def _create_test_workflow(self) -> int:
        """ایجاد ورک فلو تست"""
        return db.create_workflow(
            name=f"Test Workflow {int(time.time())}",
            target_channel=config.MyChannel,
            description="Workflow for testing purposes"
        )
    
    def _create_test_source_channel(self, workflow_id: int) -> int:
        """ایجاد کانال منبع تست"""
        return db.add_source_channel(workflow_id, "@testchannel")
    
    def _cleanup_test_data(self, workflow_id: int):
        """پاک کردن داده‌های تست"""
        try:
            db.delete_workflow(workflow_id)
        except:
            pass
    
    def _generate_final_report(self, test_suite_results: Dict[str, Any]) -> Dict[str, Any]:
        """تولید گزارش نهایی"""
        total_passed = sum(result.get('passed', 0) for result in test_suite_results.values())
        total_failed = sum(result.get('failed', 0) for result in test_suite_results.values())
        total_tests = total_passed + total_failed
        
        success_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0
        
        print(f"\n📊 خلاصه نتایج تست:")
        print("-" * 50)
        print(f"✅ موفق: {total_passed}")
        print(f"❌ ناموفق: {total_failed}")
        print(f"📈 نرخ موفقیت: {success_rate:.1f}%")
        
        if success_rate >= 90:
            status = "🎉 عالی"
        elif success_rate >= 75:
            status = "👍 خوب"
        elif success_rate >= 50:
            status = "⚠️ قابل قبول"
        else:
            status = "❌ نیاز به بهبود"
        
        print(f"🏆 وضعیت کلی: {status}")
        
        return {
            'timestamp': datetime.now().isoformat(),
            'total_tests': total_tests,
            'passed': total_passed,
            'failed': total_failed,
            'success_rate': success_rate,
            'status': status,
            'detailed_results': test_suite_results,
            'engine_stats': advanced_engine.get_performance_stats()
        }

def main():
    """تابع اصلی"""
    print("🚀 تست سیستم پیشرفته - فاز 3")
    print("=" * 70)
    
    tester = AdvancedSystemTester()
    results = tester.run_comprehensive_tests()
    
    # ذخیره گزارش در فایل
    with open('/app/test_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 گزارش کامل در test_results.json ذخیره شد")
    print("✨ تست کامل پایان یافت!")
    
    return results

if __name__ == '__main__':
    main()