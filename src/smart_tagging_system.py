#!/usr/bin/env python3
"""
سیستم تگ‌گذاری هوشمند - فاز 4
Smart Tagging System with NLP and content analysis
"""

import re
import json
import time
from datetime import datetime
from typing import Dict, List, Optional, Set, Tuple, Any
from functools import lru_cache

class SmartTaggingSystem:
    """سیستم تگ‌گذاری هوشمند"""
    
    def __init__(self):
        # کلمات کلیدی برای دسته‌بندی موضوعات
        self.topic_keywords = self._init_topic_keywords()
        
        # الگوهای regex برای تشخیص انواع محتوا
        self.content_patterns = self._init_content_patterns()
        
        # تگ‌های زمانی
        self.time_tags = self._init_time_tags()
        
        # تگ‌های عاطفی و احساسی
        self.sentiment_keywords = self._init_sentiment_keywords()
        
        # آمار عملکرد
        self.performance_stats = {
            'messages_analyzed': 0,
            'tags_generated': 0,
            'processing_time': 0,
            'accuracy_score': 0
        }
    
    def _init_topic_keywords(self) -> Dict[str, List[str]]:
        """ایجاد کلمات کلیدی موضوعی"""
        return {
            'سیاسی': [
                'دولت', 'وزیر', 'پارلمان', 'مجلس', 'انتخابات', 'سیاست', 'حکومت',
                'رئیس‌جمهور', 'نماینده', 'حزب', 'سیاسی', 'قانون', 'مصوبه', 'سخنگو',
                'وزارت', 'استاندار', 'فرماندار', 'شهردار', 'شورا', 'کمیسیون'
            ],
            'اقتصادی': [
                'اقتصاد', 'بازار', 'بورس', 'قیمت', 'تورم', 'نرخ', 'ارز', 'دلار',
                'سرمایه', 'سهام', 'شرکت', 'کسب‌وکار', 'تجارت', 'صادرات', 'واردات',
                'بانک', 'وام', 'سود', 'زیان', 'درآمد', 'هزینه', 'بودجه', 'مالیات'
            ],
            'ورزشی': [
                'فوتبال', 'والیبال', 'بسکتبال', 'تنیس', 'شنا', 'دوچرخه‌سواری', 'ورزش',
                'بازیکن', 'تیم', 'مسابقه', 'قهرمانی', 'المپیک', 'جام‌جهانی', 'لیگ',
                'مربی', 'گل', 'امتیاز', 'پیروزی', 'شکست', 'ورزشگاه', 'هوادار'
            ],
            'فناوری': [
                'فناوری', 'تکنولوژی', 'کامپیوتر', 'نرم‌افزار', 'سخت‌افزار', 'اپلیکیشن',
                'وبسایت', 'اینترنت', 'شبکه', 'هوش‌مصنوعی', 'ربات', 'الگوریتم',
                'برنامه‌نویسی', 'گوشی', 'موبایل', 'تبلت', 'لپ‌تاپ', 'سرور', 'کلود',
                'امنیت‌سایبری', 'بلاک‌چین', 'ارز‌دیجیتال', 'متاورس'
            ],
            'پزشکی': [
                'پزشکی', 'سلامت', 'بیماری', 'درمان', 'دارو', 'واکسن', 'بیمارستان',
                'پزشک', 'دکتر', 'پرستار', 'جراحی', 'عمل', 'معاینه', 'آزمایش',
                'تشخیص', 'علائم', 'ویروس', 'باکتری', 'عفونت', 'کووید', 'کرونا',
                'بهداشت', 'تغذیه', 'رژیم', 'ویتامین'
            ],
            'آموزشی': [
                'آموزش', 'دانشگاه', 'مدرسه', 'دانشجو', 'دانش‌آموز', 'استاد', 'معلم',
                'کلاس', 'درس', 'امتحان', 'کنکور', 'مطالعه', 'تحقیق', 'پژوهش',
                'کتاب', 'مقاله', 'پایان‌نامه', 'رشته', 'تحصیلات', 'فارغ‌التحصیل',
                'دیپلم', 'لیسانس', 'فوق‌لیسانس', 'دکترا'
            ],
            'سرگرمی': [
                'فیلم', 'سریال', 'بازی', 'موسیقی', 'آهنگ', 'کنسرت', 'تئاتر',
                'بازیگر', 'خواننده', 'نمایش', 'سینما', 'تلویزیون', 'برنامه',
                'مجری', 'سرگرمی', 'شوخی', 'طنز', 'کمدی', 'درام', 'اکشن'
            ],
            'اجتماعی': [
                'جامعه', 'اجتماعی', 'مردم', 'شهروند', 'خانواده', 'ازدواج', 'طلاق',
                'فرهنگ', 'سنت', 'مذهب', 'عید', 'جشن', 'مراسم', 'همایش',
                'کنفرانس', 'نمایشگاه', 'نشست', 'گردهمایی'
            ]
        }
    
    def _init_content_patterns(self) -> Dict[str, str]:
        """الگوهای تشخیص محتوا"""
        return {
            'خبری': r'(خبر|اخبار|گزارش|فوری|breaking|news)',
            'آموزشی': r'(آموزش|یاد|بیاموز|نحوه|چگونه|راهنما|tutorial)',
            'تبلیغاتی': r'(فروش|خرید|تخفیف|رایگان|ویژه|پیشنهاد|sale)',
            'سوالی': r'(\?|سوال|پرسش|چی|چه|کی|کجا|چرا|چطور)',
            'اطلاعیه': r'(اطلاع|اعلام|یادآوری|notification|notice)',
            'نقل‌قول': r'(گفت|اظهار|بیان|اعلام|کرد|نقل)',
            'آمار': r'(\d+%|\d+\s*(درصد|نفر|تن|کیلو|متر|هزار|میلیون|میلیارد))',
            'زمانی': r'(امروز|دیروز|فردا|هفته|ماه|سال|روز|ساعت|دقیقه)'
        }
    
    def _init_time_tags(self) -> Dict[str, str]:
        """تگ‌های زمانی"""
        return {
            'صبح': r'(صبح|morning|\b0[5-9]:\d+\b|\b1[01]:\d+\b)',
            'ظهر': r'(ظهر|noon|\b12:\d+\b|\b13:\d+\b)',
            'عصر': r'(عصر|afternoon|\b1[4-7]:\d+\b)',
            'شب': r'(شب|night|evening|\b1[8-9]:\d+\b|\b2[0-3]:\d+\b)',
            'امروز': r'(امروز|today)',
            'دیروز': r'(دیروز|yesterday)',
            'فردا': r'(فردا|tomorrow)',
            'هفته': r'(هفته|week)',
            'ماه': r'(ماه|month)',
            'سال': r'(سال|year)'
        }
    
    def _init_sentiment_keywords(self) -> Dict[str, List[str]]:
        """کلمات کلیدی عاطفی"""
        return {
            'مثبت': [
                'خوب', 'عالی', 'فوق‌العاده', 'بهترین', 'موفق', 'پیروزی', 'شادی',
                'خوشحالی', 'امید', 'مبارک', 'تبریک', 'رضایت', 'خوشبختی',
                'great', 'excellent', 'amazing', 'perfect', 'wonderful', 'fantastic'
            ],
            'منفی': [
                'بد', 'بدترین', 'ناراحت', 'غمگین', 'نگران', 'متاسف', 'شکست',
                'مشکل', 'خطا', 'ضرر', 'زیان', 'نابودی', 'تسلیت',
                'bad', 'terrible', 'awful', 'horrible', 'sad', 'angry', 'worried'
            ],
            'خنثی': [
                'معمولی', 'متوسط', 'قابل‌قبول', 'عادی', 'طبیعی', 'معقول',
                'normal', 'average', 'standard', 'regular', 'typical'
            ]
        }
    
    def analyze_content(self, text: str, context: Dict = None) -> Dict[str, Any]:
        """
        تحلیل کامل محتوا و تولید تگ‌های هوشمند
        
        Args:
            text: متن برای تحلیل
            context: اطلاعات اضافی (کانال منبع، زمان و...)
            
        Returns:
            Dict حاوی تگ‌ها و آنالیز
        """
        start_time = time.time()
        
        analysis = {
            'text_length': len(text),
            'word_count': len(text.split()),
            'topic_tags': [],
            'content_tags': [],
            'time_tags': [],
            'sentiment_tags': [],
            'automatic_tags': [],
            'confidence_scores': {},
            'processing_time': 0
        }
        
        try:
            # تشخیص موضوعات
            analysis['topic_tags'] = self._detect_topics(text)
            
            # تشخیص نوع محتوا
            analysis['content_tags'] = self._detect_content_type(text)
            
            # تشخیص تگ‌های زمانی
            analysis['time_tags'] = self._detect_time_tags(text)
            
            # تحلیل احساسات
            analysis['sentiment_tags'] = self._analyze_sentiment(text)
            
            # تولید تگ‌های اتوماتیک اضافی
            analysis['automatic_tags'] = self._generate_automatic_tags(text, context)
            
            # محاسبه امتیاز اطمینان
            analysis['confidence_scores'] = self._calculate_confidence_scores(text, analysis)
            
            # آمارگیری
            processing_time = (time.time() - start_time) * 1000
            analysis['processing_time'] = processing_time
            
            self.performance_stats['messages_analyzed'] += 1
            self.performance_stats['processing_time'] += processing_time
            self.performance_stats['tags_generated'] += len(analysis['topic_tags']) + len(analysis['content_tags'])
            
            return analysis
            
        except Exception as e:
            analysis['error'] = str(e)
            return analysis
    
    def _detect_topics(self, text: str) -> List[Dict[str, Any]]:
        """تشخیص موضوعات متن"""
        topics = []
        text_lower = text.lower()
        
        for topic, keywords in self.topic_keywords.items():
            matches = 0
            matched_keywords = []
            
            for keyword in keywords:
                if keyword in text_lower:
                    matches += 1
                    matched_keywords.append(keyword)
            
            if matches > 0:
                confidence = min((matches / len(keywords)) * 100, 100)
                topics.append({
                    'tag': topic,
                    'confidence': confidence,
                    'matches': matches,
                    'keywords_found': matched_keywords[:5]  # محدود به 5 کلمه
                })
        
        # مرتب‌سازی بر اساس اطمینان
        return sorted(topics, key=lambda x: x['confidence'], reverse=True)
    
    def _detect_content_type(self, text: str) -> List[Dict[str, Any]]:
        """تشخیص نوع محتوا"""
        content_types = []
        
        for content_type, pattern in self.content_patterns.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                confidence = min(len(matches) * 20, 100)  # هر match 20% اضافه می‌کند
                content_types.append({
                    'tag': content_type,
                    'confidence': confidence,
                    'matches': len(matches),
                    'examples': matches[:3]
                })
        
        return sorted(content_types, key=lambda x: x['confidence'], reverse=True)
    
    def _detect_time_tags(self, text: str) -> List[Dict[str, Any]]:
        """تشخیص تگ‌های زمانی"""
        time_tags = []
        
        for time_tag, pattern in self.time_tags.items():
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                confidence = min(len(matches) * 25, 100)
                time_tags.append({
                    'tag': time_tag,
                    'confidence': confidence,
                    'matches': len(matches),
                    'examples': matches[:2]
                })
        
        # اضافه کردن تگ زمان فعلی
        current_hour = datetime.now().hour
        if 5 <= current_hour < 12:
            time_tags.append({'tag': 'صبح_فعلی', 'confidence': 80, 'matches': 1})
        elif 12 <= current_hour < 14:
            time_tags.append({'tag': 'ظهر_فعلی', 'confidence': 80, 'matches': 1})
        elif 14 <= current_hour < 18:
            time_tags.append({'tag': 'عصر_فعلی', 'confidence': 80, 'matches': 1})
        else:
            time_tags.append({'tag': 'شب_فعلی', 'confidence': 80, 'matches': 1})
        
        return sorted(time_tags, key=lambda x: x['confidence'], reverse=True)
    
    def _analyze_sentiment(self, text: str) -> List[Dict[str, Any]]:
        """تحلیل احساسات متن"""
        sentiment_scores = {'مثبت': 0, 'منفی': 0, 'خنثی': 0}
        text_lower = text.lower()
        
        for sentiment, keywords in self.sentiment_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    sentiment_scores[sentiment] += 1
        
        # تبدیل به لیست با اطمینان
        sentiments = []
        total_matches = sum(sentiment_scores.values())
        
        if total_matches > 0:
            for sentiment, score in sentiment_scores.items():
                if score > 0:
                    confidence = (score / total_matches) * 100
                    sentiments.append({
                        'tag': sentiment,
                        'confidence': confidence,
                        'matches': score
                    })
        
        # اگر هیچ احساس مشخص نبود، خنثی در نظر بگیر
        if not sentiments:
            sentiments.append({
                'tag': 'خنثی',
                'confidence': 70,
                'matches': 0
            })
        
        return sorted(sentiments, key=lambda x: x['confidence'], reverse=True)
    
    def _generate_automatic_tags(self, text: str, context: Dict = None) -> List[str]:
        """تولید تگ‌های اتوماتیک اضافی"""
        auto_tags = []
        
        # تگ بر اساس طول متن
        word_count = len(text.split())
        if word_count < 10:
            auto_tags.append('کوتاه')
        elif word_count > 100:
            auto_tags.append('مفصل')
        else:
            auto_tags.append('متوسط')
        
        # تگ بر اساس زبان
        persian_chars = len(re.findall(r'[\u0600-\u06FF]', text))
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        
        if persian_chars > english_chars:
            auto_tags.append('فارسی')
        elif english_chars > persian_chars:
            auto_tags.append('انگلیسی')
        else:
            auto_tags.append('دوزبانه')
        
        # تگ بر اساس محتوای ویژه
        if re.search(r'https?://', text):
            auto_tags.append('حاوی_لینک')
        
        if re.search(r'@\w+', text):
            auto_tags.append('حاوی_منشن')
        
        if re.search(r'#\w+', text):
            auto_tags.append('حاوی_هشتگ')
        
        if re.search(r'\d+', text):
            auto_tags.append('حاوی_عدد')
        
        # تگ بر اساس علائم نگارشی
        if '؟' in text or '?' in text:
            auto_tags.append('سوالی')
        
        if '!' in text or '؛' in text:
            auto_tags.append('تأکیدی')
        
        # تگ بر اساس context
        if context:
            source_channel = context.get('source_channel', '').lower()
            if 'news' in source_channel or 'خبر' in source_channel:
                auto_tags.append('منبع_خبری')
            elif 'tech' in source_channel or 'فناور' in source_channel:
                auto_tags.append('منبع_فناوری')
        
        return auto_tags
    
    def _calculate_confidence_scores(self, text: str, analysis: Dict) -> Dict[str, float]:
        """محاسبه امتیاز اطمینان کلی"""
        scores = {}
        
        # امتیاز موضوعات
        if analysis['topic_tags']:
            avg_topic_confidence = sum(tag['confidence'] for tag in analysis['topic_tags']) / len(analysis['topic_tags'])
            scores['topics'] = avg_topic_confidence
        
        # امتیاز نوع محتوا
        if analysis['content_tags']:
            avg_content_confidence = sum(tag['confidence'] for tag in analysis['content_tags']) / len(analysis['content_tags'])
            scores['content_type'] = avg_content_confidence
        
        # امتیاز احساسات
        if analysis['sentiment_tags']:
            avg_sentiment_confidence = sum(tag['confidence'] for tag in analysis['sentiment_tags']) / len(analysis['sentiment_tags'])
            scores['sentiment'] = avg_sentiment_confidence
        
        # امتیاز کلی
        if scores:
            scores['overall'] = sum(scores.values()) / len(scores)
        
        return scores
    
    def get_suggested_hashtags(self, analysis: Dict[str, Any], max_tags: int = 10) -> List[str]:
        """پیشنهاد هشتگ‌ها بر اساس تحلیل"""
        hashtags = []
        
        # افزودن موضوعات با اطمینان بالا
        for topic in analysis.get('topic_tags', []):
            if topic['confidence'] > 30:  # حداقل 30% اطمینان
                hashtag = topic['tag'].replace(' ', '_').replace('‌', '_')
                hashtags.append(f"#{hashtag}")
        
        # افزودن نوع محتوا
        for content in analysis.get('content_tags', []):
            if content['confidence'] > 40:
                hashtag = content['tag'].replace(' ', '_').replace('‌', '_')
                hashtags.append(f"#{hashtag}")
        
        # افزودن احساسات قوی
        for sentiment in analysis.get('sentiment_tags', []):
            if sentiment['confidence'] > 60 and sentiment['tag'] != 'خنثی':
                hashtag = sentiment['tag'].replace(' ', '_').replace('‌', '_')
                hashtags.append(f"#{hashtag}")
        
        # افزودن تگ‌های اتوماتیک مهم
        important_auto_tags = ['حاوی_لینک', 'سوالی', 'تأکیدی', 'منبع_خبری']
        for tag in analysis.get('automatic_tags', []):
            if tag in important_auto_tags:
                hashtags.append(f"#{tag}")
        
        # حذف تکراری و محدود کردن تعداد
        unique_hashtags = list(dict.fromkeys(hashtags))  # حذف تکراری با حفظ ترتیب
        return unique_hashtags[:max_tags]
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """دریافت آمار عملکرد"""
        stats = self.performance_stats.copy()
        
        if stats['messages_analyzed'] > 0:
            stats['average_processing_time'] = f"{stats['processing_time'] / stats['messages_analyzed']:.2f}ms"
            stats['tags_per_message'] = f"{stats['tags_generated'] / stats['messages_analyzed']:.1f}"
        else:
            stats['average_processing_time'] = "0ms"
            stats['tags_per_message'] = "0"
        
        stats['topic_categories'] = len(self.topic_keywords)
        stats['content_patterns'] = len(self.content_patterns)
        
        return stats
    
    @lru_cache(maxsize=1000)
    def quick_tag_suggestion(self, text_hash: str, text: str) -> List[str]:
        """پیشنهاد سریع تگ با cache"""
        analysis = self.analyze_content(text)
        return self.get_suggested_hashtags(analysis, max_tags=5)

# نمونه سازی کلاس
smart_tagging_system = SmartTaggingSystem()