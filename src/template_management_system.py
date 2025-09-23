#!/usr/bin/env python3
"""
سیستم مدیریت قالب‌ها و Preview - فاز 4
Template Management System with Preview and A/B Testing
"""

import json
import time
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from telepot.namedtuple import InlineKeyboardMarkup, InlineKeyboardButton

from database import db
from advanced_template_engine import advanced_template_engine
from smart_tagging_system import smart_tagging_system

class TemplateManagementSystem:
    """سیستم مدیریت قالب‌ها"""
    
    def __init__(self):
        self.init_template_database()
        
        # آمار A/B Testing
        self.ab_test_stats = {}
        
        # نمونه‌های پیام برای Preview
        self.sample_messages = [
            "خبر فوری: قیمت دلار امروز افزایش یافت",
            "آموزش برنامه‌نویسی Python برای مبتدیان",
            "گل زیبای مسی در بازی امشب", 
            "معرفی جدیدترین فناوری هوش مصنوعی",
            "اطلاعیه مهم برای کاربران عزیز",
            "بررسی بهترین گوشی‌های 2025"
        ]
    
    def init_template_database(self):
        """ایجاد جداول مدیریت قالب‌ها"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # جدول قالب‌های سفارشی
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS custom_templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                template_before TEXT,
                template_after TEXT,
                category TEXT,
                created_by INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                usage_count INTEGER DEFAULT 0,
                rating REAL DEFAULT 0.0
            )
        ''')
        
        # جدول آمار قالب‌ها
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS template_analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                template_name TEXT NOT NULL,
                workflow_id INTEGER,
                usage_date DATE,
                message_count INTEGER DEFAULT 0,
                success_rate REAL DEFAULT 0.0,
                avg_processing_time REAL DEFAULT 0.0,
                user_feedback TEXT
            )
        ''')
        
        # جدول تست A/B
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ab_tests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                test_name TEXT UNIQUE NOT NULL,
                template_a TEXT NOT NULL,
                template_b TEXT NOT NULL,
                workflow_id INTEGER,
                start_date DATETIME,
                end_date DATETIME,
                messages_a INTEGER DEFAULT 0,
                messages_b INTEGER DEFAULT 0,
                success_a INTEGER DEFAULT 0,
                success_b INTEGER DEFAULT 0,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_custom_template(self, name: str, description: str, 
                              template_before: str, template_after: str,
                              category: str = 'custom', created_by: int = 0) -> int:
        """ایجاد قالب سفارشی جدید"""
        
        # اعتبارسنجی قالب‌ها
        is_valid_before, errors_before = advanced_template_engine.validate_template(template_before)
        is_valid_after, errors_after = advanced_template_engine.validate_template(template_after)
        
        if not is_valid_before or not is_valid_after:
            raise ValueError(f"خطا در قالب: {errors_before + errors_after}")
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO custom_templates 
                (name, description, template_before, template_after, category, created_by)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, description, template_before, template_after, category, created_by))
            
            template_id = cursor.lastrowid
            conn.commit()
            return template_id
            
        except sqlite3.IntegrityError:
            raise ValueError("نام قالب تکراری است")
        finally:
            conn.close()
    
    def get_custom_templates(self, category: str = None, active_only: bool = True) -> List[Dict]:
        """دریافت قالب‌های سفارشی"""
        conn = db.get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM custom_templates"
        params = []
        
        conditions = []
        if active_only:
            conditions.append("is_active = 1")
        
        if category:
            conditions.append("category = ?")
            params.append(category)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY rating DESC, usage_count DESC"
        
        cursor.execute(query, params)
        templates = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return templates
    
    def get_template_preview(self, template_name: str, sample_message: str = None) -> Dict[str, Any]:
        """پیش‌نمایش قالب"""
        
        # دریافت قالب
        template = self._get_template_by_name(template_name)
        if not template:
            return {'error': 'قالب یافت نشد'}
        
        # انتخاب پیام نمونه
        if not sample_message:
            sample_message = self.sample_messages[0]
        
        # پیش‌نمایش با موتور قالب
        preview_data = advanced_template_engine.preview_template(
            template['template_before'],
            template['template_after'], 
            sample_message
        )
        
        # تحلیل محتوا برای تگ‌گذاری
        content_analysis = smart_tagging_system.analyze_content(sample_message)
        suggested_hashtags = smart_tagging_system.get_suggested_hashtags(content_analysis)
        
        # اضافه کردن اطلاعات قالب
        preview_data.update({
            'template_info': {
                'name': template['name'],
                'description': template['description'],
                'category': template['category'],
                'rating': template['rating'],
                'usage_count': template['usage_count']
            },
            'content_analysis': content_analysis,
            'suggested_hashtags': suggested_hashtags,
            'performance_estimate': self._estimate_performance(template_name)
        })
        
        return preview_data
    
    def get_template_recommendations(self, workflow_id: int, 
                                   message_sample: str = None) -> List[Dict[str, Any]]:
        """پیشنهاد قالب‌های مناسب"""
        
        recommendations = []
        
        # تحلیل نمونه پیام اگر ارائه شده
        if message_sample:
            analysis = smart_tagging_system.analyze_content(message_sample)
            primary_topic = analysis['topic_tags'][0]['tag'] if analysis['topic_tags'] else None
        else:
            primary_topic = None
        
        # قالب‌های پیش‌ساخته
        preset_templates = advanced_template_engine.preset_templates
        for template_name, template_data in preset_templates.items():
            score = self._calculate_recommendation_score(
                template_data, primary_topic, workflow_id
            )
            
            if score > 0.3:  # حداقل امتیاز
                recommendations.append({
                    'template_name': template_name,
                    'template_data': template_data,
                    'score': score,
                    'type': 'preset',
                    'reason': self._get_recommendation_reason(template_data, primary_topic)
                })
        
        # قالب‌های سفارشی
        custom_templates = self.get_custom_templates()
        for template in custom_templates:
            score = self._calculate_recommendation_score(
                template, primary_topic, workflow_id
            )
            
            if score > 0.2:
                recommendations.append({
                    'template_name': template['name'],
                    'template_data': template,
                    'score': score,
                    'type': 'custom',
                    'reason': f"قالب سفارشی با امتیاز {template['rating']:.1f}"
                })
        
        # مرتب‌سازی بر اساس امتیاز
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        
        return recommendations[:10]  # حداکثر 10 پیشنهاد
    
    def start_ab_test(self, test_name: str, template_a: str, template_b: str,
                     workflow_id: int, duration_days: int = 7) -> int:
        """شروع تست A/B"""
        
        start_date = datetime.now()
        end_date = start_date + timedelta(days=duration_days)
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO ab_tests 
                (test_name, template_a, template_b, workflow_id, start_date, end_date)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (test_name, template_a, template_b, workflow_id, start_date, end_date))
            
            test_id = cursor.lastrowid
            conn.commit()
            return test_id
            
        except sqlite3.IntegrityError:
            raise ValueError("نام تست تکراری است")
        finally:
            conn.close()
    
    def get_ab_test_results(self, test_id: int) -> Dict[str, Any]:
        """دریافت نتایج تست A/B"""
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM ab_tests WHERE id = ?", (test_id,))
        test_data = cursor.fetchone()
        conn.close()
        
        if not test_data:
            return {'error': 'تست یافت نشد'}
        
        test = dict(test_data)
        
        # محاسبه آمار
        total_a = test['messages_a']
        total_b = test['messages_b']
        success_rate_a = (test['success_a'] / total_a * 100) if total_a > 0 else 0
        success_rate_b = (test['success_b'] / total_b * 100) if total_b > 0 else 0
        
        # تعیین برنده
        if total_a > 0 and total_b > 0:
            if success_rate_a > success_rate_b:
                winner = 'A'
                improvement = success_rate_a - success_rate_b
            elif success_rate_b > success_rate_a:
                winner = 'B'
                improvement = success_rate_b - success_rate_a
            else:
                winner = 'tie'
                improvement = 0
        else:
            winner = 'insufficient_data'
            improvement = 0
        
        return {
            'test_info': test,
            'template_a_stats': {
                'messages': total_a,
                'successes': test['success_a'],
                'success_rate': f"{success_rate_a:.1f}%"
            },
            'template_b_stats': {
                'messages': total_b,
                'successes': test['success_b'],
                'success_rate': f"{success_rate_b:.1f}%"
            },
            'results': {
                'winner': winner,
                'improvement': f"{improvement:.1f}%",
                'statistical_significance': self._calculate_significance(test),
                'recommendation': self._get_test_recommendation(winner, improvement)
            }
        }
    
    def record_template_usage(self, template_name: str, workflow_id: int,
                            success: bool, processing_time: float):
        """ثبت استفاده از قالب"""
        
        # به‌روزرسانی آمار قالب سفارشی
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE custom_templates 
            SET usage_count = usage_count + 1,
                updated_at = CURRENT_TIMESTAMP
            WHERE name = ?
        ''', (template_name,))
        
        # ثبت در analytics
        today = datetime.now().date()
        
        cursor.execute('''
            INSERT OR REPLACE INTO template_analytics
            (template_name, workflow_id, usage_date, message_count, 
             success_rate, avg_processing_time)
            VALUES (?, ?, ?, 
                    COALESCE((SELECT message_count FROM template_analytics 
                             WHERE template_name = ? AND usage_date = ?), 0) + 1,
                    ?, ?)
        ''', (template_name, workflow_id, today, template_name, today,
              100.0 if success else 0.0, processing_time))
        
        conn.commit()
        conn.close()
    
    def get_template_analytics(self, template_name: str = None, 
                              days: int = 30) -> Dict[str, Any]:
        """دریافت آمار قالب‌ها"""
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # آمار کلی
        base_query = '''
            SELECT template_name, 
                   SUM(message_count) as total_messages,
                   AVG(success_rate) as avg_success_rate,
                   AVG(avg_processing_time) as avg_processing_time
            FROM template_analytics 
            WHERE usage_date >= date('now', '-{} days')
        '''.format(days)
        
        if template_name:
            base_query += " AND template_name = ?"
            cursor.execute(base_query + " GROUP BY template_name", (template_name,))
        else:
            cursor.execute(base_query + " GROUP BY template_name ORDER BY total_messages DESC")
        
        results = [dict(row) for row in cursor.fetchall()]
        
        # آمار روزانه
        daily_query = '''
            SELECT usage_date, template_name, message_count, success_rate
            FROM template_analytics
            WHERE usage_date >= date('now', '-{} days')
        '''.format(days)
        
        if template_name:
            daily_query += " AND template_name = ?"
            cursor.execute(daily_query + " ORDER BY usage_date", (template_name,))
        else:
            cursor.execute(daily_query + " ORDER BY usage_date, template_name")
        
        daily_stats = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            'summary': results,
            'daily_breakdown': daily_stats,
            'period_days': days,
            'generated_at': datetime.now().isoformat()
        }
    
    def _get_template_by_name(self, template_name: str) -> Optional[Dict]:
        """دریافت قالب بر اساس نام"""
        
        # ابتدا قالب‌های پیش‌ساخته
        if template_name in advanced_template_engine.preset_templates:
            preset = advanced_template_engine.preset_templates[template_name]
            return {
                'name': template_name,
                'template_before': preset.get('before', ''),
                'template_after': preset.get('after', ''),
                'description': preset.get('description', ''),
                'category': preset.get('category', 'preset'),
                'rating': 4.5,  # امتیاز پیش‌فرض
                'usage_count': 0
            }
        
        # سپس قالب‌های سفارشی
        conn = db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM custom_templates WHERE name = ? AND is_active = 1", 
                      (template_name,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def _calculate_recommendation_score(self, template_data: Dict, 
                                      topic: str = None, workflow_id: int = None) -> float:
        """محاسبه امتیاز پیشنهاد قالب"""
        score = 0.5  # امتیاز پایه
        
        # امتیاز بر اساس موضوع
        if topic and 'category' in template_data:
            topic_category_map = {
                'سیاسی': 'politics',
                'اقتصادی': 'business', 
                'ورزشی': 'sports',
                'فناوری': 'technology',
                'پزشکی': 'health',
                'آموزشی': 'education'
            }
            
            if topic in topic_category_map:
                expected_category = topic_category_map[topic]
                if template_data['category'] == expected_category:
                    score += 0.3
                elif template_data['category'] == 'news':  # خبری برای همه مناسب
                    score += 0.2
        
        # امتیاز بر اساس rating (برای قالب‌های سفارشی)
        if 'rating' in template_data and template_data['rating'] > 0:
            score += (template_data['rating'] / 5.0) * 0.2
        
        # امتیاز بر اساس usage_count
        if 'usage_count' in template_data and template_data['usage_count'] > 0:
            usage_score = min(template_data['usage_count'] / 100.0, 0.2)
            score += usage_score
        
        return min(score, 1.0)  # حداکثر امتیاز 1
    
    def _get_recommendation_reason(self, template_data: Dict, topic: str = None) -> str:
        """دلیل پیشنهاد قالب"""
        reasons = []
        
        if topic and 'category' in template_data:
            reasons.append(f"مناسب برای موضوع {topic}")
        
        if 'rating' in template_data and template_data['rating'] > 4:
            reasons.append("امتیاز بالای کاربران")
        
        if 'usage_count' in template_data and template_data['usage_count'] > 50:
            reasons.append("پرکاربرد")
        
        return " • ".join(reasons) if reasons else "قالب مناسب"
    
    def _estimate_performance(self, template_name: str) -> Dict[str, Any]:
        """تخمین عملکرد قالب"""
        
        # دریافت آمار گذشته
        analytics = self.get_template_analytics(template_name, days=30)
        
        if analytics['summary']:
            stats = analytics['summary'][0]
            return {
                'estimated_success_rate': f"{stats['avg_success_rate']:.1f}%",
                'estimated_processing_time': f"{stats['avg_processing_time']:.2f}ms",
                'usage_history': stats['total_messages'],
                'reliability': 'بالا' if stats['avg_success_rate'] > 90 else 'متوسط'
            }
        else:
            return {
                'estimated_success_rate': "نامشخص",
                'estimated_processing_time': "< 50ms",
                'usage_history': 0,
                'reliability': 'جدید'
            }
    
    def _calculate_significance(self, test_data: Dict) -> str:
        """محاسبه معناداری آماری تست A/B"""
        
        # محاسبه ساده بر اساس تعداد نمونه
        total_samples = test_data['messages_a'] + test_data['messages_b']
        
        if total_samples < 100:
            return 'ناکافی'
        elif total_samples < 500:
            return 'کم'
        elif total_samples < 1000:
            return 'متوسط'
        else:
            return 'بالا'
    
    def _get_test_recommendation(self, winner: str, improvement: float) -> str:
        """پیشنهاد بر اساس نتایج تست"""
        
        if winner == 'insufficient_data':
            return "نیاز به داده بیشتر برای نتیجه‌گیری"
        elif winner == 'tie':
            return "عملکرد مشابه - هر دو قالب قابل استفاده"
        elif improvement > 10:
            return f"قالب {winner} بهبود قابل توجهی دارد - پیشنهاد اجرا"
        elif improvement > 5:
            return f"قالب {winner} بهبود متوسطی دارد"
        else:
            return f"تفاوت جزئی - هر دو قالب مناسب"

# نمونه سازی کلاس
template_management_system = TemplateManagementSystem()