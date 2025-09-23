import sqlite3
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any

class DatabaseManager:
    def __init__(self, db_path: str = "data/bot_database.db"):
        self.db_path = db_path
        self.ensure_data_directory()
        self.init_database()
        
    def ensure_data_directory(self):
        """اطمینان از وجود پوشه data"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def get_connection(self):
        """ایجاد اتصال به پایگاه داده"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """ایجاد جداول پایگاه داده"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # جدول ورک فلوها
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS workflows (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                target_channel TEXT NOT NULL,
                description TEXT,
                check_interval INTEGER DEFAULT 180,  -- بازه بررسی به ثانیه (3 دقیقه پیش‌فرض)
                is_active BOOLEAN DEFAULT 1,
                template_before TEXT DEFAULT '',
                template_after TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول کانال‌های منبع
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS source_channels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                workflow_id INTEGER NOT NULL,
                channel_url TEXT NOT NULL,
                last_message_id INTEGER DEFAULT 0,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (workflow_id) REFERENCES workflows (id) ON DELETE CASCADE,
                UNIQUE(workflow_id, channel_url)
            )
        ''')
        
        # جدول قوانین
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS channel_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_channel_id INTEGER NOT NULL,
                rule_type TEXT NOT NULL,  -- 'replace', 'block_if_contains', 'remove_text', 'block_links', 'add_tags'
                rule_data TEXT NOT NULL,  -- JSON data for the rule
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (source_channel_id) REFERENCES source_channels (id) ON DELETE CASCADE
            )
        ''')
        
        # جدول قوانین تبلیغات (از سیستم قبلی)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ad_rules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                rule_text TEXT UNIQUE NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول تنظیمات کلی
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    # === مدیریت ورک فلوها ===
    def create_workflow(self, name: str, target_channel: str, description: str = "", 
                       check_interval: int = 180) -> int:
        """ایجاد ورک فلو جدید"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO workflows (name, target_channel, description, check_interval)
            VALUES (?, ?, ?, ?)
        ''', (name, target_channel, description, check_interval))
        
        workflow_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return workflow_id
    
    def get_workflows(self, active_only: bool = True) -> List[Dict]:
        """دریافت لیست ورک فلوها"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM workflows"
        if active_only:
            query += " WHERE is_active = 1"
        query += " ORDER BY name"
        
        cursor.execute(query)
        workflows = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return workflows
    
    def get_workflow(self, workflow_id: int) -> Optional[Dict]:
        """دریافت ورک فلو خاص"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM workflows WHERE id = ?", (workflow_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def update_workflow(self, workflow_id: int, **kwargs) -> bool:
        """به‌روزرسانی ورک فلو"""
        if not kwargs:
            return False
            
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # ساخت query به‌روزرسانی
        fields = []
        values = []
        for key, value in kwargs.items():
            fields.append(f"{key} = ?")
            values.append(value)
        
        values.append(workflow_id)
        query = f"UPDATE workflows SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        
        cursor.execute(query, values)
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    def delete_workflow(self, workflow_id: int) -> bool:
        """حذف ورک فلو"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM workflows WHERE id = ?", (workflow_id,))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    # === مدیریت کانال‌های منبع ===
    def add_source_channel(self, workflow_id: int, channel_url: str) -> int:
        """اضافه کردن کانال منبع"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO source_channels (workflow_id, channel_url)
                VALUES (?, ?)
            ''', (workflow_id, channel_url))
            
            channel_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return channel_id
        except sqlite3.IntegrityError:
            conn.close()
            return -1  # کانال قبلاً اضافه شده
    
    def get_source_channels(self, workflow_id: int, active_only: bool = True) -> List[Dict]:
        """دریافت کانال‌های منبع ورک فلو"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM source_channels WHERE workflow_id = ?"
        params = [workflow_id]
        
        if active_only:
            query += " AND is_active = 1"
        
        cursor.execute(query, params)
        channels = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return channels
    
    def update_channel_last_message(self, channel_id: int, message_id: int):
        """به‌روزرسانی آخرین پیام کانال"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE source_channels 
            SET last_message_id = ? 
            WHERE id = ?
        ''', (message_id, channel_id))
        
        conn.commit()
        conn.close()
    
    def remove_source_channel(self, channel_id: int) -> bool:
        """حذف کانال منبع"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM source_channels WHERE id = ?", (channel_id,))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    # === مدیریت قوانین ===
    def add_channel_rule(self, source_channel_id: int, rule_type: str, rule_data: Dict) -> int:
        """اضافه کردن قانون به کانال"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO channel_rules (source_channel_id, rule_type, rule_data)
            VALUES (?, ?, ?)
        ''', (source_channel_id, rule_type, json.dumps(rule_data, ensure_ascii=False)))
        
        rule_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return rule_id
    
    def get_channel_rules(self, source_channel_id: int, active_only: bool = True) -> List[Dict]:
        """دریافت قوانین کانال"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM channel_rules WHERE source_channel_id = ?"
        params = [source_channel_id]
        
        if active_only:
            query += " AND is_active = 1"
        
        cursor.execute(query, params)
        rules = []
        for row in cursor.fetchall():
            rule = dict(row)
            rule['rule_data'] = json.loads(rule['rule_data'])
            rules.append(rule)
        
        conn.close()
        return rules
    
    def remove_channel_rule(self, rule_id: int) -> bool:
        """حذف قانون"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM channel_rules WHERE id = ?", (rule_id,))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    # === مدیریت قوانین تبلیغات ===
    def add_ad_rule(self, rule_text: str) -> bool:
        """اضافه کردن قانون تبلیغات"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO ad_rules (rule_text)
                VALUES (?)
            ''', (rule_text,))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            conn.close()
            return False
    
    def get_ad_rules(self, active_only: bool = True) -> List[str]:
        """دریافت قوانین تبلیغات"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT rule_text FROM ad_rules"
        if active_only:
            query += " WHERE is_active = 1"
        
        cursor.execute(query)
        rules = [row[0] for row in cursor.fetchall()]
        conn.close()
        return rules
    
    def remove_ad_rule(self, rule_text: str) -> bool:
        """حذف قانون تبلیغات"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM ad_rules WHERE rule_text = ?", (rule_text,))
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return success
    
    # === مدیریت تنظیمات ===
    def set_setting(self, key: str, value: str):
        """تنظیم پارامتر"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO settings (key, value, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
        ''', (key, value))
        
        conn.commit()
        conn.close()
    
    def get_setting(self, key: str, default_value: str = None) -> Optional[str]:
        """دریافت پارامتر"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        conn.close()
        
        return row[0] if row else default_value
    
    # === مهاجرت داده‌ها ===
    def migrate_from_json(self):
        """مهاجرت داده‌ها از فایل‌های JSON"""
        try:
            # مهاجرت کانال‌ها
            if os.path.exists('data/channels.json'):
                with open('data/channels.json', 'r', encoding='utf-8') as f:
                    channels_data = json.load(f)
                
                # ایجاد ورک فلو پیش‌فرض
                workflow_id = self.create_workflow(
                    name="Default Workflow",
                    target_channel="-1002546879743",  # از config
                    description="Migrated from original system"
                )
                
                # اضافه کردن کانال‌ها
                for channel_url, last_msg_id in channels_data.items():
                    channel_id = self.add_source_channel(workflow_id, channel_url)
                    if channel_id > 0:
                        self.update_channel_last_message(channel_id, last_msg_id)
            
            # مهاجرت قوانین تبلیغات
            if os.path.exists('data/ads.json'):
                with open('data/ads.json', 'r', encoding='utf-8') as f:
                    ads_data = json.load(f)
                
                # تنظیم وضعیت فعال/غیرفعال
                is_enabled = ads_data.get('enable', 1) == 1
                self.set_setting('ads_enabled', '1' if is_enabled else '0')
                
                # اضافه کردن قوانین
                for rule_text, _ in ads_data.items():
                    if rule_text != 'enable':
                        self.add_ad_rule(rule_text)
            
            return True
        except Exception as e:
            print(f"Error during migration: {e}")
            return False

# نمونه سازی کلاس
db = DatabaseManager()