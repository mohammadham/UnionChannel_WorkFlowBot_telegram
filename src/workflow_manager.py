import json
from typing import Dict, List, Optional, Tuple
from telepot.namedtuple import InlineKeyboardMarkup, InlineKeyboardButton
from database import db
from rule_engine import rule_engine
from channel_validator import channel_validator

# Import فاز 4 components
try:
    from template_ui_manager import template_ui_manager
    from advanced_rule_manager import advanced_rule_manager
    PHASE4_AVAILABLE = True
except ImportError:
    PHASE4_AVAILABLE = False

class WorkflowManager:
    """مدیریت رابط کاربری ورک فلوها"""
    
    def __init__(self):
        self.user_states = {}  # ذخیره وضعیت کاربران
    
    def get_main_menu(self) -> InlineKeyboardMarkup:
        """منوی اصلی مدیریت ورک فلوها"""
        keyboard = [
            [InlineKeyboardButton(text='🔄 مدیریت ورک فلوها', callback_data='workflows_list')],
            [InlineKeyboardButton(text='➕ ایجاد ورک فلو جدید', callback_data='create_workflow')]
        ]
        
        # فاز 4: قالب‌ها و تگ‌گذاری
        if PHASE4_AVAILABLE:
            keyboard.append([InlineKeyboardButton(text='🎨 مدیریت قالب‌ها (فاز 4)', callback_data='template_main_menu')])
            keyboard.append([InlineKeyboardButton(text='⚙️ قوانین پیشرفته (فاز 3)', callback_data='advanced_rules_main')])
        
        keyboard.extend([
            [InlineKeyboardButton(text='⚙️ تنظیمات کلی', callback_data='global_settings')],
            [InlineKeyboardButton(text='📊 آمار و گزارش', callback_data='statistics')]
        ])
        
        return InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_workflows_list_menu(self) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی لیست ورک فلوها"""
        workflows = db.get_workflows()
        
        if not workflows:
            text = "📋 *لیست ورک فلوها*\n\nهیچ ورک فلویی تعریف نشده است."
            keyboard = [
                [InlineKeyboardButton(text='➕ ایجاد ورک فلو جدید', callback_data='create_workflow')],
                [InlineKeyboardButton(text='🔙 بازگشت', callback_data='main_menu')]
            ]
        else:
            text = "📋 *لیست ورک فلوها*\n\n"
            keyboard = []
            
            for wf in workflows:
                status = "🟢" if wf['is_active'] else "🔴"
                sources_count = len(db.get_source_channels(wf['id']))
                text += f"{status} *{wf['name']}*\n"
                text += f"   📍 کانال هدف: `{wf['target_channel']}`\n"
                text += f"   📊 {sources_count} کانال منبع\n"
                text += f"   ⏱ هر {wf['check_interval']} ثانیه\n\n"
                
                keyboard.append([
                    InlineKeyboardButton(
                        text=f"{status} {wf['name']}", 
                        callback_data=f'workflow_detail_{wf["id"]}'
                    )
                ])
            
            keyboard.extend([
                [InlineKeyboardButton(text='➕ ایجاد ورک فلو جدید', callback_data='create_workflow')],
                [InlineKeyboardButton(text='🔙 بازگشت', callback_data='main_menu')]
            ])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_workflow_detail_menu(self, workflow_id: int) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی جزئیات ورک فلو"""
        workflow = db.get_workflow(workflow_id)
        if not workflow:
            return "❌ ورک فلو یافت نشد.", self.get_main_menu()
        
        sources = db.get_source_channels(workflow_id)
        status = "🟢 فعال" if workflow['is_active'] else "🔴 غیرفعال"
        
        text = f"📋 *جزئیات ورک فلو: {workflow['name']}*\n\n"
        text += f"📍 *کانال هدف:* `{workflow['target_channel']}`\n"
        text += f"🔄 *وضعیت:* {status}\n"
        text += f"⏱ *بازه بررسی:* {workflow['check_interval']} ثانیه\n"
        text += f"📊 *تعداد کانال‌های منبع:* {len(sources)}\n\n"
        
        if workflow['description']:
            text += f"📝 *توضیحات:* {workflow['description']}\n\n"
        
        if workflow['template_before']:
            text += f"📄 *قالب قبل:* `{workflow['template_before']}`\n"
        
        if workflow['template_after']:
            text += f"📄 *قالب بعد:* `{workflow['template_after']}`\n"
        
        keyboard = [
            [InlineKeyboardButton(text='📱 مدیریت کانال‌های منبع', callback_data=f'sources_{workflow_id}')],
            [InlineKeyboardButton(text='⚙️ تنظیمات ورک فلو', callback_data=f'workflow_settings_{workflow_id}')],
            [
                InlineKeyboardButton(
                    text='🔴 غیرفعال کن' if workflow['is_active'] else '🟢 فعال کن', 
                    callback_data=f'toggle_workflow_{workflow_id}'
                ),
                InlineKeyboardButton(text='🗑 حذف', callback_data=f'delete_workflow_{workflow_id}')
            ],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data='workflows_list')]
        ]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_source_channels_menu(self, workflow_id: int) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی مدیریت کانال‌های منبع"""
        workflow = db.get_workflow(workflow_id)
        sources = db.get_source_channels(workflow_id)
        
        text = f"📱 *کانال‌های منبع - {workflow['name']}*\n\n"
        
        keyboard = []
        
        if not sources:
            text += "هیچ کانال منبعی تعریف نشده است."
        else:
            for i, source in enumerate(sources, 1):
                status = "🟢" if source['is_active'] else "🔴"
                rules_count = len(db.get_channel_rules(source['id']))
                
                text += f"{i}. {status} `{source['channel_url']}`\n"
                text += f"   📊 {rules_count} قانون | آخرین پیام: {source['last_message_id']}\n\n"
                
                keyboard.append([
                    InlineKeyboardButton(
                        text=f"{i}. {source['channel_url'][:30]}...", 
                        callback_data=f'source_detail_{source["id"]}'
                    )
                ])
        
        keyboard.extend([
            [InlineKeyboardButton(text='➕ افزودن کانال منبع', callback_data=f'add_source_{workflow_id}')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'workflow_detail_{workflow_id}')]
        ])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_source_detail_menu(self, source_id: int) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی جزئیات کانال منبع"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # دریافت اطلاعات کانال منبع و ورک فلو
        cursor.execute('''
            SELECT sc.*, w.name as workflow_name 
            FROM source_channels sc 
            JOIN workflows w ON sc.workflow_id = w.id 
            WHERE sc.id = ?
        ''', (source_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return "❌ کانال منبع یافت نشد.", self.get_main_menu()
        
        source = dict(row)
        rules = db.get_channel_rules(source_id)
        
        status = "🟢 فعال" if source['is_active'] else "🔴 غیرفعال"
        
        text = f"📱 *جزئیات کانال منبع*\n\n"
        text += f"🔗 *URL:* `{source['channel_url']}`\n"
        text += f"📋 *ورک فلو:* {source['workflow_name']}\n"
        text += f"🔄 *وضعیت:* {status}\n"
        text += f"📊 *آخرین پیام:* {source['last_message_id']}\n"
        text += f"📝 *تعداد قوانین:* {len(rules)}\n\n"
        
        if rules:
            text += "*قوانین تعریف شده:*\n"
            rule_names = {
                'replace': '🔄 جایگزینی',
                'block_if_contains': '🚫 بلاک شرطی',
                'remove_text': '🗑 حذف متن',
                'block_links': '🔗 بلاک لینک',
                'add_tags': '#️⃣ اضافه تگ'
            }
            
            rule_counts = {}
            for rule in rules:
                rule_type = rule['rule_type']
                rule_counts[rule_type] = rule_counts.get(rule_type, 0) + 1
            
            for rule_type, count in rule_counts.items():
                text += f"• {rule_names.get(rule_type, rule_type)}: {count}\n"
        
        keyboard = [
            [InlineKeyboardButton(text='📝 مدیریت قوانین', callback_data=f'rules_{source_id}')],
            [InlineKeyboardButton(text='🔄 تست قوانین', callback_data=f'test_rules_{source_id}')],
            [
                InlineKeyboardButton(
                    text='🔴 غیرفعال کن' if source['is_active'] else '🟢 فعال کن',
                    callback_data=f'toggle_source_{source_id}'
                ),
                InlineKeyboardButton(text='🗑 حذف', callback_data=f'delete_source_{source_id}')
            ],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'sources_{source["workflow_id"]}')]
        ]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_rules_menu(self, source_id: int) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی مدیریت قوانین کانال"""
        rules = db.get_channel_rules(source_id)
        
        text = f"📝 *مدیریت قوانین*\n\n"
        
        keyboard = [
            [InlineKeyboardButton(text='🔄 افزودن قانون جایگزینی', callback_data=f'add_replace_rule_{source_id}')],
            [InlineKeyboardButton(text='🚫 افزودن قانون بلاک', callback_data=f'add_block_rule_{source_id}')],
            [InlineKeyboardButton(text='🗑 افزودن قانون حذف', callback_data=f'add_remove_rule_{source_id}')],
            [InlineKeyboardButton(text='🔗 افزودن قانون بلاک لینک', callback_data=f'add_link_rule_{source_id}')],
            [InlineKeyboardButton(text='#️⃣ افزودن قانون تگ', callback_data=f'add_tag_rule_{source_id}')]
        ]
        
        if rules:
            text += "*قوانین موجود:*\n\n"
            rule_names = {
                'replace': '🔄 جایگزینی',
                'block_if_contains': '🚫 بلاک شرطی', 
                'remove_text': '🗑 حذف متن',
                'block_links': '🔗 بلاک لینک',
                'add_tags': '#️⃣ اضافه تگ'
            }
            
            for i, rule in enumerate(rules, 1):
                rule_name = rule_names.get(rule['rule_type'], rule['rule_type'])
                text += f"{i}. {rule_name}\n"
                
                keyboard.append([
                    InlineKeyboardButton(
                        text=f"🗑 حذف قانون {i}",
                        callback_data=f'delete_rule_{rule["id"]}'
                    )
                ])
        
        keyboard.append([InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'source_detail_{source_id}')])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_global_settings_menu(self) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی تنظیمات کلی"""
        ads_enabled = db.get_setting('ads_enabled', '1') == '1'
        ads_status = "🟢 فعال" if ads_enabled else "🔴 غیرفعال"
        
        ad_rules = db.get_ad_rules()
        
        text = f"⚙️ *تنظیمات کلی*\n\n"
        text += f"🚫 *فیلتر تبلیغات:* {ads_status}\n"
        text += f"📝 *تعداد قوانین تبلیغات:* {len(ad_rules)}\n\n"
        
        keyboard = [
            [InlineKeyboardButton(
                text='🔴 غیرفعال کردن فیلتر' if ads_enabled else '🟢 فعال کردن فیلتر',
                callback_data='toggle_ads'
            )],
            [InlineKeyboardButton(text='📝 مدیریت قوانین تبلیغات', callback_data='manage_ad_rules')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data='main_menu')]
        ]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_ad_rules_menu(self) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی مدیریت قوانین تبلیغات"""
        ad_rules = db.get_ad_rules()
        
        text = f"📝 *مدیریت قوانین تبلیغات*\n\n"
        
        keyboard = [
            [InlineKeyboardButton(text='➕ افزودن قانون جدید', callback_data='add_ad_rule')]
        ]
        
        if ad_rules:
            text += "*قوانین موجود:*\n\n"
            for i, rule in enumerate(ad_rules, 1):
                text += f"{i}. `{rule}`\n"
                keyboard.append([
                    InlineKeyboardButton(
                        text=f"🗑 حذف قانون {i}",
                        callback_data=f'delete_ad_rule_{rule}'
                    )
                ])
        else:
            text += "هیچ قانون تبلیغاتی تعریف نشده است."
        
        keyboard.append([InlineKeyboardButton(text='🔙 بازگشت', callback_data='global_settings')])
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    def get_statistics_menu(self) -> Tuple[str, InlineKeyboardMarkup]:
        """منوی آمار و گزارش"""
        workflows = db.get_workflows(active_only=False)
        active_workflows = [wf for wf in workflows if wf['is_active']]
        
        total_sources = 0
        total_rules = 0
        
        for wf in workflows:
            sources = db.get_source_channels(wf['id'], active_only=False)
            total_sources += len(sources)
            
            for source in sources:
                rules = db.get_channel_rules(source['id'], active_only=False)
                total_rules += len(rules)
        
        ad_rules = db.get_ad_rules(active_only=False)
        
        text = f"📊 *آمار و گزارش*\n\n"
        text += f"🔄 *تعداد کل ورک فلوها:* {len(workflows)}\n"
        text += f"🟢 *ورک فلوهای فعال:* {len(active_workflows)}\n"
        text += f"📱 *تعداد کل کانال‌های منبع:* {total_sources}\n"
        text += f"📝 *تعداد کل قوانین:* {total_rules}\n"
        text += f"🚫 *قوانین تبلیغات:* {len(ad_rules)}\n\n"
        
        if active_workflows:
            text += "*ورک فلوهای فعال:*\n"
            for wf in active_workflows:
                sources_count = len(db.get_source_channels(wf['id']))
                text += f"• {wf['name']}: {sources_count} کانال منبع\n"
        
        keyboard = [
            [InlineKeyboardButton(text='🔄 به‌روزرسانی', callback_data='statistics')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data='main_menu')]
        ]
        
        return text, InlineKeyboardMarkup(inline_keyboard=keyboard)
    
    # === مدیریت وضعیت کاربران ===
    
    def set_user_state(self, user_id: int, state: str, data: Dict = None):
        """تنظیم وضعیت کاربر"""
        self.user_states[user_id] = {
            'state': state,
            'data': data or {},
            'timestamp': int(time.time())
        }
    
    def get_user_state(self, user_id: int) -> Optional[Dict]:
        """دریافت وضعیت کاربر"""
        return self.user_states.get(user_id)
    
    def clear_user_state(self, user_id: int):
        """پاک کردن وضعیت کاربر"""
        if user_id in self.user_states:
            del self.user_states[user_id]
    
    # === اعمال تغییرات ===
    
    def toggle_workflow(self, workflow_id: int) -> bool:
        """تغییر وضعیت فعال/غیرفعال ورک فلو"""
        workflow = db.get_workflow(workflow_id)
        if not workflow:
            return False
        
        new_status = not workflow['is_active']
        return db.update_workflow(workflow_id, is_active=new_status)
    
    def toggle_source_channel(self, source_id: int) -> bool:
        """تغییر وضعیت فعال/غیرفعال کانال منبع"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT is_active FROM source_channels WHERE id = ?", (source_id,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return False
        
        new_status = not row[0]
        cursor.execute("UPDATE source_channels SET is_active = ? WHERE id = ?", 
                      (new_status, source_id))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def toggle_ads_filter(self) -> str:
        """تغییر وضعیت فیلتر تبلیغات"""
        current_status = db.get_setting('ads_enabled', '1') == '1'
        new_status = '0' if current_status else '1'
        db.set_setting('ads_enabled', new_status)
        
        return "غیرفعال" if current_status else "فعال"

# نمونه سازی کلاس
workflow_manager = WorkflowManager()

# import موردنیاز
import time