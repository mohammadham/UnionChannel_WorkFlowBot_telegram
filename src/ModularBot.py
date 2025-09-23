import time
import json
import logging
from datetime import datetime
import traceback
import collections.abc

# Fix for telepot compatibility with newer Python versions
collections.Hashable = collections.abc.Hashable

import telepot
from telepot.loop import MessageLoop
from telepot.namedtuple import InlineKeyboardMarkup, InlineKeyboardButton
from telepot.delegate import (
    per_chat_id, create_open, pave_event_space, include_callback_query_chat_id)

import config
from database import db
from workflow_manager import workflow_manager
from rule_engine import rule_engine
from channel_validator import channel_validator

# Import فاز 4 components
try:
    from template_ui_manager import template_ui_manager
    from advanced_rule_manager import advanced_rule_manager
    PHASE4_AVAILABLE = True
    print("✨ فاز 4 فعال: سیستم قالب و تگ‌گذاری")
except ImportError:
    PHASE4_AVAILABLE = False
    print("⚠️ فاز 4 در دسترس نیست")

class ModularBot(telepot.helper.ChatHandler):
    def __init__(self, *args, **kwargs):
        super(ModularBot, self).__init__(*args, **kwargs)
        self.authorized_users = [config.admin_chat_id]
        
    def is_authorized(self, user_id: int) -> bool:
        """بررسی مجوز کاربر"""
        return user_id in self.authorized_users
    
    def on_chat_message(self, msg):
        """پردازش پیام‌های متنی"""
        try:
            chat_id = msg['chat']['id']
            user_id = msg['from']['id']
            
            if not self.is_authorized(user_id):
                self.bot.sendMessage(chat_id, "❌ شما مجوز دسترسی به این ربات را ندارید.")
                return
            
            # بررسی وضعیت کاربر
            user_state = workflow_manager.get_user_state(user_id)
            
            if user_state:
                self._handle_user_input(chat_id, user_id, msg, user_state)
            else:
                # پردازش دستورات عادی
                self._handle_commands(chat_id, msg)
                
        except Exception as e:
            logging.error(f"Error in on_chat_message: {e}")
            logging.error(traceback.format_exc())
    
    def on_callback_query(self, msg):
        """پردازش callback query ها"""
        try:
            query_id, from_id, query_data = telepot.glance(msg, flavor='callback_query')
            chat_id = msg['message']['chat']['id']
            
            if not self.is_authorized(from_id):
                self.bot.answerCallbackQuery(query_id, text="❌ مجوز دسترسی ندارید")
                return
            
            self._handle_callback(chat_id, from_id, query_id, query_data)
            
        except Exception as e:
            logging.error(f"Error in on_callback_query: {e}")
            logging.error(traceback.format_exc())
    
    def _handle_commands(self, chat_id: int, msg: dict):
        """پردازش دستورات"""
        try:
            text = msg.get('text', '').strip()
            
            if text.startswith('/'):
                command = text.split()[0].lower()
                
                if command in ['/start', '/help']:
                    self._send_welcome_message(chat_id)
                elif command == '/menu':
                    self._send_main_menu(chat_id)
                elif command == '/status':
                    self._send_status(chat_id)
                else:
                    self.bot.sendMessage(chat_id, "❌ دستور نامعتبر. از /menu استفاده کنید.")
            else:
                self.bot.sendMessage(chat_id, "لطفاً از منو یا دستورات استفاده کنید. /menu")
                
        except Exception as e:
            logging.error(f"Error in _handle_commands: {e}")
    
    def _handle_callback(self, chat_id: int, user_id: int, query_id: str, callback_data: str):
        """پردازش callback ها"""
        try:
            parts = callback_data.split('_')
            action = parts[0]
            
            if callback_data == 'main_menu':
                self._send_main_menu(chat_id, query_id)
                
            elif callback_data == 'workflows_list':
                text, keyboard = workflow_manager.get_workflows_list_menu()
                self._edit_message(chat_id, text, keyboard, query_id)
                
            elif action == 'workflow' and len(parts) >= 3:
                sub_action = parts[1]
                workflow_id = int(parts[2])
                
                if sub_action == 'detail':
                    text, keyboard = workflow_manager.get_workflow_detail_menu(workflow_id)
                    self._edit_message(chat_id, text, keyboard, query_id)
                    
            elif action == 'sources' and len(parts) >= 2:
                workflow_id = int(parts[1])
                text, keyboard = workflow_manager.get_source_channels_menu(workflow_id)
                self._edit_message(chat_id, text, keyboard, query_id)
                
            elif action == 'source' and len(parts) >= 3:
                sub_action = parts[1]
                source_id = int(parts[2])
                
                if sub_action == 'detail':
                    text, keyboard = workflow_manager.get_source_detail_menu(source_id)
                    self._edit_message(chat_id, text, keyboard, query_id)
                    
            elif action == 'rules' and len(parts) >= 2:
                source_id = int(parts[1])
                text, keyboard = workflow_manager.get_rules_menu(source_id)
                self._edit_message(chat_id, text, keyboard, query_id)
                
            elif callback_data == 'global_settings':
                text, keyboard = workflow_manager.get_global_settings_menu()
                self._edit_message(chat_id, text, keyboard, query_id)
                
            elif callback_data == 'statistics':
                text, keyboard = workflow_manager.get_statistics_menu()
                self._edit_message(chat_id, text, keyboard, query_id)
                
            # فاز 4: handlers برای قالب‌ها و تگ‌گذاری
            elif PHASE4_AVAILABLE and callback_data == 'template_main_menu':
                text, keyboard = template_ui_manager.get_template_main_menu()
                self._edit_message(chat_id, text, keyboard, query_id)
                
            elif PHASE4_AVAILABLE and callback_data == 'template_library':
                text, keyboard = template_ui_manager.get_template_library_menu()
                self._edit_message(chat_id, text, keyboard, query_id)
                
            elif PHASE4_AVAILABLE and action == 'template' and len(parts) >= 2:
                sub_action = parts[1]
                
                if sub_action == 'category' and len(parts) >= 3:
                    category = parts[2]
                    text, keyboard = template_ui_manager.get_category_templates_menu(category)
                    self._edit_message(chat_id, text, keyboard, query_id)
                    
                elif sub_action == 'preview' and len(parts) >= 3:
                    template_name = '_'.join(parts[2:])
                    text, keyboard = template_ui_manager.get_template_preview_menu(template_name)
                    self._edit_message(chat_id, text, keyboard, query_id)
                    
            elif PHASE4_AVAILABLE and callback_data == 'create_template':
                text, keyboard = template_ui_manager.get_template_builder_menu(user_id, 'start')
                self._edit_message(chat_id, text, keyboard, query_id)
                
            elif PHASE4_AVAILABLE and callback_data == 'smart_suggestions':
                text, keyboard = template_ui_manager.get_smart_suggestions_menu()
                self._edit_message(chat_id, text, keyboard, query_id)
                
            elif PHASE4_AVAILABLE and callback_data == 'ab_testing':
                text, keyboard = template_ui_manager.get_ab_testing_menu()
                self._edit_message(chat_id, text, keyboard, query_id)
                
            elif PHASE4_AVAILABLE and callback_data == 'template_analytics':
                text, keyboard = template_ui_manager.get_template_analytics_menu()
                self._edit_message(chat_id, text, keyboard, query_id)
                
            # فاز 3: handlers برای قوانین پیشرفته  
            elif PHASE4_AVAILABLE and callback_data == 'advanced_rules_main':
                # این handler را می‌توان در فاز بعد پیاده‌سازی کرد
                self.bot.answerCallbackQuery(query_id, "قوانین پیشرفته در فاز بعد فعال خواهد شد")
                
            elif callback_data == 'create_workflow':
                self._start_workflow_creation(chat_id, user_id, query_id)
                
            elif action == 'add' and parts[1] == 'source':
                workflow_id = int(parts[2])
                self._start_add_source_channel(chat_id, user_id, workflow_id, query_id)
                
            elif action == 'toggle':
                if parts[1] == 'workflow':
                    workflow_id = int(parts[2])
                    success = workflow_manager.toggle_workflow(workflow_id)
                    status = "✅ تغییر وضعیت انجام شد" if success else "❌ خطا در تغییر وضعیت"
                    self.bot.answerCallbackQuery(query_id, text=status)
                    
                    # به‌روزرسانی منو
                    text, keyboard = workflow_manager.get_workflow_detail_menu(workflow_id)
                    self._edit_message(chat_id, text, keyboard)
                    
                elif parts[1] == 'source':
                    source_id = int(parts[2])
                    success = workflow_manager.toggle_source_channel(source_id)
                    status = "✅ تغییر وضعیت انجام شد" if success else "❌ خطا در تغییر وضعیت"
                    self.bot.answerCallbackQuery(query_id, text=status)
                    
                    # به‌روزرسانی منو
                    text, keyboard = workflow_manager.get_source_detail_menu(source_id)
                    self._edit_message(chat_id, text, keyboard)
                    
                elif callback_data == 'toggle_ads':
                    status = workflow_manager.toggle_ads_filter()
                    self.bot.answerCallbackQuery(query_id, text=f"فیلتر تبلیغات {status} شد")
                    
                    # به‌روزرسانی منو
                    text, keyboard = workflow_manager.get_global_settings_menu()
                    self._edit_message(chat_id, text, keyboard)
                    
            elif callback_data == 'manage_ad_rules':
                text, keyboard = workflow_manager.get_ad_rules_menu()
                self._edit_message(chat_id, text, keyboard, query_id)
                
            elif callback_data == 'add_ad_rule':
                self._start_add_ad_rule(chat_id, user_id, query_id)
                
            elif action == 'delete':
                if parts[1] == 'ad' and parts[2] == 'rule':
                    rule_text = '_'.join(parts[3:])
                    success = db.remove_ad_rule(rule_text)
                    status = "✅ قانون حذف شد" if success else "❌ خطا در حذف قانون"
                    self.bot.answerCallbackQuery(query_id, text=status)
                    
                    # به‌روزرسانی منو
                    text, keyboard = workflow_manager.get_ad_rules_menu()
                    self._edit_message(chat_id, text, keyboard)
                    
                elif parts[1] == 'workflow':
                    workflow_id = int(parts[2])
                    success = db.delete_workflow(workflow_id)
                    status = "✅ ورک فلو حذف شد" if success else "❌ خطا در حذف"
                    self.bot.answerCallbackQuery(query_id, text=status)
                    
                    # بازگشت به لیست ورک فلوها
                    text, keyboard = workflow_manager.get_workflows_list_menu()
                    self._edit_message(chat_id, text, keyboard)
                    
                elif parts[1] == 'source':
                    source_id = int(parts[2])
                    # دریافت workflow_id قبل از حذف
                    conn = db.get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT workflow_id FROM source_channels WHERE id = ?", (source_id,))
                    row = cursor.fetchone()
                    workflow_id = row[0] if row else None
                    conn.close()
                    
                    success = db.remove_source_channel(source_id)
                    status = "✅ کانال منبع حذف شد" if success else "❌ خطا در حذف"
                    self.bot.answerCallbackQuery(query_id, text=status)
                    
                    # بازگشت به لیست کانال‌های منبع
                    if workflow_id:
                        text, keyboard = workflow_manager.get_source_channels_menu(workflow_id)
                        self._edit_message(chat_id, text, keyboard)
                        
                elif parts[1] == 'rule':
                    rule_id = int(parts[2])
                    # دریافت source_channel_id قبل از حذف
                    conn = db.get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT source_channel_id FROM channel_rules WHERE id = ?", (rule_id,))
                    row = cursor.fetchone()
                    source_channel_id = row[0] if row else None
                    conn.close()
                    
                    success = db.remove_channel_rule(rule_id)
                    status = "✅ قانون حذف شد" if success else "❌ خطا در حذف"
                    self.bot.answerCallbackQuery(query_id, text=status)
                    
                    # بازگشت به لیست قوانین
                    if source_channel_id:
                        text, keyboard = workflow_manager.get_rules_menu(source_channel_id)
                        self._edit_message(chat_id, text, keyboard)
                        
            elif callback_data.startswith('workflow_settings_'):
                workflow_id = int(callback_data.split('_')[-1])
                self._start_workflow_settings(chat_id, user_id, workflow_id, query_id)
                
            elif callback_data.startswith('add_replace_rule_'):
                source_id = int(callback_data.split('_')[-1])
                self._start_add_replace_rule(chat_id, user_id, source_id, query_id)
                
            elif callback_data.startswith('add_block_rule_'):
                source_id = int(callback_data.split('_')[-1])
                self._start_add_block_rule(chat_id, user_id, source_id, query_id)
                
            elif callback_data.startswith('add_remove_rule_'):
                source_id = int(callback_data.split('_')[-1])
                self._start_add_remove_rule(chat_id, user_id, source_id, query_id)
                
            elif callback_data.startswith('add_link_rule_'):
                source_id = int(callback_data.split('_')[-1])
                self._start_add_link_rule(chat_id, user_id, source_id, query_id)
                
            elif callback_data.startswith('add_tag_rule_'):
                source_id = int(callback_data.split('_')[-1])
                self._start_add_tag_rule(chat_id, user_id, source_id, query_id)
                
            elif callback_data.startswith('test_rules_'):
                source_id = int(callback_data.split('_')[-1])
                self._start_test_rules(chat_id, user_id, source_id, query_id)
                
            else:
                self.bot.answerCallbackQuery(query_id, text="❌ عملیات نامعتبر")
                
        except Exception as e:
            logging.error(f"Error in _handle_callback: {e}")
            self.bot.answerCallbackQuery(query_id, text="❌ خطا در پردازش")
    
    def _handle_user_input(self, chat_id: int, user_id: int, msg: dict, user_state: dict):
        """پردازش ورودی کاربر در حالت‌های خاص"""
        try:
            state = user_state['state']
            data = user_state['data']
            text = msg.get('text', '').strip()
            
            if state == 'creating_workflow':
                self._process_workflow_creation(chat_id, user_id, text, data)
                
            elif state == 'adding_source':
                self._process_add_source_channel(chat_id, user_id, text, data)
                
            elif state == 'adding_ad_rule':
                self._process_add_ad_rule(chat_id, user_id, text, data)
                
            elif state == 'adding_replace_rule':
                self._process_add_replace_rule(chat_id, user_id, text, data)
                
            elif state == 'adding_block_rule':
                self._process_add_block_rule(chat_id, user_id, text, data)
                
            elif state == 'adding_remove_rule':
                self._process_add_remove_rule(chat_id, user_id, text, data)
                
            elif state == 'adding_tag_rule':
                self._process_add_tag_rule(chat_id, user_id, text, data)
                
            elif state == 'testing_rules':
                self._process_test_rules(chat_id, user_id, text, data)
                
            else:
                workflow_manager.clear_user_state(user_id)
                self.bot.sendMessage(chat_id, "❌ وضعیت نامعتبر. لطفاً دوباره تلاش کنید.")
                
        except Exception as e:
            logging.error(f"Error in _handle_user_input: {e}")
            workflow_manager.clear_user_state(user_id)
            self.bot.sendMessage(chat_id, "❌ خطا در پردازش ورودی")
    
    def _send_welcome_message(self, chat_id: int):
        """ارسال پیام خوش‌آمدگویی"""
        text = """🤖 *ربات مدیریت کانال ماژولار*

سلام! من ربات پیشرفته مدیریت کانال‌ها هستم که امکانات زیر را ارائه می‌دهم:

🔄 *مدیریت چندین ورک فلو*
📱 *فوروارد هوشمند پیام‌ها*
⚙️ *قوانین پیشرفته برای هر کانال*
🚫 *فیلترینگ تبلیغات*
#️⃣ *سیستم تگ گذاری اتوماتیک*
📝 *قالب‌دهی پیام‌ها*

برای شروع از دکمه زیر استفاده کنید:"""

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='🚀 شروع کار', callback_data='main_menu')]
        ])
        
        self.bot.sendMessage(chat_id, text, parse_mode='Markdown', reply_markup=keyboard)
    
    def _send_main_menu(self, chat_id: int, query_id: str = None):
        """ارسال منوی اصلی"""
        text = "🏠 *منوی اصلی*\n\nلطفاً گزینه مورد نظر را انتخاب کنید:"
        keyboard = workflow_manager.get_main_menu()
        
        if query_id:
            self._edit_message(chat_id, text, keyboard, query_id)
        else:
            self.bot.sendMessage(chat_id, text, parse_mode='Markdown', reply_markup=keyboard)
    
    def _send_status(self, chat_id: int):
        """ارسال وضعیت سیستم"""
        workflows = db.get_workflows()
        active_workflows = [wf for wf in workflows if wf['is_active']]
        
        text = f"📊 *وضعیت سیستم*\n\n"
        text += f"🔄 ورک فلوهای فعال: {len(active_workflows)}/{len(workflows)}\n"
        text += f"⏰ زمان: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        
        if active_workflows:
            text += "\n*ورک فلوهای در حال اجرا:*\n"
            for wf in active_workflows:
                sources_count = len(db.get_source_channels(wf['id']))
                text += f"• {wf['name']}: {sources_count} کانال منبع\n"
        
        self.bot.sendMessage(chat_id, text, parse_mode='Markdown')
    
    def _edit_message(self, chat_id: int, text: str, keyboard: InlineKeyboardMarkup, query_id: str = None):
        """ویرایش پیام"""
        try:
            self.bot.editMessageText(
                telepot.message_identifier(chat_id, self.bot.getUpdates()[-1]['message']['message_id']),
                text,
                parse_mode='Markdown',
                reply_markup=keyboard
            )
            if query_id:
                self.bot.answerCallbackQuery(query_id)
        except:
            # اگر ویرایش ممکن نبود، پیام جدید بفرست
            self.bot.sendMessage(chat_id, text, parse_mode='Markdown', reply_markup=keyboard)
            if query_id:
                self.bot.answerCallbackQuery(query_id)
    
    def _start_workflow_creation(self, chat_id: int, user_id: int, query_id: str):
        """شروع فرآیند ایجاد ورک فلو"""
        workflow_manager.set_user_state(user_id, 'creating_workflow', {'step': 'name'})
        
        text = "➕ *ایجاد ورک فلو جدید*\n\nلطفاً نام ورک فلو را وارد کنید:"
        
        self.bot.editMessageText(
            telepot.message_identifier(chat_id, self.bot.getUpdates()[-1]['message']['message_id']),
            text,
            parse_mode='Markdown'
        )
        self.bot.answerCallbackQuery(query_id)
    
    def _process_workflow_creation(self, chat_id: int, user_id: int, text: str, data: dict):
        """پردازش مراحل ایجاد ورک فلو"""
        step = data.get('step')
        
        if step == 'name':
            data['name'] = text
            data['step'] = 'target_channel'
            workflow_manager.set_user_state(user_id, 'creating_workflow', data)
            
            self.bot.sendMessage(chat_id, 
                "✅ نام ذخیره شد.\n\n📍 حالا شناسه کانال هدف را وارد کنید:\n(مثال: -1001234567890)")
            
        elif step == 'target_channel':
            # بررسی فرمت کانال
            is_valid, result = channel_validator.validate_channel_format(text)
            if not is_valid:
                self.bot.sendMessage(chat_id, f"❌ {result}\n\nلطفاً فرمت معتبر وارد کنید.")
                return
            
            # بررسی دسترسی ربات
            has_access, access_msg = channel_validator.check_bot_access(result)
            if not has_access:
                self.bot.sendMessage(chat_id, 
                    f"❌ عدم دسترسی به کانال:\n{access_msg}\n\n"
                    f"لطفاً ربات را به کانال اضافه کنید یا کانال دیگری انتخاب کنید.")
                return
            
            data['target_channel'] = result  # استفاده از فرمت تصحیح شده
            data['step'] = 'description'
            workflow_manager.set_user_state(user_id, 'creating_workflow', data)
            
            self.bot.sendMessage(chat_id,
                f"✅ کانال هدف تایید شد: {access_msg}\n\n📝 توضیحات ورک فلو را وارد کنید (اختیاری):\n(یا 'رد' برای رد کردن)")
            
        elif step == 'description':
            description = '' if text.lower() == 'رد' else text
            data['description'] = description
            data['step'] = 'check_interval'
            workflow_manager.set_user_state(user_id, 'creating_workflow', data)
            
            self.bot.sendMessage(chat_id,
                "✅ توضیحات ذخیره شد.\n\n⏱ بازه بررسی به ثانیه وارد کنید:\n(مثال: 300 برای 5 دقیقه)")
            
        elif step == 'check_interval':
            try:
                check_interval = int(text)
                if check_interval < 60:
                    self.bot.sendMessage(chat_id, "❌ حداقل بازه بررسی 60 ثانیه است.")
                    return
                
                # ایجاد ورک فلو
                workflow_id = db.create_workflow(
                    name=data['name'],
                    target_channel=data['target_channel'],
                    description=data['description'],
                    check_interval=check_interval
                )
                
                workflow_manager.clear_user_state(user_id)
                
                text = f"✅ *ورک فلو ایجاد شد!*\n\n"
                text += f"📋 نام: {data['name']}\n"
                text += f"📍 کانال هدف: `{data['target_channel']}`\n"
                text += f"⏱ بازه بررسی: {check_interval} ثانیه\n"
                
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text='➕ افزودن کانال منبع', 
                                        callback_data=f'add_source_{workflow_id}')],
                    [InlineKeyboardButton(text='🔙 بازگشت به لیست', 
                                        callback_data='workflows_list')]
                ])
                
                self.bot.sendMessage(chat_id, text, parse_mode='Markdown', reply_markup=keyboard)
                
            except ValueError:
                self.bot.sendMessage(chat_id, "❌ لطفاً یک عدد معتبر وارد کنید.")
    
    def _start_add_source_channel(self, chat_id: int, user_id: int, workflow_id: int, query_id: str):
        """شروع فرآیند افزودن کانال منبع"""
        workflow_manager.set_user_state(user_id, 'adding_source', {'workflow_id': workflow_id})
        
        text = "➕ *افزودن کانال منبع*\n\nلطفاً URL کانال منبع را وارد کنید:\n(مثال: https://t.me/channelname یا @channelname)"
        
        self.bot.editMessageText(
            telepot.message_identifier(chat_id, self.bot.getUpdates()[-1]['message']['message_id']),
            text,
            parse_mode='Markdown'
        )
        self.bot.answerCallbackQuery(query_id)
    
    def _process_add_source_channel(self, chat_id: int, user_id: int, text: str, data: dict):
        """پردازش افزودن کانال منبع"""
        workflow_id = data['workflow_id']
        
        # بررسی فرمت کانال
        is_valid, result = channel_validator.validate_channel_format(text)
        if not is_valid:
            self.bot.sendMessage(chat_id, f"❌ {result}\n\nلطفاً فرمت معتبر وارد کنید:")
            return
        
        channel_url = result
        
        # بررسی دسترسی برای کانال‌های عمومی
        access_status = "✅ فرمت معتبر"
        if not '/joinchat/' in channel_url:
            has_access, access_msg = channel_validator.check_bot_access(channel_url)
            if has_access:
                # دریافت اطلاعات کانال
                channel_info = channel_validator.get_channel_info(channel_url)
                if channel_info:
                    access_status = f"✅ {channel_info['title']} ({channel_info['type']})"
                else:
                    access_status = f"✅ {access_msg}"
            else:
                access_status = f"⚠️ {access_msg} (ممکن است بعداً مشکل ایجاد شود)"
        
        # افزودن کانال
        channel_id = db.add_source_channel(workflow_id, channel_url)
        
        if channel_id == -1:
            self.bot.sendMessage(chat_id, "❌ این کانال قبلاً اضافه شده است.")
        else:
            workflow_manager.clear_user_state(user_id)
            
            text = f"✅ *کانال منبع اضافه شد!*\n\n"
            text += f"📱 کانال: `{channel_url}`\n"
            text += f"📊 وضعیت: {access_status}"
            
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='📝 تنظیم قوانین', 
                                    callback_data=f'rules_{channel_id}')],
                [InlineKeyboardButton(text='🔄 تست دسترسی', 
                                    callback_data=f'test_access_{channel_id}')],
                [InlineKeyboardButton(text='🔙 بازگشت', 
                                    callback_data=f'sources_{workflow_id}')]
            ])
            
            self.bot.sendMessage(chat_id, text, parse_mode='Markdown', reply_markup=keyboard)
    
    def _start_add_ad_rule(self, chat_id: int, user_id: int, query_id: str):
        """شروع فرآیند افزودن قانون تبلیغات"""
        workflow_manager.set_user_state(user_id, 'adding_ad_rule', {})
        
        text = "➕ *افزودن قانون تبلیغات*\n\nلطفاً کلمه یا عبارت مورد نظر برای شناسایی تبلیغات وارد کنید:"
        
        self.bot.editMessageText(
            telepot.message_identifier(chat_id, self.bot.getUpdates()[-1]['message']['message_id']),
            text,
            parse_mode='Markdown'
        )
        self.bot.answerCallbackQuery(query_id)
    
    def _process_add_ad_rule(self, chat_id: int, user_id: int, text: str, data: dict):
        """پردازش افزودن قانون تبلیغات"""
        success = db.add_ad_rule(text)
        
        workflow_manager.clear_user_state(user_id)
        
        if success:
            reply_text = f"✅ قانون تبلیغات اضافه شد!\n\n📝 قانون: `{text}`"
        else:
            reply_text = "❌ این قانون قبلاً وجود داشته یا خطایی رخ داده است."
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data='manage_ad_rules')]
        ])
        
        self.bot.sendMessage(chat_id, reply_text, parse_mode='Markdown', reply_markup=keyboard)
    
    def _process_add_replace_rule(self, chat_id: int, user_id: int, text: str, data: dict):
        """پردازش افزودن قانون جایگزینی"""
        step = data.get('step')
        source_id = data['source_id']
        
        if step == 'old_text':
            data['old_text'] = text
            data['step'] = 'new_text'
            workflow_manager.set_user_state(user_id, 'adding_replace_rule', data)
            
            self.bot.sendMessage(chat_id, 
                f"✅ متن قدیمی ذخیره شد: `{text}`\n\nحالا متن جدید را وارد کنید:")
            
        elif step == 'new_text':
            # ایجاد قانون جایگزینی
            success = rule_engine.add_replace_rule(
                source_id, data['old_text'], text, 
                case_sensitive=False, use_regex=False
            )
            
            workflow_manager.clear_user_state(user_id)
            
            if success:
                reply_text = f"✅ *قانون جایگزینی اضافه شد!*\n\n"
                reply_text += f"🔄 `{data['old_text']}` ➜ `{text}`"
            else:
                reply_text = "❌ خطا در افزودن قانون"
            
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='🔙 بازگشت به قوانین', callback_data=f'rules_{source_id}')]
            ])
            
            self.bot.sendMessage(chat_id, reply_text, parse_mode='Markdown', reply_markup=keyboard)
    
    def _process_add_block_rule(self, chat_id: int, user_id: int, text: str, data: dict):
        """پردازش افزودن قانون بلاک"""
        source_id = data['source_id']
        
        # ایجاد قانون بلاک
        success = rule_engine.add_block_rule(source_id, [text], use_regex=False)
        
        workflow_manager.clear_user_state(user_id)
        
        if success:
            reply_text = f"✅ *قانون بلاک اضافه شد!*\n\n🚫 کلمه کلیدی: `{text}`"
        else:
            reply_text = "❌ خطا در افزودن قانون"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='🔙 بازگشت به قوانین', callback_data=f'rules_{source_id}')]
        ])
        
        self.bot.sendMessage(chat_id, reply_text, parse_mode='Markdown', reply_markup=keyboard)
    
    def _process_add_remove_rule(self, chat_id: int, user_id: int, text: str, data: dict):
        """پردازش افزودن قانون حذف متن"""
        source_id = data['source_id']
        
        # ایجاد قانون حذف
        success = rule_engine.add_remove_rule(
            source_id, [text], 
            case_sensitive=False, use_regex=False
        )
        
        workflow_manager.clear_user_state(user_id)
        
        if success:
            reply_text = f"✅ *قانون حذف متن اضافه شد!*\n\n🗑 متن حذفی: `{text}`"
        else:
            reply_text = "❌ خطا در افزودن قانون"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='🔙 بازگشت به قوانین', callback_data=f'rules_{source_id}')]
        ])
        
        self.bot.sendMessage(chat_id, reply_text, parse_mode='Markdown', reply_markup=keyboard)
    
    def _process_add_tag_rule(self, chat_id: int, user_id: int, text: str, data: dict):
        """پردازش افزودن قانون تگ"""
        step = data.get('step')
        source_id = data['source_id']
        
        if step == 'keywords':
            # تجزیه کلمات کلیدی
            keywords = [kw.strip() for kw in text.split(',') if kw.strip()]
            if not keywords:
                self.bot.sendMessage(chat_id, "❌ لطفاً حداقل یک کلمه کلیدی وارد کنید.")
                return
            
            data['keywords'] = keywords
            data['step'] = 'tag'
            workflow_manager.set_user_state(user_id, 'adding_tag_rule', data)
            
            keywords_text = '، '.join(keywords)
            self.bot.sendMessage(chat_id, 
                f"✅ کلمات کلیدی ذخیره شد: {keywords_text}\n\nحالا نام تگ را وارد کنید (بدون #):")
            
        elif step == 'tag':
            # ایجاد قانون تگ
            tag = text.replace('#', '').strip()
            if not tag:
                self.bot.sendMessage(chat_id, "❌ لطفاً نام تگ را وارد کنید.")
                return
            
            success = rule_engine.add_tag_rule(source_id, data['keywords'], tag)
            
            workflow_manager.clear_user_state(user_id)
            
            if success:
                keywords_text = '، '.join(data['keywords'])
                reply_text = f"✅ *قانون تگ اضافه شد!*\n\n"
                reply_text += f"#️⃣ تگ: `#{tag}`\n"
                reply_text += f"🔍 کلمات کلیدی: {keywords_text}"
            else:
                reply_text = "❌ خطا در افزودن قانون"
            
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text='🔙 بازگشت به قوانین', callback_data=f'rules_{source_id}')]
            ])
            
            self.bot.sendMessage(chat_id, reply_text, parse_mode='Markdown', reply_markup=keyboard)
    
    def _process_test_rules(self, chat_id: int, user_id: int, text: str, data: dict):
        """پردازش تست قوانین"""
        source_id = data['source_id']
        
        # اعمال قوانین روی متن تست
        processed_text = rule_engine.process_message(text, source_id)
        
        workflow_manager.clear_user_state(user_id)
        
        if processed_text is None:
            result_text = "🚫 *نتیجه تست:* پیام بلاک می‌شود"
        else:
            result_text = f"✅ *نتیجه تست:*\n\n📝 *متن اصلی:*\n{text}\n\n📄 *متن نهایی:*\n{processed_text}"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='🔄 تست دوباره', callback_data=f'test_rules_{source_id}')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'source_detail_{source_id}')]
        ])
        
        self.bot.sendMessage(chat_id, result_text, parse_mode='Markdown', reply_markup=keyboard)
    
    def _start_workflow_settings(self, chat_id: int, user_id: int, workflow_id: int, query_id: str):
        """شروع تنظیمات ورک فلو"""
        workflow = db.get_workflow(workflow_id)
        if not workflow:
            self.bot.answerCallbackQuery(query_id, text="❌ ورک فلو یافت نشد")
            return
            
        text = f"⚙️ *تنظیمات ورک فلو: {workflow['name']}*\n\n"
        text += "چه تنظیمی را می‌خواهید تغییر دهید؟"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='📝 تغییر نام', callback_data=f'edit_name_{workflow_id}')],
            [InlineKeyboardButton(text='📍 تغییر کانال هدف', callback_data=f'edit_target_{workflow_id}')],
            [InlineKeyboardButton(text='⏱ تغییر بازه بررسی', callback_data=f'edit_interval_{workflow_id}')],
            [InlineKeyboardButton(text='📄 تنظیم قالب قبل', callback_data=f'edit_before_{workflow_id}')],
            [InlineKeyboardButton(text='📄 تنظیم قالب بعد', callback_data=f'edit_after_{workflow_id}')],
            [InlineKeyboardButton(text='🔙 بازگشت', callback_data=f'workflow_detail_{workflow_id}')]
        ])
        
        self._edit_message(chat_id, text, keyboard, query_id)
    
    def _start_add_replace_rule(self, chat_id: int, user_id: int, source_id: int, query_id: str):
        """شروع افزودن قانون جایگزینی"""
        workflow_manager.set_user_state(user_id, 'adding_replace_rule', {
            'source_id': source_id,
            'step': 'old_text'
        })
        
        text = "🔄 *افزودن قانون جایگزینی*\n\nمتن قدیمی که می‌خواهید جایگزین شود را وارد کنید:"
        
        self._edit_message(chat_id, text, InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='❌ لغو', callback_data=f'rules_{source_id}')]
        ]), query_id)
    
    def _start_add_block_rule(self, chat_id: int, user_id: int, source_id: int, query_id: str):
        """شروع افزودن قانون بلاک"""
        workflow_manager.set_user_state(user_id, 'adding_block_rule', {
            'source_id': source_id,
            'patterns': []
        })
        
        text = "🚫 *افزودن قانون بلاک*\n\nکلمه یا عبارتی که باعث بلاک شدن پیام می‌شود را وارد کنید:"
        
        self._edit_message(chat_id, text, InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='❌ لغو', callback_data=f'rules_{source_id}')]
        ]), query_id)
    
    def _start_add_remove_rule(self, chat_id: int, user_id: int, source_id: int, query_id: str):
        """شروع افزودن قانون حذف متن"""
        workflow_manager.set_user_state(user_id, 'adding_remove_rule', {
            'source_id': source_id,
            'patterns': []
        })
        
        text = "🗑 *افزودن قانون حذف متن*\n\nمتنی که می‌خواهید از پیام‌ها حذف شود را وارد کنید:"
        
        self._edit_message(chat_id, text, InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='❌ لغو', callback_data=f'rules_{source_id}')]
        ]), query_id)
    
    def _start_add_link_rule(self, chat_id: int, user_id: int, source_id: int, query_id: str):
        """شروع افزودن قانون بلاک لینک"""
        workflow_manager.set_user_state(user_id, 'adding_link_rule', {
            'source_id': source_id,
            'step': 'type'
        })
        
        text = "🔗 *افزودن قانون بلاک لینک*\n\nچه نوع لینکی را می‌خواهید بلاک کنید؟"
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='🌐 لینک‌های خارجی', callback_data=f'linktype_external_{source_id}')],
            [InlineKeyboardButton(text='📱 لینک‌های تلگرام', callback_data=f'linktype_telegram_{source_id}')],
            [InlineKeyboardButton(text='🚫 هر دو نوع', callback_data=f'linktype_both_{source_id}')],
            [InlineKeyboardButton(text='❌ لغو', callback_data=f'rules_{source_id}')]
        ])
        
        self._edit_message(chat_id, text, keyboard, query_id)
    
    def _start_add_tag_rule(self, chat_id: int, user_id: int, source_id: int, query_id: str):
        """شروع افزودن قانون تگ"""
        workflow_manager.set_user_state(user_id, 'adding_tag_rule', {
            'source_id': source_id,
            'step': 'keywords'
        })
        
        text = "#️⃣ *افزودن قانون تگ*\n\nکلمات کلیدی را با کاما جدا کرده وارد کنید.\nاگر هر یک از این کلمات در پیام باشد، تگ اضافه می‌شود:\n\n*مثال:* اخبار، خبر، گزارش"
        
        self._edit_message(chat_id, text, InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='❌ لغو', callback_data=f'rules_{source_id}')]
        ]), query_id)
    
    def _start_test_rules(self, chat_id: int, user_id: int, source_id: int, query_id: str):
        """شروع تست قوانین"""
        workflow_manager.set_user_state(user_id, 'testing_rules', {'source_id': source_id})
        
        text = "🔄 *تست قوانین*\n\nمتن نمونه‌ای وارد کنید تا قوانین روی آن اعمال شود:"
        
        self._edit_message(chat_id, text, InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='❌ لغو', callback_data=f'source_detail_{source_id}')]
        ]), query_id)
    
    def _normalize_channel_url(self, url: str) -> str:
        """تصحیح فرمت URL کانال"""
        url = url.strip()
        
        # حذف @ از ابتدا
        if url.startswith('@'):
            url = url[1:]
        
        # اضافه کردن https://t.me/ اگر وجود نداشت
        if not url.startswith('https://t.me/'):
            if url.startswith('t.me/'):
                url = 'https://' + url
            else:
                url = 'https://t.me/' + url
        
        # بررسی اعتبار
        if not url.startswith('https://t.me/'):
            return "error"
        
        return url

def run_bot():
    """اجرای ربات"""
    logging.basicConfig(
        filename="ModularBot.log",
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # مهاجرت داده‌ها از JSON به SQLite
    print("مهاجرت داده‌ها...")
    db.migrate_from_json()
    print("مهاجرت کامل شد.")
    
    is_not_connected = True
    while is_not_connected:
        try:
            bot = telepot.DelegatorBot(config.bot_token, [
                include_callback_query_chat_id(
                    pave_event_space())(
                        per_chat_id(), create_open, ModularBot, timeout=900),
            ])
            MessageLoop(bot).run_as_thread()
            is_not_connected = False
            print("ربات مدیریت ورک فلو راه‌اندازی شد!")
            logging.info("Modular bot started successfully")
        except Exception as e:
            logging.error(f"Error starting bot: {e}")
            print(f"خطا در راه‌اندازی ربات: {e}")
            time.sleep(10)
    
    while True:
        time.sleep(10)

if __name__ == '__main__':
    run_bot()