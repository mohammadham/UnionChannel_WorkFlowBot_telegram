#!/usr/bin/env python3
"""
موتور قالب‌دهی پیشرفته - فاز 4
Advanced Template Engine with variable substitution and Persian date support
"""

import re
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
import jdatetime  # Persian date library
from functools import lru_cache

class AdvancedTemplateEngine:
    """موتور قالب‌دهی پیشرفته"""
    
    def __init__(self):
        # متغیرهای پیش‌تعریف شده
        self.variables = {
            # اطلاعات کانال
            '{source_channel}': 'نام کانال منبع',
            '{source_channel_id}': 'شناسه کانال منبع', 
            '{target_channel}': 'نام کانال هدف',
            '{target_channel_id}': 'شناسه کانال هدف',
            
            # اطلاعات زمان
            '{timestamp}': 'زمان فعلی (میلادی)',
            '{persian_timestamp}': 'زمان فعلی (شمسی)',
            '{date}': 'تاریخ میلادی',
            '{persian_date}': 'تاریخ شمسی',
            '{time}': 'ساعت فعلی',
            '{day_name}': 'نام روز هفته',
            '{persian_day_name}': 'نام روز هفته فارسی',
            
            # اطلاعات پیام
            '{message_id}': 'شناسه پیام',
            '{message_length}': 'طول پیام',
            '{word_count}': 'تعداد کلمات',
            '{line_count}': 'تعداد خطوط',
            
            # اطلاعات ورک فلو
            '{workflow_name}': 'نام ورک فلو',
            '{workflow_id}': 'شناسه ورک فلو',
            '{rule_count}': 'تعداد قوانین اعمال شده',
            '{processing_time}': 'زمان پردازش (میلی‌ثانیه)',
            
            # متغیرهای سفارشی
            '{custom_var_1}': 'متغیر سفارشی ۱',
            '{custom_var_2}': 'متغیر سفارشی ۲',
            '{custom_var_3}': 'متغیر سفارشی ۳',
            
            # آمار و اطلاعات
            '{total_messages}': 'کل پیام‌های پردازش شده',
            '{success_rate}': 'نرخ موفقیت',
            '{bot_name}': 'نام ربات'
        }
        
        # قالب‌های آماده
        self.preset_templates = self._init_preset_templates()
        
        # کش برای قالب‌های کامپایل شده
        self._template_cache = {}
        
        # تنظیمات عملکرد
        self.performance_stats = {
            'templates_processed': 0,
            'cache_hits': 0,
            'total_processing_time': 0
        }
    
    def _init_preset_templates(self) -> Dict[str, Dict]:
        """ایجاد قالب‌های پیش‌ساخته"""
        return {
            'news_channel': {
                'name': '📰 کانال خبری',
                'description': 'قالب برای کانال‌های خبری',
                'before': '📰 *خبر از {source_channel}*\n⏰ {persian_timestamp}\n📅 {persian_date}\n\n',
                'after': '\n\n📍 منبع: {source_channel}\n🔗 کانال ما: {target_channel}\n📊 پیام #{message_id}',
                'category': 'news'
            },
            'tech_channel': {
                'name': '💻 کانال فناوری',
                'description': 'قالب برای اخبار فناوری',
                'before': '💻 *اخبار فناوری*\n🚀 {source_channel}\n📅 {persian_date}\n\n',
                'after': '\n\n#فناوری #تکنولوژی #نوآوری\n🔗 @{target_channel}',
                'category': 'technology'
            },
            'business_channel': {
                'name': '💼 کانال کسب و کار',
                'description': 'قالب برای اخبار اقتصادی',
                'before': '💼 *اخبار کسب و کار*\n📈 از {source_channel}\n🕐 {time}\n\n',
                'after': '\n\n#کسب_و_کار #اقتصاد #بازار\n📱 کانال ما: {target_channel}',
                'category': 'business'
            },
            'entertainment_channel': {
                'name': '🎭 کانال سرگرمی',
                'description': 'قالب برای محتوای سرگرمی',
                'before': '🎭 *سرگرمی و تفریح*\n✨ {source_channel}\n📆 {persian_day_name}\n\n',
                'after': '\n\n#سرگرمی #تفریح #فان\n🔔 @{target_channel}',
                'category': 'entertainment'
            },
            'sports_channel': {
                'name': '⚽ کانال ورزشی',
                'description': 'قالب برای اخبار ورزشی',
                'before': '⚽ *اخبار ورزشی*\n🏆 {source_channel}\n⏰ {persian_timestamp}\n\n',
                'after': '\n\n#ورزش #فوتبال #المپیک\n📢 {target_channel}',
                'category': 'sports'
            },
            'health_channel': {
                'name': '🏥 کانال سلامت',
                'description': 'قالب برای اطلاعات پزشکی',
                'before': '🏥 *سلامت و پزشکی*\n👨‍⚕️ منبع: {source_channel}\n📅 {persian_date}\n\n',
                'after': '\n\n#سلامت #پزشکی #بهداشت\n💊 @{target_channel}',
                'category': 'health'
            },
            'educational_channel': {
                'name': '📚 کانال آموزشی',
                'description': 'قالب برای محتوای آموزشی',
                'before': '📚 *محتوای آموزشی*\n🎓 از {source_channel}\n📖 {persian_day_name}\n\n',
                'after': '\n\n#آموزش #علم #دانش\n🔔 کانال آموزشی: {target_channel}',
                'category': 'education'
            },
            'political_channel': {
                'name': '🏛 کانال سیاسی',
                'description': 'قالب برای اخبار سیاسی',
                'before': '🏛 *اخبار سیاسی*\n📊 {source_channel}\n🗓 {persian_date}\n\n',
                'after': '\n\n#سیاست #اخبار #تحلیل\n📺 {target_channel}',
                'category': 'politics'
            },
            'minimal': {
                'name': '⚡ حداقلی',
                'description': 'قالب ساده و مینیمال',
                'before': '',
                'after': '\n\n📍 {source_channel}',
                'category': 'minimal'
            },
            'professional': {
                'name': '💼 حرفه‌ای',
                'description': 'قالب رسمی و حرفه‌ای',
                'before': '📋 *گزارش*\n🏢 منبع: {source_channel}\n📅 {persian_date} - {time}\n\n',
                'after': '\n\n━━━━━━━━━━━━━━━\n📊 کانال رسمی: {target_channel}\n🆔 شناسه پیام: #{message_id}',
                'category': 'professional'
            },
            'creative': {
                'name': '🎨 خلاقانه',
                'description': 'قالب خلاقانه با ایموجی',
                'before': '✨ {source_channel} ✨\n🌟 {persian_day_name} 🌟\n🎯 ویژه شما 🎯\n\n',
                'after': '\n\n🔥 نمیسه نادیده گرفت! 🔥\n💎 @{target_channel} 💎\n⭐ #{message_id} ⭐',
                'category': 'creative'
            },
            'formal_news': {
                'name': '📺 خبری رسمی',
                'description': 'قالب خبری رسمی رسانه‌ای',
                'before': '🔴 *گزارش خبری*\n📺 شبکه {source_channel}\n📅 {persian_date} | ⏰ {time}\n━━━━━━━━━━━━━━━\n\n',
                'after': '\n\n━━━━━━━━━━━━━━━\n📡 پخش زنده از {target_channel}\n📊 آمار: {total_messages} پیام\n🆔 کد خبر: #{message_id}',
                'category': 'formal_news'
            }
        }
    
    def apply_template(self, template_before: str, template_after: str, 
                      message_data: Dict[str, Any]) -> Tuple[str, str]:
        """
        اعمال قالب روی پیام
        
        Args:
            template_before: قالب قبل از پیام
            template_after: قالب بعد از پیام  
            message_data: داده‌های پیام برای جایگزینی
            
        Returns:
            Tuple[processed_before, processed_after]
        """
        start_time = time.time()
        
        try:
            # پردازش قالب قبل
            processed_before = self._process_template(template_before, message_data)
            
            # پردازش قالب بعد
            processed_after = self._process_template(template_after, message_data)
            
            # آمارگیری
            processing_time = (time.time() - start_time) * 1000  # میلی‌ثانیه
            self.performance_stats['templates_processed'] += 1
            self.performance_stats['total_processing_time'] += processing_time
            
            return processed_before, processed_after
            
        except Exception as e:
            # در صورت خطا، قالب اصلی را برگردان
            return template_before, template_after
    
    def _process_template(self, template: str, message_data: Dict[str, Any]) -> str:
        """پردازش یک قالب و جایگزینی متغیرها"""
        
        if not template or not isinstance(template, str):
            return template or ""
        
        # بررسی کش
        cache_key = hash(template + str(sorted(message_data.items())))
        if cache_key in self._template_cache:
            self.performance_stats['cache_hits'] += 1
            return self._template_cache[cache_key]
        
        processed = template
        
        # جایگزینی متغیرها
        variable_values = self._generate_variable_values(message_data)
        
        for variable, value in variable_values.items():
            if variable in processed:
                processed = processed.replace(variable, str(value))
        
        # ذخیره در کش
        self._template_cache[cache_key] = processed
        
        return processed
    
    def _generate_variable_values(self, message_data: Dict[str, Any]) -> Dict[str, str]:
        """تولید مقادیر متغیرها"""
        
        now = datetime.now()
        persian_now = jdatetime.datetime.now()
        
        # نقشه نام‌های روزهای هفته
        persian_days = {
            0: 'دوشنبه', 1: 'سه‌شنبه', 2: 'چهارشنبه', 3: 'پنج‌شنبه',
            4: 'جمعه', 5: 'شنبه', 6: 'یکشنبه'
        }
        
        return {
            # اطلاعات کانال
            '{source_channel}': message_data.get('source_channel', 'نامشخص'),
            '{source_channel_id}': str(message_data.get('source_channel_id', '')),
            '{target_channel}': message_data.get('target_channel', 'نامشخص'),
            '{target_channel_id}': str(message_data.get('target_channel_id', '')),
            
            # اطلاعات زمان
            '{timestamp}': now.strftime('%Y-%m-%d %H:%M:%S'),
            '{persian_timestamp}': persian_now.strftime('%Y/%m/%d %H:%M:%S'),
            '{date}': now.strftime('%Y-%m-%d'),
            '{persian_date}': persian_now.strftime('%Y/%m/%d'),
            '{time}': now.strftime('%H:%M'),
            '{day_name}': now.strftime('%A'),
            '{persian_day_name}': persian_days.get(now.weekday(), 'نامشخص'),
            
            # اطلاعات پیام
            '{message_id}': str(message_data.get('message_id', 0)),
            '{message_length}': str(len(message_data.get('message_text', ''))),
            '{word_count}': str(len(message_data.get('message_text', '').split())),
            '{line_count}': str(len(message_data.get('message_text', '').splitlines())),
            
            # اطلاعات ورک فلو
            '{workflow_name}': message_data.get('workflow_name', 'نامشخص'),
            '{workflow_id}': str(message_data.get('workflow_id', '')),
            '{rule_count}': str(message_data.get('rule_count', 0)),
            '{processing_time}': f"{message_data.get('processing_time', 0):.2f}",
            
            # متغیرهای سفارشی
            '{custom_var_1}': message_data.get('custom_var_1', ''),
            '{custom_var_2}': message_data.get('custom_var_2', ''),
            '{custom_var_3}': message_data.get('custom_var_3', ''),
            
            # آمار
            '{total_messages}': str(message_data.get('total_messages', 0)),
            '{success_rate}': f"{message_data.get('success_rate', 0):.1f}%",
            '{bot_name}': message_data.get('bot_name', 'ربات هوشمند')
        }
    
    def get_preset_template(self, template_name: str) -> Optional[Dict]:
        """دریافت قالب آماده"""
        return self.preset_templates.get(template_name)
    
    def get_templates_by_category(self, category: str) -> List[Dict]:
        """دریافت قالب‌ها بر اساس دسته‌بندی"""
        return [
            {'name': name, **template} 
            for name, template in self.preset_templates.items()
            if template.get('category') == category
        ]
    
    def validate_template(self, template: str) -> Tuple[bool, List[str]]:
        """اعتبارسنجی قالب"""
        errors = []
        
        if not template:
            return True, []
        
        # بررسی متغیرهای نامعتبر
        variables_in_template = re.findall(r'\{[^}]+\}', template)
        valid_variables = set(self.variables.keys())
        
        for var in variables_in_template:
            if var not in valid_variables:
                errors.append(f"متغیر نامعتبر: {var}")
        
        # بررسی آکولاد باز نشده
        open_braces = template.count('{')
        close_braces = template.count('}')
        
        if open_braces != close_braces:
            errors.append("تعداد آکولادهای باز و بسته برابر نیست")
        
        return len(errors) == 0, errors
    
    def preview_template(self, template_before: str, template_after: str, 
                        sample_message: str = "نمونه متن پیام") -> Dict[str, Any]:
        """پیش‌نمایش قالب با داده‌های نمونه"""
        
        sample_data = {
            'source_channel': 'کانال نمونه',
            'target_channel': 'کانال من',
            'message_text': sample_message,
            'message_id': 12345,
            'workflow_name': 'ورک فلو تست',
            'rule_count': 3,
            'processing_time': 25.5
        }
        
        # اعمال قالب
        processed_before, processed_after = self.apply_template(
            template_before, template_after, sample_data
        )
        
        # ساخت نتیجه نهایی
        final_message = processed_before + sample_message + processed_after
        
        return {
            'original_message': sample_message,
            'template_before': template_before,
            'template_after': template_after,
            'processed_before': processed_before,
            'processed_after': processed_after,
            'final_message': final_message,
            'message_length': len(final_message),
            'variables_used': self._find_variables_in_templates(template_before + template_after)
        }
    
    def _find_variables_in_templates(self, template: str) -> List[str]:
        """یافتن متغیرهای استفاده شده در قالب"""
        return re.findall(r'\{[^}]+\}', template)
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """دریافت آمار عملکرد"""
        total_time = self.performance_stats['total_processing_time']
        total_processed = self.performance_stats['templates_processed']
        
        avg_time = (total_time / total_processed) if total_processed > 0 else 0
        cache_hit_rate = (self.performance_stats['cache_hits'] / total_processed * 100) if total_processed > 0 else 0
        
        return {
            'templates_processed': total_processed,
            'cache_hits': self.performance_stats['cache_hits'],
            'cache_hit_rate': f"{cache_hit_rate:.1f}%",
            'average_processing_time': f"{avg_time:.2f}ms",
            'total_processing_time': f"{total_time:.2f}ms",
            'preset_templates_count': len(self.preset_templates),
            'available_variables': len(self.variables)
        }
    
    def clear_cache(self):
        """پاک کردن کش قالب‌ها"""
        self._template_cache.clear()
    
    def export_template(self, template_name: str) -> Optional[str]:
        """صادرات قالب به فرمت JSON"""
        template = self.get_preset_template(template_name)
        if template:
            return json.dumps(template, ensure_ascii=False, indent=2)
        return None
    
    def import_template(self, template_json: str, template_name: str) -> bool:
        """واردات قالب از JSON"""
        try:
            template_data = json.loads(template_json)
            required_fields = ['name', 'description', 'before', 'after']
            
            if all(field in template_data for field in required_fields):
                self.preset_templates[template_name] = template_data
                return True
        except:
            pass
        
        return False

# نمونه سازی کلاس
advanced_template_engine = AdvancedTemplateEngine()