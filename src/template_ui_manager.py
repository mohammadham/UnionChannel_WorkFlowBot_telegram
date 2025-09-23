#!/usr/bin/env python3
"""
مدیریت رابط کاربری قالب‌ساز - فاز 4  
Template UI Manager with Interactive Template Builder
"""

import json
import time
from typing import Dict, List, Optional, Any, Tuple
from telepot.namedtuple import InlineKeyboardMarkup, InlineKeyboardButton

from database import db
from advanced_template_engine import advanced_template_engine
from smart_tagging_system import smart_tagging_system
from template_management_system import template_management_system

class TemplateUIManager:
    """مدیریت رابط کاربری قالب‌ساز"""
    
    def __init__(self):
        self.user_sessions = {}  # ذخیره جلسات کاربران
        
        # کتگوری‌های قالب
        self.template_categories = {
            'news': '📰 خبری',
            'technology': '💻 فناوری', 
            'business': '💼 تجاری',
            'entertainment': '🎭 سرگرمی',
            'sports': '⚽ ورزشی',
            'health': '🏥 سلامت',
            'education': '📚 آموزشی',
            'politics': '🏛 سیاسی',
            'minimal': '⚡ حداقلی',
            'professional': '💼 حرفه‌ای',
            'creative': '🎨 خلاقانه',
            'custom': '🔧 سفارشی'
        }
    
    def get_template_main_menu(self) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی اصلی قالب‌ها"""
        
        text = """🎨 *مدیریت قالب‌های پیشرفته*

🌟 ویژگی‌های فاز 4:
• ✨ 12+ قالب آماده حرفه‌ای
• 🎯 تگ‌گذاری هوشمند
• 👁 پیش‌نمایش زنده
• 📊 آنالیتیکس قالب‌ها
• 🧪 تست A/B
• 🔧 ساخت قالب سفارشی

گزینه مورد نظر را انتخاب کنید:"""

        keyboard = [
            [InlineKeyboardButton(text='🗂 کتابخانه قالب‌ها', callback_data='template_library')],
            [InlineKeyboardButton(text='🔧 ساخت قالب جدید', callback_data='create_template')],
            [InlineKeyboardButton(text='👁 پیش‌نمایش قالب', callback_data='template_preview')],
            [InlineKeyboardButton(text='📊 آنالیتیکس قالب‌ها', callback_data='template_analytics')],
            [InlineKeyboardButton(text='🧪 تست A/B قالب‌ها', callback_data='ab_testing')],
            [InlineKeyboardButton(text='🎯 پیشنهادات هوشمند', callback_data='smart_suggestions')],
            [InlineKeyboardButton(text='🔙 بازگشت به منوی اصلی', callback_data='main_menu')]
        ]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_template_library_menu(self) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی کتابخانه قالب‌ها"""
        
        # شمارش قالب‌ها در هر دسته
        preset_count = len(advanced_template_engine.preset_templates)
        custom_templates = template_management_system.get_custom_templates()
        custom_count = len(custom_templates)
        
        text = f"""🗂 *کتابخانه قالب‌ها*

📊 آمار:
• قالب‌های پیش‌ساخته: {preset_count}
• قالب‌های سفارشی: {custom_count}
• مجموع: {preset_count + custom_count}

دسته‌بندی مورد نظر را انتخاب کنید:"""

        keyboard = []
        
        # دسته‌بندی قالب‌ها
        categories = list(self.template_categories.items())
        for i in range(0, len(categories), 2):
            row = []
            for j in range(2):
                if i + j < len(categories):
                    cat_key, cat_name = categories[i + j]
                    row.append(InlineKeyboardButton(
                        text=cat_name,
                        callback_data=f'template_category_{cat_key}'
                    ))
            keyboard.append(row)
        
        keyboard.extend([
            [InlineKeyboardButton(text='🔍 جستجوی قالب', callback_data='search_templates')],
            [InlineKeyboardButton(text='⭐ محبوب‌ترین‌ها', callback_data='popular_templates')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data='template_main_menu')]
        ])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_category_templates_menu(self, category: str) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی قالب‌های یک دسته"""
        
        category_name = self.template_categories.get(category, category)
        
        # قالب‌های پیش‌ساخته در این دسته
        preset_templates = advanced_template_engine.get_templates_by_category(category)
        
        # قالب‌های سفارشی در این دسته  
        custom_templates = template_management_system.get_custom_templates(category=category)
        
        text = f"""📋 *قالب‌های {category_name}*

📊 تعداد قالب‌ها: {len(preset_templates) + len(custom_templates)}

انتخاب کنید:"""

        keyboard = []
        
        # قالب‌های پیش‌ساخته
        if preset_templates:
            keyboard.append([InlineKeyboardButton(text='📦 قالب‌های پیش‌ساخته', 
                                               callback_data=f'preset_templates_{category}')])
        
        # قالب‌های سفارشی
        if custom_templates:
            keyboard.append([InlineKeyboardButton(text='🔧 قالب‌های سفارشی',
                                               callback_data=f'custom_templates_{category}')])
        
        # اگر هیچ قالبی نداریم
        if not preset_templates and not custom_templates:
            keyboard.append([InlineKeyboardButton(text='➕ ایجاد اولین قالب',
                                               callback_data=f'create_template_{category}')])
        
        keyboard.extend([
            [InlineKeyboardButton(text='🔙 بازگشت به کتابخانه', callback_data='template_library')],
        ])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_preset_templates_list(self, category: str) -> Tuple[str, InlineKeyboardMarkup]:
        """لیست قالب‌های پیش‌ساخته"""
        
        templates = advanced_template_engine.get_templates_by_category(category)
        category_name = self.template_categories.get(category, category)
        
        text = f"""📦 *قالب‌های پیش‌ساخته {category_name}*

تعداد: {len(templates)} قالب

"""

        keyboard = []
        
        for template in templates:
            # نمایش خلاصه‌ای از قالب
            template_name = template.get('name', template['template_name'])
            description = template.get('description', '')[:50] + '...' if len(template.get('description', '')) > 50 else template.get('description', '')
            
            text += f"🔹 *{template_name}*\n"
            text += f"   {description}\n\n"
            
            keyboard.append([
                InlineKeyboardButton(text=f"👁 {template_name}", 
                                  callback_data=f'preview_template_{template["name"]}'),
                InlineKeyboardButton(text='📋', 
                                  callback_data=f'template_details_{template["name"]}')
            ])
        
        keyboard.append([InlineKeyboardButton(text='🔙 بازگشت', 
                                           callback_data=f'template_category_{category}')])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_template_preview_menu(self, template_name: str, 
                                 sample_message: str = None) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی پیش‌نمایش قالب"""
        
        # دریافت پیش‌نمایش
        preview_data = template_management_system.get_template_preview(template_name, sample_message)
        
        if 'error' in preview_data:
            return f"❌ خطا: {preview_data['error']}", InlineKeyboardMarkup(inline_keyboard=[])
        
        template_info = preview_data['template_info']
        
        text = f"""👁 *پیش‌نمایش قالب: {template_info['name']}*

📝 *توضیحات:*
{template_info['description']}

⭐ *امتیاز:* {template_info['rating']:.1f}/5.0
📊 *استفاده:* {template_info['usage_count']} بار

🎯 *نتیجه نهایی:*
━━━━━━━━━━━━━━━━━━━━
{preview_data['final_message']}
━━━━━━━━━━━━━━━━━━━━

📐 *آمار:*
• طول نهایی: {preview_data['message_length']} کاراکتر
• متغیرهای استفاده شده: {len(preview_data['variables_used'])}"""

        # اضافه کردن تگ‌های پیشنهادی
        if preview_data.get('suggested_hashtags'):
            text += f"\n\n🏷 *تگ‌های پیشنهادی:*\n{' '.join(preview_data['suggested_hashtags'][:5])}"
        
        keyboard = [
            [InlineKeyboardButton(text='🔄 تغییر پیام نمونه', callback_data=f'change_sample_{template_name}')],
            [InlineKeyboardButton(text='📊 جزئیات تحلیل', callback_data=f'analysis_details_{template_name}')],
            [InlineKeyboardButton(text='📋 اعمال در ورک فلو', callback_data=f'apply_template_{template_name}')],
            [InlineKeyboardButton(text='📤 اشتراک‌گذاری', callback_data=f'share_template_{template_name}')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data='template_library')]
        ]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_template_builder_menu(self, user_id: int, step: str = 'start') -> Tuple[str, InlineKeyboardMarkup]:
        """منوی ساخت قالب جدید"""
        
        session = self.user_sessions.get(user_id, {})
        
        if step == 'start':
            text = """🔧 *ساخت قالب جدید*

مراحل ساخت قالب:
1️⃣ انتخاب دسته‌بندی
2️⃣ تعیین نام و توضیحات
3️⃣ طراحی قالب قبل از پیام
4️⃣ طراحی قالب بعد از پیام
5️⃣ پیش‌نمایش و تست
6️⃣ ذخیره قالب

دسته‌بندی قالب را انتخاب کنید:"""

            keyboard = []
            categories = list(self.template_categories.items())
            for i in range(0, len(categories), 2):
                row = []
                for j in range(2):
                    if i + j < len(categories):
                        cat_key, cat_name = categories[i + j]
                        row.append(InlineKeyboardButton(
                            text=cat_name,
                            callback_data=f'build_category_{cat_key}_{user_id}'
                        ))
                keyboard.append(row)
            
            keyboard.append([InlineKeyboardButton(text='❌ لغو', callback_data='template_main_menu')])
            
        elif step == 'name_desc':
            category = session.get('category', '')
            category_name = self.template_categories.get(category, category)
            
            text = f"""📝 *تعیین نام و توضیحات*

دسته انتخابی: {category_name}

لطفاً نام قالب را وارد کنید:

🔸 نام باید منحصر به فرد باشد
🔸 حداکثر 50 کاراکتر
🔸 از کاراکترهای فارسی، انگلیسی و عدد استفاده کنید"""

            keyboard = [
                [InlineKeyboardButton(text='🔙 مرحله قبل', callback_data='create_template')],
                [InlineKeyboardButton(text='❌ لغو', callback_data='template_main_menu')]
            ]
            
        elif step == 'template_before':
            text = f"""🎨 *طراحی قالب قبل از پیام*

نام قالب: {session.get('name', '')}
دسته: {self.template_categories.get(session.get('category', ''), '')}

حالا قالبی که قبل از هر پیام اضافه می‌شود را طراحی کنید:

📋 *متغیرهای قابل استفاده:*
• `{{source_channel}}` - نام کانال منبع
• `{{persian_date}}` - تاریخ شمسی  
• `{{persian_timestamp}}` - زمان کامل
• `{{workflow_name}}` - نام ورک فلو
• `{{message_id}}` - شناسه پیام

🔸 اگر نیازی به قالب قبل ندارید، "رد" تایپ کنید"""

            keyboard = [
                [InlineKeyboardButton(text='📋 لیست کامل متغیرها', callback_data=f'variables_help_{user_id}')],
                [InlineKeyboardButton(text='🔙 مرحله قبل', callback_data=f'build_name_desc_{user_id}')],
                [InlineKeyboardButton(text='❌ لغو', callback_data='template_main_menu')]
            ]
            
        else:
            text = "مرحله نامعتبر"
            keyboard = [[InlineKeyboardButton(text='🔙 بازگشت', callback_data='template_main_menu')]]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_smart_suggestions_menu(self, workflow_id: int = None) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی پیشنهادات هوشمند"""
        
        # دریافت پیشنهادات
        recommendations = template_management_system.get_template_recommendations(workflow_id)
        
        text = """🎯 *پیشنهادات هوشمند قالب*

بر اساس تحلیل محتوای شما، بهترین قالب‌ها:

"""

        keyboard = []
        
        for i, rec in enumerate(recommendations[:5], 1):
            template_name = rec['template_name']
            score = rec['score']
            reason = rec['reason']
            
            text += f"{i}. **{template_name}**\n"
            text += f"   امتیاز: {score:.1f}/1.0\n"
            text += f"   دلیل: {reason}\n\n"
            
            keyboard.append([
                InlineKeyboardButton(text=f"👁 پیش‌نمایش {i}", 
                                  callback_data=f'preview_template_{template_name}'),
                InlineKeyboardButton(text=f"📋 اعمال {i}",
                                  callback_data=f'apply_template_{template_name}')
            ])
        
        keyboard.extend([
            [InlineKeyboardButton(text='🔄 به‌روزرسانی پیشنهادها', callback_data='smart_suggestions')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data='template_main_menu')]
        ])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_ab_testing_menu(self) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی تست A/B"""
        
        text = """🧪 *تست A/B قالب‌ها*

با تست A/B می‌توانید عملکرد قالب‌های مختلف را مقایسه کنید:

🔬 *فرآیند تست:*
1️⃣ انتخاب دو قالب برای مقایسه
2️⃣ تعیین مدت زمان تست
3️⃣ اجرای تست روی پیام‌های واقعی  
4️⃣ تحلیل نتایج و انتخاب برنده

📊 *معیارهای ارزیابی:*
• نرخ موفقیت پردازش
• زمان پردازش
• رضایت کاربران
• تعامل مخاطبان"""

        keyboard = [
            [InlineKeyboardButton(text='🆕 شروع تست جدید', callback_data='new_ab_test')],
            [InlineKeyboardButton(text='📊 مشاهده تست‌های فعال', callback_data='active_ab_tests')],
            [InlineKeyboardButton(text='📈 نتایج تست‌های قبلی', callback_data='ab_test_results')],
            [InlineKeyboardButton(text='📖 راهنمای تست A/B', callback_data='ab_test_guide')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data='template_main_menu')]
        ]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_template_analytics_menu(self) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی آنالیتیکس قالب‌ها"""
        
        # دریافت آمار کلی
        analytics = template_management_system.get_template_analytics(days=30)
        
        total_usage = sum(template['total_messages'] for template in analytics['summary'])
        avg_success = sum(template['avg_success_rate'] for template in analytics['summary']) / len(analytics['summary']) if analytics['summary'] else 0
        
        text = f"""📊 *آنالیتیکس قالب‌ها (30 روز گذشته)*

📈 *آمار کلی:*
• کل استفاده‌ها: {total_usage:,} پیام
• میانگین نرخ موفقیت: {avg_success:.1f}%
• تعداد قالب‌های فعال: {len(analytics['summary'])}

🏆 *پرکاربردترین قالب‌ها:*"""

        keyboard = []
        
        # نمایش 5 قالب برتر
        for i, template in enumerate(analytics['summary'][:5], 1):
            text += f"\n{i}. {template['template_name']}"
            text += f"\n   📊 {template['total_messages']} استفاده"
            text += f"\n   ✅ {template['avg_success_rate']:.1f}% موفقیت\n"
            
            keyboard.append([
                InlineKeyboardButton(text=f"📊 جزئیات {template['template_name']}", 
                                  callback_data=f'template_details_{template["template_name"]}')
            ])
        
        keyboard.extend([
            [InlineKeyboardButton(text='📈 گزارش تفصیلی', callback_data='detailed_analytics')],
            [InlineKeyboardButton(text='📊 مقایسه قالب‌ها', callback_data='compare_templates')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data='template_main_menu')]
        ])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def set_user_session(self, user_id: int, key: str, value: Any):
        """تنظیم مقدار جلسه کاربر"""
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {}
        self.user_sessions[user_id][key] = value
    
    def get_user_session(self, user_id: int, key: str = None):
        """دریافت مقدار جلسه کاربر"""
        if key:
            return self.user_sessions.get(user_id, {}).get(key)
        return self.user_sessions.get(user_id, {})
    
    def clear_user_session(self, user_id: int):
        """پاک کردن جلسه کاربر"""
        if user_id in self.user_sessions:
            del self.user_sessions[user_id]
    
    def get_variables_help_menu(self) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی راهنما متغیرها"""
        
        text = """📋 *راهنمای متغیرهای قالب*

🏷 *اطلاعات کانال:*
• `{source_channel}` - نام کانال منبع
• `{target_channel}` - نام کانال هدف
• `{source_channel_id}` - شناسه کانال منبع

⏰ *اطلاعات زمان:*
• `{persian_date}` - تاریخ شمسی (1403/06/02)
• `{persian_timestamp}` - زمان کامل شمسی
• `{time}` - ساعت (14:30)
• `{persian_day_name}` - نام روز (دوشنبه)

📧 *اطلاعات پیام:*
• `{message_id}` - شناسه پیام
• `{message_length}` - طول پیام
• `{word_count}` - تعداد کلمات

⚙️ *اطلاعات سیستم:*
• `{workflow_name}` - نام ورک فلو
• `{processing_time}` - زمان پردازش
• `{bot_name}` - نام ربات

🎛 *متغیرهای سفارشی:*
• `{custom_var_1}` - متغیر سفارشی 1
• `{custom_var_2}` - متغیر سفارشی 2
• `{custom_var_3}` - متغیر سفارشی 3"""

        keyboard = [
            [InlineKeyboardButton(text='💡 نمونه‌های کاربردی', callback_data='template_examples')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data='create_template')]
        ]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)

# نمونه سازی کلاس
template_ui_manager = TemplateUIManager()