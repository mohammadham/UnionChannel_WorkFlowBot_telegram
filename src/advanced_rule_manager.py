#!/usr/bin/env python3
"""
مدیریت قوانین پیشرفته - فاز 3
Advanced Rule Management System
"""

import json
from typing import Dict, List, Optional, Any
from telepot.namedtuple import InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from advanced_rule_engine import RulePriority, advanced_engine

class AdvancedRuleManager:
    """مدیریت قوانین پیشرفته"""
    
    def __init__(self):
        self.rule_templates = self._init_rule_templates()
    
    def _init_rule_templates(self) -> Dict[str, Dict]:
        """قالب‌های آماده قوانین"""
        return {
            'block_spam': {
                'name': '🚫 بلاک اسپم',
                'description': 'بلاک کردن پیام‌های اسپم',
                'rule_type': 'smart_filter',
                'rule_data': {
                    'spam_score_threshold': 0.7,
                    'priority': RulePriority.HIGH
                }
            },
            'persian_only': {
                'name': '🇮🇷 فقط فارسی',
                'description': 'بلاک پیام‌های غیرفارسی',
                'rule_type': 'smart_filter',
                'rule_data': {
                    'persian_ratio': 0.6,
                    'priority': RulePriority.NORMAL
                }
            },
            'remove_phone_numbers': {
                'name': '📱 حذف شماره تلفن',
                'description': 'حذف شماره‌های تلفن از پیام‌ها',
                'rule_type': 'advanced_regex',
                'rule_data': {
                    'action': 'remove',
                    'patterns': [{'pattern_name': 'phone_numbers'}],
                    'priority': RulePriority.NORMAL
                }
            },
            'block_external_links': {
                'name': '🔗 بلاک لینک‌های خارجی',
                'description': 'بلاک لینک‌های خارج از تلگرام',
                'rule_type': 'advanced_regex',
                'rule_data': {
                    'action': 'block',
                    'patterns': [{'pattern_name': 'urls'}],
                    'priority': RulePriority.HIGH
                }
            },
            'auto_tag_news': {
                'name': '#️⃣ تگ خودکار اخبار',
                'description': 'اضافه کردن تگ برای اخبار',
                'rule_type': 'add_tags',
                'rule_data': {
                    'tag_rules': [{
                        'keywords': ['خبر', 'اخبار', 'گزارش', 'breaking'],
                        'tag': 'اخبار',
                        'use_regex': False
                    }],
                    'priority': RulePriority.LOW
                }
            },
            'conditional_replace': {
                'name': '🔄 جایگزینی شرطی',
                'description': 'جایگزینی بر اساس شرایط',
                'rule_type': 'conditional',
                'rule_data': {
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
            }
        }
    
    def get_advanced_rules_menu(self, source_id: int) -> tuple[str, InlineKeyboardMarkup]:
        """منوی قوانین پیشرفته"""
        rules = db.get_channel_rules(source_id)
        
        text = f"⚙️ *قوانین پیشرفته*\n\n"
        text += f"📊 تعداد قوانین فعال: {len(rules)}\n\n"
        
        keyboard = [
            [InlineKeyboardButton(text='➕ افزودن قانون سریع', callback_data=f'quick_rule_{source_id}')],
            [InlineKeyboardButton(text='🧪 قالب‌های آماده', callback_data=f'rule_templates_{source_id}')],
            [InlineKeyboardButton(text='🎯 قانون پیشرفته سفارشی', callback_data=f'custom_advanced_rule_{source_id}')],
            [InlineKeyboardButton(text='📊 آمار عملکرد قوانین', callback_data=f'rule_stats_{source_id}')],
            [InlineKeyboardButton(text='🐛 Debug قوانین', callback_data=f'debug_rules_{source_id}')],
            [InlineKeyboardButton(text='🔧 مدیریت اولویت‌ها', callback_data=f'manage_priorities_{source_id}')]
        ]
        
        if rules:
            text += "*قوانین موجود:*\n"
            for i, rule in enumerate(rules, 1):
                rule_data = rule.get('rule_data', {})
                priority = rule_data.get('priority', RulePriority.NORMAL)
                priority_emoji = self._get_priority_emoji(priority)
                
                text += f"{i}. {priority_emoji} {rule['rule_type']} (ID: {rule['id']})\n"
            
            keyboard.append([InlineKeyboardButton(text='📝 ویرایش قوانین موجود', 
                                                callback_data=f'edit_existing_rules_{source_id}')])
        
        keyboard.append([InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'source_detail_{source_id}')])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_rule_templates_menu(self, source_id: int) -> tuple[str, InlineKeyboardMarkup]:
        """منوی قالب‌های آماده"""
        text = "🧪 *قالب‌های آماده قوانین*\n\n"
        text += "قالب مورد نظر را انتخاب کنید:\n\n"
        
        keyboard = []
        
        for template_key, template in self.rule_templates.items():
            text += f"• {template['name']}\n  {template['description']}\n\n"
            keyboard.append([
                InlineKeyboardButton(
                    text=template['name'],
                    callback_data=f'apply_template_{template_key}_{source_id}'
                )
            ])
        
        keyboard.append([InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'advanced_rules_{source_id}')])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_quick_rule_menu(self, source_id: int) -> tuple[str, InlineKeyboardMarkup]:
        """منوی قوانین سریع"""
        text = "⚡ *افزودن قانون سریع*\n\n"
        text += "نوع قانون مورد نظر را انتخاب کنید:\n\n"
        
        keyboard = [
            [InlineKeyboardButton(text='🚫 بلاک کلمه/عبارت', callback_data=f'quick_block_{source_id}')],
            [InlineKeyboardButton(text='🔄 جایگزین کلمه', callback_data=f'quick_replace_{source_id}')],
            [InlineKeyboardButton(text='🗑 حذف کلمه/عبارت', callback_data=f'quick_remove_{source_id}')],
            [InlineKeyboardButton(text='#️⃣ افزودن تگ', callback_data=f'quick_tag_{source_id}')],
            [InlineKeyboardButton(text='🔗 بلاک لینک‌ها', callback_data=f'quick_link_block_{source_id}')],
            [InlineKeyboardButton(text='📱 حذف شماره تلفن', callback_data=f'quick_phone_remove_{source_id}')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'advanced_rules_{source_id}')]
        ]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_priority_management_menu(self, source_id: int) -> tuple[str, InlineKeyboardMarkup]:
        """منوی مدیریت اولویت‌ها"""
        rules = db.get_channel_rules(source_id)
        
        text = "🔧 *مدیریت اولویت قوانین*\n\n"
        text += "سطوح اولویت:\n"
        text += "🔴 بحرانی (1) - اول اجرا می‌شود\n"
        text += "🟠 بالا (2)\n"
        text += "🟡 معمولی (3)\n"
        text += "🟢 پایین (4) - آخر اجرا می‌شود\n\n"
        
        if not rules:
            text += "هیچ قانونی برای تنظیم اولویت وجود ندارد."
            keyboard = [[InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'advanced_rules_{source_id}')]]
        else:
            text += "*قوانین موجود:*\n"
            keyboard = []
            
            for rule in rules:
                rule_data = rule.get('rule_data', {})
                priority = rule_data.get('priority', RulePriority.NORMAL)
                priority_text = self._get_priority_text(priority)
                
                text += f"• {rule['rule_type']} (ID: {rule['id']}) - {priority_text}\n"
                keyboard.append([
                    InlineKeyboardButton(
                        text=f"🔧 {rule['rule_type']} - {priority_text}",
                        callback_data=f'edit_priority_{rule["id"]}_{source_id}'
                    )
                ])
            
            keyboard.append([InlineKeyboardButton(text='🔄 مرتب‌سازی خودکار', 
                                                callback_data=f'auto_sort_priorities_{source_id}')])
            keyboard.append([InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'advanced_rules_{source_id}')])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_rule_statistics_menu(self, source_id: int) -> tuple[str, InlineKeyboardMarkup]:
        """منوی آمار قوانین"""
        # در اینجا باید از advanced_debugger استفاده کنیم
        from advanced_debugger import advanced_debugger
        
        analysis = advanced_debugger.analyze_rule_effectiveness(source_id)
        
        text = "📊 *آمار عملکرد قوانین*\n\n"
        
        if analysis['rule_effectiveness']:
            text += f"📈 تعداد قوانین تحلیل شده: {analysis['summary']['total_rules_analyzed']}\n"
            text += f"⭐ میانگین نرخ موفقیت: {analysis['summary']['average_success_rate']:.2%}\n\n"
            
            text += "*بهترین قوانین:*\n"
            top_rules = sorted(analysis['rule_effectiveness'], 
                             key=lambda x: x['success_rate'], reverse=True)[:5]
            
            for i, rule in enumerate(top_rules, 1):
                text += f"{i}. {rule['rule_type']} - {rule['success_rate']:.1%} موفقیت\n"
                text += f"   ({rule['applications']} اجرا، {rule['blocks']} بلاک)\n"
        else:
            text += "هنوز آماری برای این کانال ثبت نشده است."
        
        keyboard = [
            [InlineKeyboardButton(text='🔄 به‌روزرسانی آمار', callback_data=f'rule_stats_{source_id}')],
            [InlineKeyboardButton(text='📥 گزارش کامل', callback_data=f'detailed_report_{source_id}')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'advanced_rules_{source_id}')]
        ]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def apply_rule_template(self, template_key: str, source_id: int) -> bool:
        """اعمال قالب آماده قانون"""
        if template_key not in self.rule_templates:
            return False
        
        template = self.rule_templates[template_key]
        
        try:
            rule_id = db.add_channel_rule(
                source_id,
                template['rule_type'],
                template['rule_data']
            )
            return rule_id > 0
        except Exception:
            return False
    
    def create_quick_block_rule(self, source_id: int, keyword: str, use_regex: bool = False) -> int:
        """ایجاد قانون بلاک سریع"""
        rule_data = {
            'patterns': [{
                'text': keyword,
                'use_regex': use_regex
            }],
            'priority': RulePriority.HIGH
        }
        
        return db.add_channel_rule(source_id, 'block_if_contains', rule_data)
    
    def create_quick_replace_rule(self, source_id: int, old_text: str, new_text: str, 
                                 case_sensitive: bool = False, use_regex: bool = False) -> int:
        """ایجاد قانون جایگزینی سریع"""
        rule_data = {
            'replacements': [{
                'old': old_text,
                'new': new_text,
                'case_sensitive': case_sensitive,
                'use_regex': use_regex
            }],
            'priority': RulePriority.NORMAL
        }
        
        return db.add_channel_rule(source_id, 'replace', rule_data)
    
    def create_quick_tag_rule(self, source_id: int, keywords: List[str], tag: str) -> int:
        """ایجاد قانون تگ سریع"""
        rule_data = {
            'tag_rules': [{
                'keywords': keywords,
                'tag': tag,
                'use_regex': False
            }],
            'priority': RulePriority.LOW
        }
        
        return db.add_channel_rule(source_id, 'add_tags', rule_data)
    
    def create_phone_removal_rule(self, source_id: int) -> int:
        """ایجاد قانون حذف شماره تلفن"""
        rule_data = {
            'action': 'remove',
            'patterns': [{'pattern_name': 'phone_numbers'}],
            'priority': RulePriority.NORMAL
        }
        
        return db.add_channel_rule(source_id, 'advanced_regex', rule_data)
    
    def create_link_block_rule(self, source_id: int, block_external: bool = True, 
                              block_telegram: bool = False) -> int:
        """ایجاد قانون بلاک لینک سریع"""
        patterns = []
        
        if block_external:
            patterns.append({'pattern_name': 'urls'})
        
        if block_telegram:
            patterns.append({'pattern_name': 'telegram_links'})
        
        rule_data = {
            'action': 'block',
            'patterns': patterns,
            'priority': RulePriority.HIGH
        }
        
        return db.add_channel_rule(source_id, 'advanced_regex', rule_data)
    
    def update_rule_priority(self, rule_id: int, new_priority: int) -> bool:
        """به‌روزرسانی اولویت قانون"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # دریافت قانون فعلی
            cursor.execute("SELECT rule_data FROM channel_rules WHERE id = ?", (rule_id,))
            row = cursor.fetchone()
            
            if not row:
                return False
            
            rule_data = json.loads(row[0])
            rule_data['priority'] = new_priority
            
            # به‌روزرسانی
            cursor.execute(
                "UPDATE channel_rules SET rule_data = ? WHERE id = ?",
                (json.dumps(rule_data, ensure_ascii=False), rule_id)
            )
            
            success = cursor.rowcount > 0
            conn.commit()
            return success
            
        except Exception:
            return False
        finally:
            conn.close()
    
    def auto_sort_rule_priorities(self, source_id: int) -> bool:
        """مرتب‌سازی خودکار اولویت قوانین"""
        rules = db.get_channel_rules(source_id)
        
        if not rules:
            return False
        
        # الگوریتم مرتب‌سازی خودکار
        type_priorities = {
            'block_if_contains': RulePriority.CRITICAL,
            'block_links': RulePriority.CRITICAL,
            'smart_filter': RulePriority.HIGH,
            'advanced_regex': RulePriority.HIGH,
            'conditional': RulePriority.NORMAL,
            'replace': RulePriority.NORMAL,
            'remove_text': RulePriority.NORMAL,
            'add_tags': RulePriority.LOW
        }
        
        success_count = 0
        
        for rule in rules:
            rule_type = rule['rule_type']
            suggested_priority = type_priorities.get(rule_type, RulePriority.NORMAL)
            
            if self.update_rule_priority(rule['id'], suggested_priority):
                success_count += 1
        
        return success_count > 0
    
    def _get_priority_emoji(self, priority: int) -> str:
        """دریافت ایموجی اولویت"""
        emoji_map = {
            RulePriority.CRITICAL: '🔴',
            RulePriority.HIGH: '🟠',
            RulePriority.NORMAL: '🟡',
            RulePriority.LOW: '🟢'
        }
        return emoji_map.get(priority, '🟡')
    
    def _get_priority_text(self, priority: int) -> str:
        """دریافت متن اولویت"""
        text_map = {
            RulePriority.CRITICAL: '🔴 بحرانی',
            RulePriority.HIGH: '🟠 بالا',
            RulePriority.NORMAL: '🟡 معمولی',
            RulePriority.LOW: '🟢 پایین'
        }
        return text_map.get(priority, '🟡 معمولی')
    
    def get_predefined_patterns_menu(self) -> tuple[str, InlineKeyboardMarkup]:
        """منوی الگوهای پیش‌تعریف شده"""
        text = "🎯 *الگوهای Regex پیش‌تعریف شده*\n\n"
        
        keyboard = []
        
        for pattern_key, pattern_info in advanced_engine.predefined_patterns.items():
            text += f"• `{pattern_key}`\n  {pattern_info['description']}\n\n"
            keyboard.append([
                InlineKeyboardButton(
                    text=f"📋 {pattern_info['description']}",
                    callback_data=f'pattern_info_{pattern_key}'
                )
            ])
        
        keyboard.append([InlineKeyboardButton(text='🔙 بازگشت', callback_data='main_menu')])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)

# نمونه سازی کلاس
advanced_rule_manager = AdvancedRuleManager()