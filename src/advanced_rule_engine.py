#!/usr/bin/env python3
"""
موتور قوانین پیشرفته - فاز 3
Advanced Rule Engine with improved performance, caching, and debugging capabilities
"""

import re
import json
import time
import logging
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any, Union
from functools import lru_cache
from database import db

class RulePriority:
    """سطوح اولویت قوانین"""
    CRITICAL = 1    # اولویت بحرانی - اول اجرا شود
    HIGH = 2        # اولویت بالا
    NORMAL = 3      # اولویت معمولی
    LOW = 4         # اولویت پایین

class AdvancedRuleEngine:
    """موتور قوانین پیشرفته"""
    
    def __init__(self):
        # پردازشگرهای قوانین
        self.rule_processors = {
            'replace': self._process_replace_rule,
            'block_if_contains': self._process_block_rule,
            'remove_text': self._process_remove_rule,
            'block_links': self._process_link_rule,
            'add_tags': self._process_tag_rule,
            'advanced_regex': self._process_advanced_regex_rule,
            'conditional': self._process_conditional_rule,
            'smart_filter': self._process_smart_filter_rule
        }
        
        # کش برای compiled regex patterns
        self._regex_cache = {}
        self._rule_cache = {}
        
        # آمارگیری
        self.stats = {
            'processed_messages': 0,
            'blocked_messages': 0,
            'rule_applications': 0,
            'cache_hits': 0,
            'errors': 0
        }
        
        # لاگر
        self.logger = logging.getLogger(__name__)
        
        # الگوهای regex پیش‌تعریف شده
        self.predefined_patterns = {
            'phone_numbers': {
                'pattern': r'(\+98|0)?9\d{9}',
                'description': 'شماره تلفن ایرانی'
            },
            'email_addresses': {
                'pattern': r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
                'description': 'آدرس ایمیل'
            },
            'urls': {
                'pattern': r'https?://[^\s]+',
                'description': 'لینک‌های HTTP/HTTPS'
            },
            'telegram_channels': {
                'pattern': r'@[a-zA-Z0-9_]+',
                'description': 'کانال‌های تلگرام'
            },
            'telegram_links': {
                'pattern': r'(?:https?://)?(?:t\.me/|telegram\.me/)[^\s]+',
                'description': 'لینک‌های تلگرام'
            },
            'hashtags': {
                'pattern': r'#[\w\u0600-\u06FF]+',
                'description': 'هشتگ‌ها'
            },
            'mentions': {
                'pattern': r'@[\w\u0600-\u06FF]+',
                'description': 'منشن‌ها'
            },
            'credit_cards': {
                'pattern': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
                'description': 'شماره کارت اعتباری'
            },
            'iranian_national_id': {
                'pattern': r'\b\d{10}\b',
                'description': 'کد ملی ایرانی'
            },
            'persian_text': {
                'pattern': r'[\u0600-\u06FF\u200c\u200d]+',
                'description': 'متن فارسی'
            },
            'english_text': {
                'pattern': r'[a-zA-Z]+',
                'description': 'متن انگلیسی'
            },
            'numbers': {
                'pattern': r'\d+',
                'description': 'اعداد'
            },
            'price_patterns': {
                'pattern': r'(?:\d{1,3}(?:[,.\s]\d{3})*|[\d,.\s]+)\s*(?:تومان|ریال|درهم|دلار|يورو|\$|€)',
                'description': 'الگوهای قیمت'
            },
            'spam_words': {
                'pattern': r'(?:تبلیغات|فروش|خرید|ویژه|تخفیف|رایگان|کلیک|لینک)',
                'description': 'کلمات اسپم'
            }
        }
    
    def process_message(self, message_text: str, source_channel_id: int, 
                       workflow_template_before: str = "", 
                       workflow_template_after: str = "") -> Optional[str]:
        """
        پردازش پیام بر اساس قوانین تعریف شده - نسخه بهبود یافته
        
        Args:
            message_text: متن پیام اصلی
            source_channel_id: شناسه کانال منبع
            workflow_template_before: قالب قبل از پیام
            workflow_template_after: قالب بعد از پیام
            
        Returns:
            متن نهایی پیام یا None اگر باید بلاک شود
        """
        start_time = time.time()
        self.stats['processed_messages'] += 1
        
        try:
            # مرحله 1: بررسی قوانین تبلیغات کلی
            if self._check_ad_rules(message_text):
                self.stats['blocked_messages'] += 1
                self._log_rule_execution('global_ad_filter', message_text, None, time.time() - start_time, 'blocked')
                return None
            
            # مرحله 2: دریافت قوانین کانال با cache
            cache_key = f"rules_{source_channel_id}"
            rules = self._get_cached_rules(cache_key, source_channel_id)
            
            if not rules:
                # اعمال فقط قالب ورک فلو
                final_text = self._apply_workflow_template(
                    message_text, workflow_template_before, workflow_template_after
                )
                self._log_rule_execution('no_rules', message_text, final_text, time.time() - start_time, 'processed')
                return final_text
            
            # مرحله 3: پردازش قوانین با اولویت‌بندی پیشرفته
            current_text = message_text
            tags = []
            applied_rules = []
            
            # مرتب‌سازی قوانین بر اساس اولویت پیشرفته
            sorted_rules = self._sort_rules_by_priority(rules)
            
            for rule in sorted_rules:
                rule_start_time = time.time()
                rule_type = rule['rule_type']
                rule_data = rule['rule_data']
                rule_id = rule['id']
                
                # بررسی شرایط قانون
                if not self._check_rule_conditions(rule, applied_rules, current_text):
                    continue
                
                self.stats['rule_applications'] += 1
                
                # اجرای قانون
                if rule_type in ['block_if_contains', 'block_links', 'smart_filter']:
                    should_block = self.rule_processors[rule_type](current_text, rule_data)
                    if should_block:
                        self.stats['blocked_messages'] += 1
                        self._log_rule_execution(f'{rule_type}_{rule_id}', message_text, None, 
                                               time.time() - start_time, 'blocked')
                        return None
                
                elif rule_type == 'add_tags':
                    found_tags = self.rule_processors[rule_type](current_text, rule_data)
                    tags.extend(found_tags)
                    applied_rules.append(rule_id)
                
                else:
                    # قوانین تغییر متن
                    result = self.rule_processors[rule_type](current_text, rule_data)
                    if result is None:
                        self.stats['blocked_messages'] += 1
                        self._log_rule_execution(f'{rule_type}_{rule_id}', message_text, None,
                                               time.time() - start_time, 'blocked')
                        return None
                    
                    current_text = result
                    applied_rules.append(rule_id)
                
                # لاگ اجرای قانون
                rule_time = time.time() - rule_start_time
                self._log_rule_execution(f'{rule_type}_{rule_id}', message_text, current_text, rule_time, 'applied')
            
            # مرحله 4: اعمال قالب ورک فلو
            final_text = self._apply_workflow_template(
                current_text, workflow_template_before, workflow_template_after
            )
            
            # مرحله 5: اضافه کردن تگ‌ها
            if tags:
                unique_tags = list(set(tags))
                tags_text = " " + " ".join([f"#{tag}" for tag in unique_tags])
                final_text += tags_text
            
            # لاگ نهایی
            total_time = time.time() - start_time
            self._log_rule_execution('final_processing', message_text, final_text, total_time, 'completed')
            
            return final_text
            
        except Exception as e:
            self.stats['errors'] += 1
            self.logger.error(f"Error processing message: {e}")
            return message_text  # در صورت خطا، متن اصلی را برگردان
    
    def _get_cached_rules(self, cache_key: str, source_channel_id: int) -> List[Dict]:
        """دریافت قوانین با cache"""
        if cache_key in self._rule_cache:
            cache_time, rules = self._rule_cache[cache_key]
            # cache معتبر برای 5 دقیقه
            if time.time() - cache_time < 300:
                self.stats['cache_hits'] += 1
                return rules
        
        # دریافت از پایگاه داده
        rules = db.get_channel_rules(source_channel_id)
        self._rule_cache[cache_key] = (time.time(), rules)
        return rules
    
    def _sort_rules_by_priority(self, rules: List[Dict]) -> List[Dict]:
        """مرتب‌سازی قوانین بر اساس اولویت پیشرفته"""
        def get_priority_score(rule):
            rule_data = rule.get('rule_data', {})
            priority = rule_data.get('priority', RulePriority.NORMAL)
            rule_type = rule['rule_type']
            
            # اولویت پایه
            base_priority = priority
            
            # اولویت بر اساس نوع قانون
            type_priorities = {
                'block_if_contains': 1,
                'block_links': 2,
                'smart_filter': 3,
                'conditional': 4,
                'advanced_regex': 5,
                'replace': 6,
                'remove_text': 7,
                'add_tags': 8
            }
            
            type_priority = type_priorities.get(rule_type, 9)
            
            # محاسبه امتیاز نهایی
            return (base_priority * 10) + type_priority
        
        return sorted(rules, key=get_priority_score)
    
    def _check_rule_conditions(self, rule: Dict, applied_rules: List[int], current_text: str) -> bool:
        """بررسی شرایط اجرای قانون"""
        rule_data = rule.get('rule_data', {})
        
        # بررسی وابستگی‌ها
        dependencies = rule_data.get('dependencies', [])
        for dep in dependencies:
            if dep not in applied_rules:
                return False
        
        # بررسی conflict resolution
        conflicts = rule_data.get('conflicts', [])
        for conflict in conflicts:
            if conflict in applied_rules:
                return False
        
        # بررسی شرایط شرطی
        conditions = rule_data.get('conditions', [])
        for condition in conditions:
            if not self._evaluate_condition(condition, current_text):
                return False
        
        return True
    
    def _evaluate_condition(self, condition: Dict, text: str) -> bool:
        """ارزیابی شرایط قانون"""
        condition_type = condition.get('type', 'contains')
        value = condition.get('value', '')
        
        if condition_type == 'contains':
            return value.lower() in text.lower()
        elif condition_type == 'not_contains':
            return value.lower() not in text.lower()
        elif condition_type == 'regex':
            pattern = self._get_compiled_regex(value)
            return bool(pattern.search(text))
        elif condition_type == 'length_min':
            return len(text) >= int(value)
        elif condition_type == 'length_max':
            return len(text) <= int(value)
        
        return True
    
    @lru_cache(maxsize=100)
    def _get_compiled_regex(self, pattern: str, flags: int = 0) -> re.Pattern:
        """دریافت compiled regex pattern با cache"""
        cache_key = f"{pattern}_{flags}"
        if cache_key not in self._regex_cache:
            try:
                self._regex_cache[cache_key] = re.compile(pattern, flags)
            except re.error as e:
                self.logger.error(f"Invalid regex pattern: {pattern} - {e}")
                # fallback به pattern ساده
                self._regex_cache[cache_key] = re.compile(re.escape(pattern), flags)
        
        return self._regex_cache[cache_key]
    
    def _process_advanced_regex_rule(self, text: str, rule_data: Dict) -> Union[str, bool]:
        """پردازش قوانین regex پیشرفته"""
        action = rule_data.get('action', 'replace')  # replace, remove, block, extract
        patterns = rule_data.get('patterns', [])
        
        if action == 'block':
            # بررسی برای بلاک کردن
            for pattern_data in patterns:
                pattern_name = pattern_data.get('pattern_name')
                custom_pattern = pattern_data.get('custom_pattern')
                
                if pattern_name and pattern_name in self.predefined_patterns:
                    pattern = self.predefined_patterns[pattern_name]['pattern']
                elif custom_pattern:
                    pattern = custom_pattern
                else:
                    continue
                
                regex = self._get_compiled_regex(pattern, re.IGNORECASE)
                if regex.search(text):
                    return True
            return False
        
        elif action in ['replace', 'remove']:
            current_text = text
            for pattern_data in patterns:
                pattern_name = pattern_data.get('pattern_name')
                custom_pattern = pattern_data.get('custom_pattern')
                replacement = pattern_data.get('replacement', '' if action == 'remove' else '$0')
                
                if pattern_name and pattern_name in self.predefined_patterns:
                    pattern = self.predefined_patterns[pattern_name]['pattern']
                elif custom_pattern:
                    pattern = custom_pattern
                else:
                    continue
                
                regex = self._get_compiled_regex(pattern, re.IGNORECASE)
                current_text = regex.sub(replacement, current_text)
            
            return current_text.strip()
        
        return text
    
    def _process_conditional_rule(self, text: str, rule_data: Dict) -> Union[str, bool, None]:
        """پردازش قوانین شرطی"""
        conditions = rule_data.get('conditions', [])
        actions = rule_data.get('actions', [])
        
        # بررسی تمام شرایط
        all_conditions_met = True
        for condition in conditions:
            if not self._evaluate_condition(condition, text):
                all_conditions_met = False
                break
        
        if not all_conditions_met:
            return text
        
        # اجرای actions
        current_text = text
        for action in actions:
            action_type = action.get('type', 'replace')
            
            if action_type == 'block':
                return None
            elif action_type == 'replace':
                old_text = action.get('old', '')
                new_text = action.get('new', '')
                current_text = current_text.replace(old_text, new_text)
            elif action_type == 'remove':
                remove_text = action.get('text', '')
                current_text = current_text.replace(remove_text, '')
        
        return current_text
    
    def _process_smart_filter_rule(self, text: str, rule_data: Dict) -> bool:
        """پردازش فیلتر هوشمند"""
        # فیلتر بر اساس طول متن
        min_length = rule_data.get('min_length', 0)
        max_length = rule_data.get('max_length', float('inf'))
        
        if not (min_length <= len(text) <= max_length):
            return True
        
        # فیلتر بر اساس نسبت زبان فارسی
        persian_ratio = rule_data.get('persian_ratio', 0)
        if persian_ratio > 0:
            persian_chars = len(re.findall(r'[\u0600-\u06FF]', text))
            total_chars = len(re.findall(r'[a-zA-Z\u0600-\u06FF]', text))
            if total_chars > 0 and (persian_chars / total_chars) < persian_ratio:
                return True
        
        # فیلتر اسپم
        spam_score_threshold = rule_data.get('spam_score_threshold', 0.8)
        if spam_score_threshold > 0:
            spam_score = self._calculate_spam_score(text)
            if spam_score >= spam_score_threshold:
                return True
        
        return False
    
    def _calculate_spam_score(self, text: str) -> float:
        """محاسبه امتیاز اسپم"""
        spam_indicators = [
            r'تبلیغات|فروش|خرید|ویژه|تخفیف|رایگان',
            r'کلیک|لینک|مراجعه',
            r'فوری|محدود|عجله',
            r'پول|درآمد|ثروت',
            r'تضمینی|مطمئن|حتمی'
        ]
        
        score = 0
        text_lower = text.lower()
        
        for indicator in spam_indicators:
            matches = len(re.findall(indicator, text_lower))
            score += matches * 0.2
        
        # تنظیم بین 0 و 1
        return min(score, 1.0)
    
    def _log_rule_execution(self, rule_id: str, input_text: str, output_text: Optional[str], 
                           execution_time: float, status: str):
        """لاگ اجرای قانون"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'rule_id': rule_id,
            'input_length': len(input_text),
            'output_length': len(output_text) if output_text else 0,
            'execution_time': execution_time,
            'status': status
        }
        
        self.logger.debug(f"Rule execution: {json.dumps(log_entry, ensure_ascii=False)}")
    
    def get_performance_stats(self) -> Dict:
        """دریافت آمار عملکرد"""
        return {
            **self.stats,
            'cache_size': len(self._rule_cache),
            'regex_cache_size': len(self._regex_cache),
            'predefined_patterns_count': len(self.predefined_patterns)
        }
    
    def clear_cache(self):
        """پاک کردن کش"""
        self._rule_cache.clear()
        self._regex_cache.clear()
        self._get_compiled_regex.cache_clear()
    
    # === متدهای موجود برای سازگاری ===
    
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
        """پردازش قانون جایگزینی - بهبود یافته"""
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
                    regex = self._get_compiled_regex(old_text, flags)
                    current_text = regex.sub(new_text, current_text)
                except re.error:
                    continue
            else:
                if case_sensitive:
                    current_text = current_text.replace(old_text, new_text)
                else:
                    pattern = re.escape(old_text)
                    regex = self._get_compiled_regex(pattern, re.IGNORECASE)
                    current_text = regex.sub(new_text, current_text)
        
        return current_text
    
    def _process_block_rule(self, text: str, rule_data: Dict) -> bool:
        """پردازش قانون بلاک کردن پیام - بهبود یافته"""
        block_patterns = rule_data.get('patterns', [])
        text_lower = text.lower()
        
        for pattern in block_patterns:
            pattern_text = pattern.get('text', '').lower()
            use_regex = pattern.get('use_regex', False)
            
            if use_regex:
                try:
                    regex = self._get_compiled_regex(pattern_text, re.IGNORECASE)
                    if regex.search(text):
                        return True
                except re.error:
                    continue
            else:
                if pattern_text in text_lower:
                    return True
        
        return False
    
    def _process_remove_rule(self, text: str, rule_data: Dict) -> str:
        """پردازش قانون حذف متن - بهبود یافته"""
        remove_patterns = rule_data.get('patterns', [])
        current_text = text
        
        for pattern in remove_patterns:
            pattern_text = pattern.get('text', '')
            use_regex = pattern.get('use_regex', False)
            case_sensitive = pattern.get('case_sensitive', False)
            
            if use_regex:
                try:
                    flags = 0 if case_sensitive else re.IGNORECASE
                    regex = self._get_compiled_regex(pattern_text, flags)
                    current_text = regex.sub('', current_text)
                except re.error:
                    continue
            else:
                if case_sensitive:
                    current_text = current_text.replace(pattern_text, '')
                else:
                    pattern_escaped = re.escape(pattern_text)
                    regex = self._get_compiled_regex(pattern_escaped, re.IGNORECASE)
                    current_text = regex.sub('', current_text)
        
        # پاک کردن فضاهای اضافی
        current_text = re.sub(r'\s+', ' ', current_text).strip()
        return current_text
    
    def _process_link_rule(self, text: str, rule_data: Dict) -> bool:
        """پردازش قانون بلاک لینک‌ها - بهبود یافته"""
        block_external_links = rule_data.get('block_external_links', False)
        block_telegram_links = rule_data.get('block_telegram_links', False)
        allowed_domains = rule_data.get('allowed_domains', [])
        allowed_telegram_channels = rule_data.get('allowed_telegram_channels', [])
        
        # الگوهای لینک با cache
        url_regex = self._get_compiled_regex(r'https?://[^\s]+')
        telegram_regex = self._get_compiled_regex(r'(?:https?://)?(?:t\.me/|@)[^\s]+')
        
        urls = url_regex.findall(text)
        telegram_links = telegram_regex.findall(text)
        
        # بررسی لینک‌های خارجی
        if block_external_links and urls:
            for url in urls:
                is_allowed = False
                for domain in allowed_domains:
                    if domain.lower() in url.lower():
                        is_allowed = True
                        break
                
                if not is_allowed:
                    return True
        
        # بررسی لینک‌های تلگرام
        if block_telegram_links and telegram_links:
            for tg_link in telegram_links:
                clean_link = tg_link.replace('https://', '').replace('http://', '')
                clean_link = clean_link.replace('t.me/', '@').replace('@', '')
                
                is_allowed = False
                for allowed_channel in allowed_telegram_channels:
                    allowed_clean = allowed_channel.replace('@', '').lower()
                    if allowed_clean in clean_link.lower():
                        is_allowed = True
                        break
                
                if not is_allowed:
                    return True
        
        return False
    
    def _process_tag_rule(self, text: str, rule_data: Dict) -> List[str]:
        """پردازش قانون اضافه کردن تگ - بهبود یافته"""
        tag_rules = rule_data.get('tag_rules', [])
        found_tags = []
        
        for tag_rule in tag_rules:
            keywords = tag_rule.get('keywords', [])
            tag = tag_rule.get('tag', '')
            use_regex = tag_rule.get('use_regex', False)
            
            if not tag:
                continue
            
            text_lower = text.lower()
            
            for keyword in keywords:
                if use_regex:
                    try:
                        regex = self._get_compiled_regex(keyword, re.IGNORECASE)
                        if regex.search(text):
                            found_tags.append(tag)
                            break
                    except re.error:
                        continue
                else:
                    if keyword.lower() in text_lower:
                        found_tags.append(tag)
                        break
        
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

# نمونه سازی موتور پیشرفته
advanced_engine = AdvancedRuleEngine()