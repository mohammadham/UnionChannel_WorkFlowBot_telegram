import datetime
import json
import time
import asyncio
import threading
from random import randint
import logging
from typing import Dict, List

from telethon.sync import TelegramClient
from telethon import functions, types
from telethon.tl.functions.messages import ImportChatInviteRequest

import config
from database import db
from rule_engine import rule_engine

class ModularClient:
    """کلاینت ماژولار برای مدیریت چندین ورک فلو"""
    
    def __init__(self):
        self.client = None
        self.running_workflows = {}  # {workflow_id: {'last_check': timestamp, 'thread': thread}}
        self.shutdown_flag = False
        
    def initialize_client(self):
        """راه‌اندازی کلاینت تلگرام"""
        api_id = config.api_id
        api_hash = config.api_hash
        
        is_not_connected = True
        attempts = 0
        max_attempts = 3
        
        while is_not_connected and not self.shutdown_flag and attempts < max_attempts:
            try:
                self.client = TelegramClient('UChannelModular', api_id, api_hash)
                # تلاش برای اتصال بدون user interaction در محیط تست
                self.client.start()
                is_not_connected = False
                logging.info("Telegram client connected successfully")
                print("کلاینت تلگرام متصل شد!")
            except Exception as e:
                attempts += 1
                logging.error(f"Error connecting to Telegram (attempt {attempts}): {e}")
                print(f"خطا در اتصال به تلگرام (تلاش {attempts}): {e}")
                
                if attempts < max_attempts:
                    print("تلاش مجدد در 30 ثانیه...")
                    time.sleep(30)
                else:
                    print("❌ اتصال به تلگرام ناموفق بود. لطفاً api_id و api_hash را بررسی کنید.")
                    print("⚠️ کلاینت فوروارد غیرفعال می‌شود اما ربات مدیریت همچنان کار می‌کند.")
                    return False
        
        return not is_not_connected
    
    def start_workflow_manager(self):
        """شروع مدیریت ورک فلوها"""
        while not self.shutdown_flag:
            try:
                self._check_and_start_workflows()
                time.sleep(30)  # بررسی هر 30 ثانیه
            except Exception as e:
                logging.error(f"Error in workflow manager: {e}")
                time.sleep(60)
    
    def _check_and_start_workflows(self):
        """بررسی و راه‌اندازی ورک فلوهای فعال"""
        active_workflows = db.get_workflows(active_only=True)
        
        # متوقف کردن ورک فلوهای غیرفعال
        for workflow_id in list(self.running_workflows.keys()):
            if not any(wf['id'] == workflow_id for wf in active_workflows):
                self._stop_workflow(workflow_id)
        
        # راه‌اندازی ورک فلوهای جدید یا به‌روزرسانی شده
        for workflow in active_workflows:
            workflow_id = workflow['id']
            
            if workflow_id not in self.running_workflows:
                self._start_workflow(workflow)
            else:
                # بررسی تغییر بازه زمانی
                current_interval = workflow['check_interval']
                if self.running_workflows[workflow_id].get('interval') != current_interval:
                    self._restart_workflow(workflow)
    
    def _start_workflow(self, workflow: Dict):
        """راه‌اندازی یک ورک فلو"""
        workflow_id = workflow['id']
        
        def workflow_thread():
            while workflow_id in self.running_workflows and not self.shutdown_flag:
                try:
                    self._process_workflow(workflow)
                    
                    # محاسبه زمان انتظار با تصادفی کردن ±10%
                    base_interval = workflow['check_interval']
                    random_factor = randint(90, 110) / 100.0
                    sleep_time = int(base_interval * random_factor)
                    
                    time.sleep(sleep_time)
                    
                except Exception as e:
                    logging.error(f"Error in workflow {workflow_id}: {e}")
                    time.sleep(60)  # در صورت خطا، 1 دقیقه صبر کن
        
        thread = threading.Thread(target=workflow_thread, daemon=True)
        thread.start()
        
        self.running_workflows[workflow_id] = {
            'thread': thread,
            'interval': workflow['check_interval'],
            'last_check': time.time()
        }
        
        logging.info(f"Started workflow: {workflow['name']} (ID: {workflow_id})")
        print(f"ورک فلو راه‌اندازی شد: {workflow['name']}")
    
    def _stop_workflow(self, workflow_id: int):
        """متوقف کردن ورک فلو"""
        if workflow_id in self.running_workflows:
            del self.running_workflows[workflow_id]
            logging.info(f"Stopped workflow ID: {workflow_id}")
            print(f"ورک فلو متوقف شد: {workflow_id}")
    
    def _restart_workflow(self, workflow: Dict):
        """راه‌اندازی مجدد ورک فلو"""
        workflow_id = workflow['id']
        self._stop_workflow(workflow_id)
        time.sleep(1)
        self._start_workflow(workflow)
    
    def _process_workflow(self, workflow: Dict):
        """پردازش یک ورک فلو"""
        workflow_id = workflow['id']
        target_channel = workflow['target_channel']
        template_before = workflow.get('template_before', '')
        template_after = workflow.get('template_after', '')
        
        source_channels = db.get_source_channels(workflow_id, active_only=True)
        
        if not source_channels:
            return
        
        messages_to_forward = []
        
        for source_channel in source_channels:
            try:
                channel_url = source_channel['channel_url']
                last_message_id = source_channel['last_message_id']
                source_channel_id = source_channel['id']
                
                # دریافت پیام‌های جدید
                new_messages = self._get_new_messages(channel_url, last_message_id)
                
                if new_messages:
                    # پردازش پیام‌ها با قوانین
                    processed_messages = []
                    
                    for msg in new_messages:
                        if hasattr(msg, 'message') and msg.message:
                            processed_text = rule_engine.process_message(
                                msg.message,
                                source_channel_id,
                                template_before,
                                template_after
                            )
                            
                            if processed_text is not None:
                                # پیام قابل فوروارد است
                                processed_messages.append({
                                    'original_msg': msg,
                                    'processed_text': processed_text,
                                    'source_channel': channel_url
                                })
                    
                    if processed_messages:
                        # فوروارد پیام‌ها
                        last_processed_id = self._forward_processed_messages(
                            processed_messages, target_channel
                        )
                        
                        if last_processed_id:
                            # به‌روزرسانی آخرین پیام
                            db.update_channel_last_message(source_channel_id, last_processed_id)
                
                # تاخیر بین کانال‌ها
                time.sleep(randint(2, 5))
                
            except Exception as e:
                logging.error(f"Error processing source channel {channel_url}: {e}")
                continue
    
    def _get_new_messages(self, channel_url: str, last_message_id: int) -> List:
        """دریافت پیام‌های جدید از کانال"""
        try:
            # مدیریت کانال‌های خصوصی
            if 'joinchat' in channel_url:
                channel_entity = self._handle_private_channel(channel_url)
            else:
                channel_entity = channel_url
            
            # دریافت پیام‌ها
            messages = self.client(functions.messages.GetHistoryRequest(
                peer=channel_entity,
                offset_id=0,
                offset_date=0,
                add_offset=0,
                limit=50,
                max_id=0,
                min_id=last_message_id,
                hash=0
            ))
            
            return messages.messages
            
        except Exception as e:
            logging.error(f"Error getting messages from {channel_url}: {e}")
            return []
    
    def _handle_private_channel(self, channel_url: str):
        """مدیریت کانال‌های خصوصی"""
        try:
            # استخراج hash از لینک
            parts = channel_url.split('/')
            invite_hash = parts[-1]
            
            # بررسی اعتبار لینک
            self.client(functions.messages.CheckChatInviteRequest(hash=invite_hash))
            
            # عضویت در کانال
            try:
                updates = self.client(ImportChatInviteRequest(invite_hash))
                # آرشیو کردن کانال
                self.client.edit_folder(updates.chats, 1)
                return updates.chats[0]
            except:
                # احتمالاً قبلاً عضو بوده
                pass
            
            return channel_url
            
        except Exception as e:
            logging.error(f"Error handling private channel {channel_url}: {e}")
            raise
    
    def _forward_processed_messages(self, processed_messages: List[Dict], target_channel: str) -> int:
        """فوروارد پیام‌های پردازش شده"""
        try:
            last_message_id = None
            
            for msg_data in processed_messages:
                original_msg = msg_data['original_msg']
                processed_text = msg_data['processed_text']
                
                # اگر متن تغییر کرده، پیام سفارشی بفرست
                if processed_text != original_msg.message:
                    self.client.send_message(target_channel, processed_text)
                else:
                    # فوروارد معمولی
                    self.client(functions.messages.ForwardMessagesRequest(
                        from_peer=msg_data['source_channel'],
                        id=[original_msg.id],
                        to_peer=target_channel,
                        with_my_score=True
                    ))
                
                last_message_id = original_msg.id
                
                # تاخیر بین پیام‌ها
                time.sleep(randint(1, 3))
            
            return last_message_id
            
        except Exception as e:
            logging.error(f"Error forwarding messages: {e}")
            return None
    
    def _get_last_message_id(self, channel_url: str) -> int:
        """دریافت آخرین پیام کانال"""
        try:
            messages = self.client(functions.messages.GetHistoryRequest(
                peer=channel_url,
                offset_id=0,
                offset_date=0,
                add_offset=0,
                limit=1,
                max_id=0,
                min_id=0,
                hash=0
            ))
            
            if messages.messages:
                return messages.messages[0].id
            return 0
            
        except Exception as e:
            logging.error(f"Error getting last message ID from {channel_url}: {e}")
            return 0
    
    def initialize_new_channels(self):
        """راه‌اندازی اولیه کانال‌های جدید"""
        try:
            workflows = db.get_workflows(active_only=True)
            
            for workflow in workflows:
                sources = db.get_source_channels(workflow['id'], active_only=True)
                
                for source in sources:
                    if source['last_message_id'] == 0:
                        # کانال جدید، تنظیم آخرین پیام
                        last_id = self._get_last_message_id(source['channel_url'])
                        if last_id > 0:
                            db.update_channel_last_message(source['id'], last_id)
                            print(f"کانال {source['channel_url']} راه‌اندازی شد - آخرین پیام: {last_id}")
        
        except Exception as e:
            logging.error(f"Error initializing new channels: {e}")
    
    def run(self):
        """اجرای کلاینت"""
        logging.basicConfig(
            filename="ModularClient.log",
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        
        print("راه‌اندازی کلاینت ماژولار...")
        
        # اتصال به تلگرام
        connected = self.initialize_client()
        
        if not connected:
            print("⚠️ کلاینت فوروارد غیرفعال است. فقط ربات مدیریت در دسترس است.")
            # نگه داشتن thread برای ربات مدیریت
            try:
                while not self.shutdown_flag:
                    time.sleep(60)
            except KeyboardInterrupt:
                print("\n🛑 خروج از برنامه...")
            return
        
        # راه‌اندازی اولیه کانال‌ها
        self.initialize_new_channels()
        
        # شروع مدیریت ورک فلوها
        print("شروع مدیریت ورک فلوها...")
        
        try:
            self.start_workflow_manager()
        except KeyboardInterrupt:
            print("\nخروج از برنامه...")
            self.shutdown_flag = True
            if self.client:
                self.client.disconnect()

def run_client():
    """اجرای کلاینت"""
    client = ModularClient()
    client.run()

if __name__ == '__main__':
    run_client()