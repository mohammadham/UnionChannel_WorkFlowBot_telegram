#!/usr/bin/env python3
"""
سیستم تست فاز 4 - سیستم قالب و تگ
Phase 4 Testing System for Template and Tagging
"""

import sys
import os
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Any

# اضافه کردن مسیر src به Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from database import db
from advanced_template_engine import advanced_template_engine
from smart_tagging_system import smart_tagging_system
from template_management_system import template_management_system
from template_ui_manager import template_ui_manager

class Phase4TestSystem:
    """سیستم تست فاز 4"""
    
    def __init__(self):
        self.test_results = {
            'passed': 0,
            'failed': 0,
            'total_tests': 0,
            'details': []
        }
        
        # پیام‌های تست
        self.test_messages = [
            "خبر فوری: قیمت دلار امروز به 65000 تومان رسید",
            "آموزش برنامه‌نویسی Python برای مبتدیان - قسمت اول", 
            "گل زیبای مسی در دقیقه 89 بازی امشب",
            "کشف جدیدترین فناوری هوش مصنوعی توسط محققان MIT",
            "اطلاعیه مهم: تغییر ساعات کاری در روزهای پنج‌شنبه",
            "بررسی کامل گوشی iPhone 16 Pro Max در سال 2025"
        ]
    
    def run_comprehensive_tests(self) -> Dict[str, Any]:
        """اجرای تست‌های جامع فاز 4"""
        
        print("🎨 شروع تست‌های جامع فاز 4: سیستم قالب و تگ")
        print("=" * 70)
        
        # 1. تست موتور قالب‌دهی پیشرفته
        print("\n1️⃣ تست موتور قالب‌دهی پیشرفته:")
        self._test_template_engine()
        
        # 2. تست سیستم تگ‌گذاری هوشمند
        print("\n2️⃣ تست سیستم تگ‌گذاری هوشمند:")
        self._test_smart_tagging()
        
        # 3. تست قالب‌های آماده
        print("\n3️⃣ تست قالب‌های آماده:")
        self._test_preset_templates()
        
        # 4. تست سیستم مدیریت قالب‌ها
        print("\n4️⃣ تست سیستم مدیریت قالب‌ها:")
        self._test_template_management()
        
        # 5. تست عملکرد و سرعت
        print("\n5️⃣ تست عملکرد و سرعت:")
        self._test_performance()
        
        # 6. تست پشتیبانی از زبان فارسی
        print("\n6️⃣ تست پشتیبانی از زبان فارسی:")
        self._test_persian_support()
        
        # 7. تست رابط کاربری
        print("\n7️⃣ تست رابط کاربری:")
        self._test_user_interface()
        
        # تولید گزارش نهایی
        return self._generate_final_report()
    
    def _test_template_engine(self):
        """تست موتور قالب‌دهی"""
        
        try:
            # تست متغیرهای پیش‌تعریف شده
            variables_count = len(advanced_template_engine.variables)
            expected_min_variables = 15
            
            if variables_count >= expected_min_variables:
                self._log_success(f"متغیرهای قالب: {variables_count} متغیر (هدف: {expected_min_variables}+)")
            else:
                self._log_failure(f"تعداد متغیرها کم: {variables_count} (هدف: {expected_min_variables}+)")
            
            # تست اعمال قالب
            sample_data = {
                'source_channel': 'کانال تست',
                'target_channel': 'کانال هدف',
                'message_text': 'متن تست',
                'message_id': 12345,
                'workflow_name': 'ورک فلو تست'
            }
            
            template_before = "📰 خبر از {source_channel} در تاریخ {persian_date}"
            template_after = "منبع: {source_channel} | {target_channel}"
            
            start_time = time.time()
            result_before, result_after = advanced_template_engine.apply_template(
                template_before, template_after, sample_data
            )
            processing_time = (time.time() - start_time) * 1000
            
            if result_before and result_after:
                self._log_success(f"اعمال قالب موفق در {processing_time:.2f}ms")
            else:
                self._log_failure("خطا در اعمال قالب")
            
            # تست اعتبارسنجی قالب
            valid_template = "{source_channel} - {persian_date}"
            invalid_template = "{unknown_variable} - {unclosed_brace"
            
            is_valid, errors = advanced_template_engine.validate_template(valid_template)
            if is_valid:
                self._log_success("اعتبارسنجی قالب معتبر")
            else:
                self._log_failure(f"خطا در اعتبارسنجی قالب معتبر: {errors}")
            
            is_invalid, errors = advanced_template_engine.validate_template(invalid_template)
            if not is_invalid and len(errors) > 0:
                self._log_success("تشخیص قالب نامعتبر")
            else:
                self._log_failure("عدم تشخیص قالب نامعتبر")
                
        except Exception as e:
            self._log_failure(f"خطا در تست موتور قالب: {e}")
    
    def _test_smart_tagging(self):
        """تست سیستم تگ‌گذاری هوشمند"""
        
        try:
            # تست تشخیص موضوعات
            for message in self.test_messages[:3]:
                analysis = smart_tagging_system.analyze_content(message)
                
                if analysis['topic_tags']:
                    self._log_success(f"تشخیص موضوع: {analysis['topic_tags'][0]['tag']}")
                else:
                    self._log_failure(f"عدم تشخیص موضوع برای: {message[:30]}...")
                
                # بررسی سرعت پردازش
                if analysis['processing_time'] < 100:  # کمتر از 100ms
                    self._log_success(f"سرعت تحلیل: {analysis['processing_time']:.2f}ms")
                else:
                    self._log_failure(f"سرعت کند: {analysis['processing_time']:.2f}ms")
            
            # تست پیشنهاد هشتگ
            test_text = "خبر فوری از بازار اقتصاد: قیمت طلا افزایش یافت"
            analysis = smart_tagging_system.analyze_content(test_text)
            hashtags = smart_tagging_system.get_suggested_hashtags(analysis)
            
            if len(hashtags) >= 3:
                self._log_success(f"پیشنهاد هشتگ: {len(hashtags)} تگ")
            else:
                self._log_failure(f"تعداد هشتگ کم: {len(hashtags)}")
            
            # تست تحلیل احساسات
            positive_text = "خبر عالی و فوق‌العاده مبارک برای همه"
            positive_analysis = smart_tagging_system.analyze_content(positive_text)
            
            if positive_analysis['sentiment_tags'] and positive_analysis['sentiment_tags'][0]['tag'] == 'مثبت':
                self._log_success("تشخیص احساسات مثبت")
            else:
                self._log_failure("عدم تشخیص احساسات مثبت")
                
        except Exception as e:
            self._log_failure(f"خطا در تست تگ‌گذاری: {e}")
    
    def _test_preset_templates(self):
        """تست قالب‌های آماده"""
        
        try:
            preset_templates = advanced_template_engine.preset_templates
            
            # بررسی تعداد قالب‌های آماده
            min_expected_templates = 10
            if len(preset_templates) >= min_expected_templates:
                self._log_success(f"قالب‌های آماده: {len(preset_templates)} (هدف: {min_expected_templates}+)")
            else:
                self._log_failure(f"تعداد قالب کم: {len(preset_templates)}")
            
            # تست هر قالب آماده
            test_data = {
                'source_channel': 'کانال تست',
                'target_channel': 'کانال هدف',
                'message_text': 'متن تست',
                'message_id': 12345
            }
            
            working_templates = 0
            for template_name, template_data in preset_templates.items():
                try:
                    result_before, result_after = advanced_template_engine.apply_template(
                        template_data.get('before', ''),
                        template_data.get('after', ''),
                        test_data
                    )
                    
                    if isinstance(result_before, str) and isinstance(result_after, str):
                        working_templates += 1
                        
                except Exception:
                    continue
            
            success_rate = (working_templates / len(preset_templates)) * 100
            if success_rate >= 95:
                self._log_success(f"نرخ موفقیت قالب‌ها: {success_rate:.1f}%")
            else:
                self._log_failure(f"نرخ موفقیت پایین: {success_rate:.1f}%")
            
            # تست دسته‌بندی قالب‌ها
            categories = set()
            for template_data in preset_templates.values():
                if 'category' in template_data:
                    categories.add(template_data['category'])
            
            if len(categories) >= 5:
                self._log_success(f"دسته‌بندی قالب‌ها: {len(categories)} دسته")
            else:
                self._log_failure(f"دسته‌بندی کم: {len(categories)} دسته")
                
        except Exception as e:
            self._log_failure(f"خطا در تست قالب‌های آماده: {e}")
    
    def _test_template_management(self):
        """تست سیستم مدیریت قالب‌ها"""
        
        try:
            # تست ایجاد قالب سفارشی
            template_name = f"test_template_{int(time.time())}"
            
            template_id = template_management_system.create_custom_template(
                name=template_name,
                description="قالب تست فاز 4",
                template_before="🧪 تست {source_channel}",
                template_after="📊 {message_id}",
                category="test"
            )
            
            if template_id > 0:
                self._log_success("ایجاد قالب سفارشی")
            else:
                self._log_failure("خطا در ایجاد قالب سفارشی")
            
            # تست پیش‌نمایش قالب
            preview = template_management_system.get_template_preview(template_name)
            
            if 'final_message' in preview and 'error' not in preview:
                self._log_success("پیش‌نمایش قالب")
            else:
                self._log_failure("خطا در پیش‌نمایش قالب")
            
            # تست پیشنهادات قالب
            recommendations = template_management_system.get_template_recommendations(None)
            
            if len(recommendations) >= 3:
                self._log_success(f"پیشنهادات قالب: {len(recommendations)} پیشنهاد")
            else:
                self._log_failure(f"پیشنهادات کم: {len(recommendations)}")
            
            # پاک کردن قالب تست
            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM custom_templates WHERE name = ?", (template_name,))
            conn.commit()
            conn.close()
            
        except Exception as e:
            self._log_failure(f"خطا در تست مدیریت قالب: {e}")
    
    def _test_performance(self):
        """تست عملکرد و سرعت"""
        
        try:
            # تست سرعت پردازش قالب
            test_count = 100
            total_time = 0
            
            sample_data = {
                'source_channel': 'تست سرعت',
                'message_text': 'پیام تست سرعت',
                'message_id': 999
            }
            
            for i in range(test_count):
                start_time = time.time()
                advanced_template_engine.apply_template(
                    "📰 {source_channel} - {persian_date}",
                    "📊 {message_id}",
                    sample_data
                )
                total_time += (time.time() - start_time) * 1000
            
            avg_time = total_time / test_count
            
            # هدف: کمتر از 50ms
            if avg_time < 50:
                self._log_success(f"سرعت قالب: {avg_time:.2f}ms (هدف: <50ms)")
            else:
                self._log_failure(f"سرعت کند: {avg_time:.2f}ms")
            
            # تست سرعت تگ‌گذاری
            tagging_times = []
            
            for message in self.test_messages:
                start_time = time.time()
                smart_tagging_system.analyze_content(message)
                tagging_times.append((time.time() - start_time) * 1000)
            
            avg_tagging_time = sum(tagging_times) / len(tagging_times)
            
            if avg_tagging_time < 100:
                self._log_success(f"سرعت تگ‌گذاری: {avg_tagging_time:.2f}ms")
            else:
                self._log_failure(f"سرعت تگ‌گذاری کند: {avg_tagging_time:.2f}ms")
            
            # تست آمار عملکرد
            template_stats = advanced_template_engine.get_performance_stats()
            tagging_stats = smart_tagging_system.get_performance_stats()
            
            if template_stats and tagging_stats:
                self._log_success("سیستم آمارگیری عملکرد")
            else:
                self._log_failure("خطا در آمارگیری عملکرد")
                
        except Exception as e:
            self._log_failure(f"خطا در تست عملکرد: {e}")
    
    def _test_persian_support(self):
        """تست پشتیبانی از زبان فارسی"""
        
        try:
            # تست متن فارسی در قالب‌ها
            persian_template_before = "📰 خبر مهم از {source_channel} در تاریخ {persian_date}"
            persian_template_after = "📍 منبع: {source_channel} | کانال ما: {target_channel}"
            
            persian_data = {
                'source_channel': 'بی‌بی‌سی فارسی',
                'target_channel': 'کانال اخبار',
                'message_text': 'خبر مهم درباره اقتصاد ایران'
            }
            
            result_before, result_after = advanced_template_engine.apply_template(
                persian_template_before, persian_template_after, persian_data
            )
            
            # بررسی وجود متن فارسی در نتیجه
            if 'بی‌بی‌سی' in result_before and 'کانال' in result_after:
                self._log_success("پردازش متن فارسی در قالب")
            else:
                self._log_failure("خطا در پردازش متن فارسی")
            
            # تست تگ‌گذاری متن فارسی
            persian_message = "خبر فوری از تهران: قیمت مسکن در پایتخت افزایش یافته است"
            analysis = smart_tagging_system.analyze_content(persian_message)
            
            if analysis['topic_tags'] and any('اقتصاد' in tag['tag'] for tag in analysis['topic_tags']):
                self._log_success("تگ‌گذاری متن فارسی")
            else:
                self._log_failure("عدم تشخیص موضوع فارسی")
            
            # تست تاریخ شمسی
            sample_data = {'message_text': 'تست'}
            result_before, _ = advanced_template_engine.apply_template(
                "تاریخ: {persian_date}", "", sample_data
            )
            
            # بررسی فرمت تاریخ شمسی (1403/...)
            if '1403/' in result_before or '1404/' in result_before or '1402/' in result_before:
                self._log_success("پشتیبانی از تاریخ شمسی")
            else:
                self._log_failure("خطا در تاریخ شمسی")
                
        except Exception as e:
            self._log_failure(f"خطا در تست فارسی: {e}")
    
    def _test_user_interface(self):
        """تست رابط کاربری"""
        
        try:
            # تست منوهای اصلی
            main_menu = template_ui_manager.get_template_main_menu()
            if main_menu[0] and main_menu[1]:
                self._log_success("منوی اصلی قالب‌ها")
            else:
                self._log_failure("خطا در منوی اصلی")
            
            # تست منوی کتابخانه
            library_menu = template_ui_manager.get_template_library_menu()
            if library_menu[0] and library_menu[1]:
                self._log_success("منوی کتابخانه قالب‌ها")
            else:
                self._log_failure("خطا در منوی کتابخانه")
            
            # تست منوی ساخت قالب
            builder_menu = template_ui_manager.get_template_builder_menu(12345, 'start')
            if builder_menu[0] and builder_menu[1]:
                self._log_success("منوی ساخت قالب")
            else:
                self._log_failure("خطا در منوی ساخت قالب")
            
            # تست منوی راهنما
            help_menu = template_ui_manager.get_variables_help_menu()
            if help_menu[0] and 'source_channel' in help_menu[0]:
                self._log_success("منوی راهنمای متغیرها")
            else:
                self._log_failure("خطا در منوی راهنما")
            
            # تست جلسات کاربر
            test_user_id = 12345
            template_ui_manager.set_user_session(test_user_id, 'test_key', 'test_value')
            
            if template_ui_manager.get_user_session(test_user_id, 'test_key') == 'test_value':
                self._log_success("مدیریت جلسات کاربر")
            else:
                self._log_failure("خطا در مدیریت جلسات")
            
            template_ui_manager.clear_user_session(test_user_id)
            
        except Exception as e:
            self._log_failure(f"خطا در تست رابط کاربری: {e}")
    
    def _log_success(self, message: str):
        """ثبت تست موفق"""
        print(f"  ✅ {message}")
        self.test_results['passed'] += 1
        self.test_results['total_tests'] += 1
        self.test_results['details'].append({'status': 'passed', 'message': message})
    
    def _log_failure(self, message: str):
        """ثبت تست ناموفق"""
        print(f"  ❌ {message}")
        self.test_results['failed'] += 1
        self.test_results['total_tests'] += 1
        self.test_results['details'].append({'status': 'failed', 'message': message})
    
    def _generate_final_report(self) -> Dict[str, Any]:
        """تولید گزارش نهایی"""
        
        success_rate = (self.test_results['passed'] / self.test_results['total_tests'] * 100) if self.test_results['total_tests'] > 0 else 0
        
        print(f"\n📊 نتایج نهایی تست فاز 4:")
        print("-" * 50)
        print(f"✅ موفق: {self.test_results['passed']}")
        print(f"❌ ناموفق: {self.test_results['failed']}")
        print(f"📈 نرخ موفقیت: {success_rate:.1f}%")
        
        if success_rate >= 95:
            status = "🎉 عالی - فاز 4 آماده است!"
        elif success_rate >= 85:
            status = "👍 خوب - فاز 4 قابل قبول"
        elif success_rate >= 70:
            status = "⚠️ نیاز به بهبود"
        else:
            status = "❌ نیاز به رفع مشکلات اساسی"
        
        print(f"🏆 وضعیت: {status}")
        
        # آمار عملکرد
        template_stats = advanced_template_engine.get_performance_stats()
        tagging_stats = smart_tagging_system.get_performance_stats()
        
        print(f"\n📈 آمار عملکرد:")
        print(f"  • قالب‌های پردازش شده: {template_stats['templates_processed']}")
        print(f"  • متغیرهای در دسترس: {template_stats['available_variables']}")
        print(f"  • پیام‌های تحلیل شده: {tagging_stats['messages_analyzed']}")
        print(f"  • تگ‌های تولید شده: {tagging_stats['tags_generated']}")
        
        final_report = {
            'timestamp': datetime.now().isoformat(),
            'phase': 4,
            'feature_name': 'سیستم قالب و تگ',
            'test_results': self.test_results,
            'success_rate': success_rate,
            'status': status,
            'performance_stats': {
                'template_engine': template_stats,
                'tagging_system': tagging_stats
            }
        }
        
        return final_report

def main():
    """تابع اصلی تست فاز 4"""
    
    print("🎨 سیستم تست فاز 4: قالب و تگ")
    print("=" * 70)
    
    tester = Phase4TestSystem()
    results = tester.run_comprehensive_tests()
    
    # ذخیره گزارش
    with open('/app/phase4_test_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n💾 گزارش کامل در phase4_test_results.json ذخیره شد")
    print("✨ تست فاز 4 کامل شد!")
    
    return results

if __name__ == '__main__':
    main()