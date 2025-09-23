import re
import json
from typing import Dict, List, Optional, Tuple
from database import db

# Import advanced engine
try:
    from advanced_rule_engine import advanced_engine
    ADVANCED_ENGINE_AVAILABLE = True
except ImportError:
    ADVANCED_ENGINE_AVAILABLE = False

class RuleEngine:
    """موتور پردازش قوانین پیام‌ها - حالت سازگاری"""
    
    def __init__(self):
        self.rule_processors = {
            'replace': self._process_replace_rule,
            'block_if_contains': self._process_block_rule,
            'remove_text': self._process_remove_rule,
            'block_links': self._process_link_rule,
            'add_tags': self._process_tag_rule
        }
    
    def process_message(self, message_text: str, source_channel_id: int, 
                       workflow_template_before: str = "", 
                       workflow_template_after: str = "") -> Optional[str]:
        """
        پردازش پیام بر اساس قوانین تعریف شده
        
        Args:
            message_text: متن پیام اصلی
            source_channel_id: شناسه کانال منبع
            workflow_template_before: قالب قبل از پیام
            workflow_template_after: قالب بعد از پیام
            
        Returns:
            متن نهایی پیام یا None اگر باید بلاک شود
        """
        
        # استفاده از موتور پیشرفته اگر در دسترس باشد
        if ADVANCED_ENGINE_AVAILABLE:
            return advanced_engine.process_message(
                message_text, source_channel_id,
                workflow_template_before, workflow_template_after
            )
        
        # حالت سازگاری - موتور قدیمی
        return self._legacy_process_message(
            message_text, source_channel_id,
            workflow_template_before, workflow_template_after
        )
    
    def _legacy_process_message(self, message_text: str, source_channel_id: int, 
                               workflow_template_before: str = "", 
                               workflow_template_after: str = "") -> Optional[str]:
        """موتور قدیمی برای سازگاری"""
        
        # بررسی قوانین تبلیغات کلی
        if self._check_ad_rules(message_text):
            return None
        
        # دریافت قوانین کانال
        rules = db.get_channel_rules(source_channel_id)
        
        current_text = message_text
        tags = []
        
        # پردازش قوانین به ترتیب اولویت
        for rule in sorted(rules, key=lambda x: self._get_rule_priority(x['rule_type'])):
            rule_type = rule['rule_type']
            rule_data = rule['rule_data']
            
            if rule_type == 'block_if_contains' or rule_type == 'block_links':
                # قوانین بلاک کردن
                should_block = self.rule_processors[rule_type](current_text, rule_data)
                if should_block:
                    return None
            
            elif rule_type == 'add_tags':
                # جمع‌آوری تگ‌ها
                found_tags = self.rule_processors[rule_type](current_text, rule_data)
                tags.extend(found_tags)
            
            else:
                # قوانین تغییر متن
                current_text = self.rule_processors[rule_type](current_text, rule_data)
                if current_text is None:
                    return None
        
        # اعمال قالب ورک فلو
        final_text = self._apply_workflow_template(
            current_text, workflow_template_before, workflow_template_after
        )
        
        # اضافه کردن تگ‌ها
        if tags:
            unique_tags = list(set(tags))  # حذف تگ‌های تکراری
            tags_text = " " + " ".join([f"#{tag}" for tag in unique_tags])
            final_text += tags_text
        
        return final_text
    
    def _get_rule_priority(self, rule_type: str) -> int:
        """تعیین اولویت اجرای قوانین"""
        priority_map = {
            'block_if_contains': 1,  # اول بررسی شود
            'block_links': 2,
            'replace': 3,
            'remove_text': 4,
            'add_tags': 5  # آخر اجرا شود
        }
        return priority_map.get(rule_type, 99)
    
    def _check_ad_rules(self, text: str) -> bool:
        """بررسی قوانین تبلیغات کلی"""
        ads_enabled = db.get_setting('ads_enabled', '1') == '1'
        if not ads_enabled:
            return False
        
        ad_rules = db.get_ad_rules()
        text_lower = text.lower()
        
        for rule in ad_rules:
            if rule.lower() in text_lower:
                return True
        
        return False
    
    def _process_replace_rule(self, text: str, rule_data: Dict) -> str:
        """پردازش قانون جایگزینی"""
        replacements = rule_data.get('replacements', [])
        current_text = text
        
        for replacement in replacements:
            old_text = replacement.get('old', '')
            new_text = replacement.get('new', '')
            case_sensitive = replacement.get('case_sensitive', False)
            use_regex = replacement.get('use_regex', False)
            
            if use_regex:
                try:
                    flags = 0 if case_sensitive else re.IGNORECASE
                    current_text = re.sub(old_text, new_text, current_text, flags=flags)
                except re.error:
                    continue  # در صورت خطا در regex، رد کن
            else:
                if case_sensitive:
                    current_text = current_text.replace(old_text, new_text)
                else:
                    # جایگزینی غیرحساس به حروف
                    pattern = re.escape(old_text)
                    current_text = re.sub(pattern, new_text, current_text, flags=re.IGNORECASE)
        
        return current_text
    
    def _process_block_rule(self, text: str, rule_data: Dict) -> bool:
        """پردازش قانون بلاک کردن پیام"""
        block_patterns = rule_data.get('patterns', [])
        text_lower = text.lower()
        
        for pattern in block_patterns:
            pattern_text = pattern.get('text', '').lower()
            use_regex = pattern.get('use_regex', False)
            
            if use_regex:
                try:
                    if re.search(pattern_text, text, re.IGNORECASE):
                        return True
                except re.error:
                    continue
            else:
                if pattern_text in text_lower:
                    return True
        
        return False
    
    def _process_remove_rule(self, text: str, rule_data: Dict) -> str:
        """پردازش قانون حذف متن"""
        remove_patterns = rule_data.get('patterns', [])
        current_text = text
        
        for pattern in remove_patterns:
            pattern_text = pattern.get('text', '')
            use_regex = pattern.get('use_regex', False)
            case_sensitive = pattern.get('case_sensitive', False)
            
            if use_regex:
                try:
                    flags = 0 if case_sensitive else re.IGNORECASE
                    current_text = re.sub(pattern_text, '', current_text, flags=flags)
                except re.error:
                    continue
            else:
                if case_sensitive:
                    current_text = current_text.replace(pattern_text, '')
                else:
                    pattern_escaped = re.escape(pattern_text)
                    current_text = re.sub(pattern_escaped, '', current_text, flags=re.IGNORECASE)
        
        # پاک کردن فضاهای اضافی
        current_text = re.sub(r'\s+', ' ', current_text).strip()
        
        return current_text
    
    def _process_link_rule(self, text: str, rule_data: Dict) -> bool:
        """پردازش قانون بلاک لینک‌ها"""
        block_external_links = rule_data.get('block_external_links', False)
        block_telegram_links = rule_data.get('block_telegram_links', False)
        allowed_domains = rule_data.get('allowed_domains', [])
        allowed_telegram_channels = rule_data.get('allowed_telegram_channels', [])
        
        # الگوهای لینک
        url_pattern = r'https?://[^\s]+'
        telegram_pattern = r'(?:https?://)?(?:t\.me/|@)[^\s]+'
        
        urls = re.findall(url_pattern, text)
        telegram_links = re.findall(telegram_pattern, text)
        
        # بررسی لینک‌های خارجی
        if block_external_links and urls:
            for url in urls:
                # بررسی اینکه آیا لینک در دامنه‌های مجاز است
                is_allowed = False
                for domain in allowed_domains:
                    if domain.lower() in url.lower():
                        is_allowed = True
                        break
                
                if not is_allowed:
                    return True  # بلاک کن
        
        # بررسی لینک‌های تلگرام
        if block_telegram_links and telegram_links:
            for tg_link in telegram_links:
                # تبدیل به فرمت استاندارد
                clean_link = tg_link.replace('https://', '').replace('http://', '')
                clean_link = clean_link.replace('t.me/', '@').replace('@', '')
                
                is_allowed = False
                for allowed_channel in allowed_telegram_channels:
                    allowed_clean = allowed_channel.replace('@', '').lower()
                    if allowed_clean in clean_link.lower():
                        is_allowed = True
                        break
                
                if not is_allowed:
                    return True  # بلاک کن
        
        return False
    
    def _process_tag_rule(self, text: str, rule_data: Dict) -> List[str]:
        """پردازش قانون اضافه کردن تگ"""
        tag_rules = rule_data.get('tag_rules', [])
        found_tags = []
        
        for tag_rule in tag_rules:
            keywords = tag_rule.get('keywords', [])
            tag = tag_rule.get('tag', '')
            
            if not tag:
                continue
            
            text_lower = text.lower()
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    found_tags.append(tag)
                    break  # اولین کلمه کافی است
        
        return found_tags
    
    def _apply_workflow_template(self, text: str, template_before: str, 
                                template_after: str) -> str:
        """اعمال قالب ورک فلو"""
        result = text
        
        if template_before.strip():
            result = template_before + "\n\n" + result
        
        if template_after.strip():
            result = result + "\n\n" + template_after
        
        return result
    
    # === متدهای کمکی برای مدیریت قوانین ===
    
    def add_replace_rule(self, source_channel_id: int, old_text: str, new_text: str, 
                        case_sensitive: bool = False, use_regex: bool = False) -> int:
        """اضافه کردن قانون جایگزینی"""
        rule_data = {
            'replacements': [{
                'old': old_text,
                'new': new_text,
                'case_sensitive': case_sensitive,
                'use_regex': use_regex
            }]
        }
        return db.add_channel_rule(source_channel_id, 'replace', rule_data)
    
    def add_block_rule(self, source_channel_id: int, patterns: List[str], 
                      use_regex: bool = False) -> int:
        """اضافه کردن قانون بلاک"""
        rule_data = {
            'patterns': [{'text': pattern, 'use_regex': use_regex} for pattern in patterns]
        }
        return db.add_channel_rule(source_channel_id, 'block_if_contains', rule_data)
    
    def add_remove_rule(self, source_channel_id: int, patterns: List[str], 
                       case_sensitive: bool = False, use_regex: bool = False) -> int:
        """اضافه کردن قانون حذف متن"""
        rule_data = {
            'patterns': [{'text': pattern, 'case_sensitive': case_sensitive, 'use_regex': use_regex} 
                        for pattern in patterns]
        }
        return db.add_channel_rule(source_channel_id, 'remove_text', rule_data)
    
    def add_link_block_rule(self, source_channel_id: int, block_external: bool = True, 
                           block_telegram: bool = True, allowed_domains: List[str] = [],
                           allowed_telegram_channels: List[str] = []) -> int:
        """اضافه کردن قانون بلاک لینک"""
        rule_data = {
            'block_external_links': block_external,
            'block_telegram_links': block_telegram,
            'allowed_domains': allowed_domains,
            'allowed_telegram_channels': allowed_telegram_channels
        }
        return db.add_channel_rule(source_channel_id, 'block_links', rule_data)
    
    def add_tag_rule(self, source_channel_id: int, keywords: List[str], tag: str) -> int:
        """اضافه کردن قانون تگ"""
        rule_data = {
            'tag_rules': [{
                'keywords': keywords,
                'tag': tag
            }]
        }
        return db.add_channel_rule(source_channel_id, 'add_tags', rule_data)

# نمونه سازی کلاس
rule_engine = RuleEngine()