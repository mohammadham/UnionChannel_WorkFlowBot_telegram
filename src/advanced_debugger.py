#!/usr/bin/env python3
"""
سیستم دیباگ پیشرفته - فاز 3
Advanced Debugging and Monitoring System
"""

import sys
import os
import json
import time
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

# اضافه کردن مسیر src به Python path
sys.path.append(os.path.join(os.path.dirname(__file__)))

from database import db
from advanced_rule_engine import advanced_engine

@dataclass
class RuleExecutionLog:
    """لاگ اجرای قانون"""
    timestamp: datetime
    rule_id: str
    rule_type: str
    input_text: str
    output_text: Optional[str]
    execution_time: float
    status: str
    error_message: Optional[str] = None

class AdvancedRuleDebugger:
    """دیباگر پیشرفته برای موتور قوانین"""
    
    def __init__(self):
        self.execution_logs = []
        self.performance_metrics = {}
        self.error_patterns = {}
        
        # ایجاد جدول لاگ در پایگاه داده
        self._init_debug_database()
    
    def _init_debug_database(self):
        """ایجاد جداول دیباگ"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # جدول لاگ اجرای قوانین
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rule_execution_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                rule_id TEXT NOT NULL,
                rule_type TEXT NOT NULL,
                source_channel_id INTEGER,
                input_text TEXT,
                output_text TEXT,
                execution_time REAL,
                status TEXT,
                error_message TEXT,
                input_length INTEGER,
                output_length INTEGER
            )
        ''')
        
        # جدول آمار عملکرد
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS performance_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                metric_name TEXT NOT NULL,
                metric_value REAL,
                additional_data TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def debug_message_processing(self, message_text: str, source_channel_id: int, 
                                workflow_template_before: str = "", 
                                workflow_template_after: str = "") -> Dict[str, Any]:
        """
        دیباگ کامل پردازش پیام با جزئیات
        
        Returns:
            گزارش کامل دیباگ
        """
        debug_report = {
            'input': {
                'text': message_text,
                'length': len(message_text),
                'source_channel_id': source_channel_id,
                'template_before': workflow_template_before,
                'template_after': workflow_template_after
            },
            'processing_steps': [],
            'final_result': None,
            'total_time': 0,
            'success': False,
            'error': None
        }
        
        start_time = time.time()
        
        try:
            print(f"🐛 شروع Debug پردازش پیام:")
            print(f"📝 متن اصلی: '{message_text[:100]}{'...' if len(message_text) > 100 else ''}'")
            print(f"📍 کانال منبع ID: {source_channel_id}")
            print("-" * 60)
            
            # مرحله 1: بررسی قوانین تبلیغات کلی
            step1_start = time.time()
            ads_enabled = db.get_setting('ads_enabled', '1') == '1'
            print(f"1️⃣ بررسی قوانین تبلیغات کلی:")
            print(f"   فیلتر تبلیغات فعال: {ads_enabled}")
            
            step1_result = {'step': 'ad_filter_check', 'ads_enabled': ads_enabled}
            
            if ads_enabled:
                ad_rules = db.get_ad_rules()
                print(f"   تعداد قوانین تبلیغات: {len(ad_rules)}")
                
                blocked_by_ads = advanced_engine._check_ad_rules(message_text)
                step1_result['ad_rules_count'] = len(ad_rules)
                step1_result['blocked'] = blocked_by_ads
                
                print(f"   بلاک شده توسط قوانین تبلیغات: {blocked_by_ads}")
                
                if blocked_by_ads:
                    matching_rules = []
                    for rule in ad_rules:
                        if rule.lower() in message_text.lower():
                            matching_rules.append(rule)
                            print(f"   ❌ قانون تطبیق: '{rule}'")
                    
                    step1_result['matching_rules'] = matching_rules
                    step1_result['execution_time'] = time.time() - step1_start
                    debug_report['processing_steps'].append(step1_result)
                    debug_report['final_result'] = None
                    debug_report['total_time'] = time.time() - start_time
                    debug_report['success'] = True
                    
                    self._log_execution('ad_filter', message_text, None, time.time() - start_time, 
                                      'blocked', source_channel_id)
                    return debug_report
            else:
                print("   فیلتر تبلیغات غیرفعال")
            
            step1_result['execution_time'] = time.time() - step1_start
            debug_report['processing_steps'].append(step1_result)
            
            # مرحله 2: دریافت قوانین کانال
            step2_start = time.time()
            print(f"\n2️⃣ دریافت قوانین کانال:")
            rules = db.get_channel_rules(source_channel_id)
            print(f"   تعداد قوانین یافت شده: {len(rules)}")
            
            step2_result = {
                'step': 'channel_rules_fetch',
                'rules_count': len(rules),
                'rules_details': []
            }
            
            if not rules:
                print("   هیچ قانونی برای این کانال تعریف نشده")
                final_text = advanced_engine._apply_workflow_template(
                    message_text, workflow_template_before, workflow_template_after
                )
                
                step2_result['execution_time'] = time.time() - step2_start
                debug_report['processing_steps'].append(step2_result)
                debug_report['final_result'] = final_text
                debug_report['total_time'] = time.time() - start_time
                debug_report['success'] = True
                
                print(f"✅ نتیجه نهایی: '{final_text[:100]}{'...' if len(final_text) > 100 else ''}'")
                return debug_report
            
            # نمایش جزئیات قوانین
            for rule in rules:
                rule_detail = {
                    'id': rule['id'],
                    'type': rule['rule_type'],
                    'data': rule['rule_data']
                }
                step2_result['rules_details'].append(rule_detail)
                print(f"   📝 قانون ID {rule['id']}: {rule['rule_type']}")
                print(f"      داده: {json.dumps(rule['rule_data'], ensure_ascii=False, indent=8)}")
            
            step2_result['execution_time'] = time.time() - step2_start
            debug_report['processing_steps'].append(step2_result)
            
            # مرحله 3: پردازش قوانین
            step3_start = time.time()
            print(f"\n3️⃣ پردازش قوانین:")
            current_text = message_text
            tags = []
            applied_rules = []
            
            # مرتب‌سازی قوانین
            sorted_rules = advanced_engine._sort_rules_by_priority(rules)
            rule_order = [f"{r['rule_type']}_{r['id']}" for r in sorted_rules]
            print(f"   ترتیب اجرای قوانین: {rule_order}")
            
            step3_result = {
                'step': 'rules_processing',
                'rule_order': rule_order,
                'rule_executions': [],
                'applied_rules': [],
                'collected_tags': []
            }
            
            for i, rule in enumerate(sorted_rules, 1):
                rule_start_time = time.time()
                rule_type = rule['rule_type']
                rule_data = rule['rule_data']
                rule_id = rule['id']
                
                print(f"\n   🔄 قانون {i}: {rule_type} (ID: {rule_id})")
                print(f"      متن قبل: '{current_text[:50]}{'...' if len(current_text) > 50 else ''}'")
                
                rule_execution = {
                    'rule_id': rule_id,
                    'rule_type': rule_type,
                    'input_text': current_text,
                    'output_text': None,
                    'status': 'pending',
                    'execution_time': 0,
                    'error': None
                }
                
                try:
                    # بررسی شرایط قانون
                    conditions_met = advanced_engine._check_rule_conditions(rule, applied_rules, current_text)
                    print(f"      شرایط قانون: {'✅ برآورده' if conditions_met else '❌ برآورده نشده'}")
                    
                    if not conditions_met:
                        rule_execution['status'] = 'skipped'
                        rule_execution['execution_time'] = time.time() - rule_start_time
                        step3_result['rule_executions'].append(rule_execution)
                        continue
                    
                    # اجرای قانون
                    if rule_type in ['block_if_contains', 'block_links', 'smart_filter']:
                        should_block = advanced_engine.rule_processors[rule_type](current_text, rule_data)
                        print(f"      نتیجه بررسی بلاک: {should_block}")
                        
                        rule_execution['output_text'] = None if should_block else current_text
                        rule_execution['status'] = 'blocked' if should_block else 'passed'
                        
                        if should_block:
                            rule_execution['execution_time'] = time.time() - rule_start_time
                            step3_result['rule_executions'].append(rule_execution)
                            step3_result['execution_time'] = time.time() - step3_start
                            debug_report['processing_steps'].append(step3_result)
                            debug_report['final_result'] = None
                            debug_report['total_time'] = time.time() - start_time
                            debug_report['success'] = True
                            
                            print(f"   ❌ پیام بلاک شد توسط قانون {rule_type}")
                            self._log_execution(f'{rule_type}_{rule_id}', message_text, None,
                                              time.time() - start_time, 'blocked', source_channel_id)
                            return debug_report
                    
                    elif rule_type == 'add_tags':
                        found_tags = advanced_engine.rule_processors[rule_type](current_text, rule_data)
                        print(f"      تگ‌های یافت شده: {found_tags}")
                        tags.extend(found_tags)
                        applied_rules.append(rule_id)
                        
                        rule_execution['output_text'] = current_text
                        rule_execution['status'] = 'applied'
                        step3_result['collected_tags'].extend(found_tags)
                    
                    else:
                        # قوانین تغییر متن
                        result = advanced_engine.rule_processors[rule_type](current_text, rule_data)
                        print(f"      متن بعد: '{result[:50] if result else 'None'}{'...' if result and len(result) > 50 else ''}'")
                        
                        if result is None:
                            rule_execution['output_text'] = None
                            rule_execution['status'] = 'blocked'
                            rule_execution['execution_time'] = time.time() - rule_start_time
                            step3_result['rule_executions'].append(rule_execution)
                            step3_result['execution_time'] = time.time() - step3_start
                            debug_report['processing_steps'].append(step3_result)
                            debug_report['final_result'] = None
                            debug_report['total_time'] = time.time() - start_time
                            debug_report['success'] = True
                            
                            print(f"   ❌ پیام بلاک شد توسط قانون {rule_type}")
                            self._log_execution(f'{rule_type}_{rule_id}', message_text, None,
                                              time.time() - start_time, 'blocked', source_channel_id)
                            return debug_report
                        
                        current_text = result
                        applied_rules.append(rule_id)
                        rule_execution['output_text'] = result
                        rule_execution['status'] = 'applied'
                    
                    rule_execution['execution_time'] = time.time() - rule_start_time
                    step3_result['rule_executions'].append(rule_execution)
                    step3_result['applied_rules'].append(rule_id)
                    
                    # لاگ اجرای قانون
                    self._log_execution(f'{rule_type}_{rule_id}', message_text, current_text,
                                      rule_execution['execution_time'], rule_execution['status'], source_channel_id)
                
                except Exception as e:
                    print(f"      ❌ خطا در اجرای قانون: {e}")
                    rule_execution['status'] = 'error'
                    rule_execution['error'] = str(e)
                    rule_execution['execution_time'] = time.time() - rule_start_time
                    step3_result['rule_executions'].append(rule_execution)
            
            step3_result['execution_time'] = time.time() - step3_start
            debug_report['processing_steps'].append(step3_result)
            
            # مرحله 4: اعمال قالب
            step4_start = time.time()
            print(f"\n4️⃣ اعمال قالب ورک فلو:")
            print(f"   قالب قبل: '{workflow_template_before}'")
            print(f"   قالب بعد: '{workflow_template_after}'")
            
            final_text = advanced_engine._apply_workflow_template(
                current_text, workflow_template_before, workflow_template_after
            )
            
            step4_result = {
                'step': 'template_application',
                'template_before': workflow_template_before,
                'template_after': workflow_template_after,
                'text_before_template': current_text,
                'text_after_template': final_text,
                'execution_time': time.time() - step4_start
            }
            
            print(f"   متن با قالب: '{final_text[:100]}{'...' if len(final_text) > 100 else ''}'")
            debug_report['processing_steps'].append(step4_result)
            
            # مرحله 5: اضافه کردن تگ‌ها
            step5_start = time.time()
            print(f"\n5️⃣ اضافه کردن تگ‌ها:")
            print(f"   تگ‌های جمع‌آوری شده: {tags}")
            
            if tags:
                unique_tags = list(set(tags))
                tags_text = " " + " ".join([f"#{tag}" for tag in unique_tags])
                final_text += tags_text
                print(f"   تگ‌های اضافه شده: '{tags_text}'")
            
            step5_result = {
                'step': 'tags_addition',
                'collected_tags': tags,
                'unique_tags': list(set(tags)) if tags else [],
                'final_text': final_text,
                'execution_time': time.time() - step5_start
            }
            
            debug_report['processing_steps'].append(step5_result)
            debug_report['final_result'] = final_text
            debug_report['total_time'] = time.time() - start_time
            debug_report['success'] = True
            
            print(f"\n✅ نتیجه نهایی: '{final_text[:100]}{'...' if len(final_text) > 100 else ''}'")
            print(f"⏱ زمان کل پردازش: {debug_report['total_time']:.4f} ثانیه")
            
            # لاگ نهایی
            self._log_execution('final_processing', message_text, final_text,
                              debug_report['total_time'], 'completed', source_channel_id)
            
            return debug_report
            
        except Exception as e:
            debug_report['error'] = str(e)
            debug_report['total_time'] = time.time() - start_time
            debug_report['success'] = False
            
            print(f"\n❌ خطا در پردازش: {e}")
            self._log_execution('error', message_text, None, debug_report['total_time'], 
                              'error', source_channel_id, str(e))
            
            return debug_report
    
    def _log_execution(self, rule_id: str, input_text: str, output_text: Optional[str],
                      execution_time: float, status: str, source_channel_id: int,
                      error_message: Optional[str] = None):
        """ثبت لاگ اجرای قانون در پایگاه داده"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO rule_execution_logs 
            (rule_id, rule_type, source_channel_id, input_text, output_text, 
             execution_time, status, error_message, input_length, output_length)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            rule_id,
            rule_id.split('_')[0] if '_' in rule_id else rule_id,
            source_channel_id,
            input_text[:1000],  # محدود کردن طول متن
            output_text[:1000] if output_text else None,
            execution_time,
            status,
            error_message,
            len(input_text),
            len(output_text) if output_text else 0
        ))
        
        conn.commit()
        conn.close()
    
    def generate_performance_report(self, hours: int = 24) -> Dict[str, Any]:
        """تولید گزارش عملکرد"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # تاریخ شروع
        start_time = datetime.now() - timedelta(hours=hours)
        
        # آمار کلی
        cursor.execute('''
            SELECT 
                COUNT(*) as total_executions,
                COUNT(CASE WHEN status = 'completed' THEN 1 END) as successful,
                COUNT(CASE WHEN status = 'blocked' THEN 1 END) as blocked,
                COUNT(CASE WHEN status = 'error' THEN 1 END) as errors,
                AVG(execution_time) as avg_execution_time,
                MAX(execution_time) as max_execution_time,
                MIN(execution_time) as min_execution_time
            FROM rule_execution_logs 
            WHERE timestamp > ?
        ''', (start_time,))
        
        stats = dict(cursor.fetchone())
        
        # آمار بر اساس نوع قانون
        cursor.execute('''
            SELECT 
                rule_type,
                COUNT(*) as count,
                AVG(execution_time) as avg_time,
                COUNT(CASE WHEN status = 'error' THEN 1 END) as errors
            FROM rule_execution_logs 
            WHERE timestamp > ?
            GROUP BY rule_type
            ORDER BY count DESC
        ''', (start_time,))
        
        rule_type_stats = [dict(row) for row in cursor.fetchall()]
        
        # پیام‌های با طولانی‌ترین زمان پردازش
        cursor.execute('''
            SELECT 
                rule_id,
                input_length,
                execution_time,
                status,
                timestamp
            FROM rule_execution_logs 
            WHERE timestamp > ?
            ORDER BY execution_time DESC
            LIMIT 10
        ''', (start_time,))
        
        slowest_executions = [dict(row) for row in cursor.fetchall()]
        
        # خطاهای اخیر
        cursor.execute('''
            SELECT 
                rule_id,
                rule_type,
                error_message,
                timestamp,
                input_length
            FROM rule_execution_logs 
            WHERE timestamp > ? AND status = 'error'
            ORDER BY timestamp DESC
            LIMIT 20
        ''', (start_time,))
        
        recent_errors = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            'period_hours': hours,
            'generated_at': datetime.now().isoformat(),
            'overall_stats': stats,
            'rule_type_performance': rule_type_stats,
            'slowest_executions': slowest_executions,
            'recent_errors': recent_errors,
            'engine_stats': advanced_engine.get_performance_stats()
        }
    
    def analyze_rule_effectiveness(self, source_channel_id: int = None) -> Dict[str, Any]:
        """تحلیل اثربخشی قوانین"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        base_query = '''
            SELECT 
                rule_id,
                rule_type,
                COUNT(*) as applications,
                COUNT(CASE WHEN status = 'applied' THEN 1 END) as successful_applications,
                COUNT(CASE WHEN status = 'blocked' THEN 1 END) as blocks,
                COUNT(CASE WHEN status = 'error' THEN 1 END) as errors,
                AVG(execution_time) as avg_execution_time
            FROM rule_execution_logs 
        '''
        
        params = []
        if source_channel_id:
            base_query += " WHERE source_channel_id = ?"
            params.append(source_channel_id)
        
        base_query += " GROUP BY rule_id, rule_type ORDER BY applications DESC"
        
        cursor.execute(base_query, params)
        rule_effectiveness = [dict(row) for row in cursor.fetchall()]
        
        # محاسبه نرخ موفقیت
        for rule in rule_effectiveness:
            if rule['applications'] > 0:
                rule['success_rate'] = rule['successful_applications'] / rule['applications']
                rule['error_rate'] = rule['errors'] / rule['applications']
            else:
                rule['success_rate'] = 0
                rule['error_rate'] = 0
        
        conn.close()
        
        return {
            'analysis_date': datetime.now().isoformat(),
            'source_channel_id': source_channel_id,
            'rule_effectiveness': rule_effectiveness,
            'summary': {
                'total_rules_analyzed': len(rule_effectiveness),
                'most_used_rule': rule_effectiveness[0] if rule_effectiveness else None,
                'average_success_rate': sum(r['success_rate'] for r in rule_effectiveness) / len(rule_effectiveness) if rule_effectiveness else 0
            }
        }
    
    def get_debug_recommendations(self) -> List[Dict[str, str]]:
        """ارائه پیشنهادات بهبود"""
        recommendations = []
        
        # بررسی آمار عملکرد
        stats = advanced_engine.get_performance_stats()
        
        if stats['errors'] > stats['processed_messages'] * 0.1:
            recommendations.append({
                'type': 'error_rate',
                'severity': 'high',
                'message': f"نرخ خطا بالا: {stats['errors']}/{stats['processed_messages']} پیام",
                'suggestion': "بررسی قوانین regex و شرایط قوانین"
            })
        
        if stats['cache_hits'] < stats['processed_messages'] * 0.5:
            recommendations.append({
                'type': 'cache_performance',
                'severity': 'medium', 
                'message': "کارایی cache پایین",
                'suggestion': "افزایش مدت زمان cache یا بهینه‌سازی الگوهای دسترسی"
            })
        
        if stats['blocked_messages'] > stats['processed_messages'] * 0.8:
            recommendations.append({
                'type': 'block_rate',
                'severity': 'medium',
                'message': "نرخ بلاک بالا - احتمال قوانین سختگیرانه",
                'suggestion': "بازبینی قوانین block و شرایط آنها"
            })
        
        return recommendations

# نمونه سازی دیباگر
advanced_debugger = AdvancedRuleDebugger()