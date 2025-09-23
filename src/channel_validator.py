import requests
import re
from typing import Tuple, Optional
import config

class ChannelValidator:
    """اعتبارسنجی و بررسی دسترسی کانال‌ها"""
    
    def __init__(self):
        self.bot_token = config.bot_token
    
    def validate_channel_format(self, channel_url: str) -> Tuple[bool, str]:
        """بررسی فرمت URL کانال"""
        if not channel_url:
            return False, "URL کانال خالی است"
        
        # تصحیح فرمت
        normalized_url = self._normalize_url(channel_url)
        
        # بررسی الگوهای معتبر
        patterns = [
            r'^https://t\.me/[a-zA-Z0-9_]+$',  # کانال عمومی
            r'^https://t\.me/joinchat/[a-zA-Z0-9_-]+$',  # کانال خصوصی
            r'^@[a-zA-Z0-9_]+$',  # username
            r'^-?[0-9]+$'  # chat ID
        ]
        
        for pattern in patterns:
            if re.match(pattern, normalized_url):
                return True, normalized_url
        
        return False, "فرمت URL نامعتبر است"
    
    def check_bot_access(self, channel_identifier: str) -> Tuple[bool, str]:
        """بررسی دسترسی ربات به کانال"""
        try:
            # تبدیل URL به شناسه مناسب
            chat_id = self._extract_chat_identifier(channel_identifier)
            
            # درخواست اطلاعات چت
            url = f"https://api.telegram.org/bot{self.bot_token}/getChat"
            params = {'chat_id': chat_id}
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    chat_info = data['result']
                    chat_type = chat_info.get('type', '')
                    chat_title = chat_info.get('title', 'نامشخص')
                    
                    return True, f"دسترسی موفق - {chat_title} ({chat_type})"
                else:
                    error_desc = data.get('description', 'خطای نامشخص')
                    return False, f"خطا: {error_desc}"
            else:
                return False, f"خطای HTTP: {response.status_code}"
                
        except requests.RequestException as e:
            return False, f"خطای شبکه: {str(e)}"
        except Exception as e:
            return False, f"خطای غیرمنتظره: {str(e)}"
    
    def check_admin_permissions(self, channel_identifier: str) -> Tuple[bool, str, dict]:
        """بررسی مجوزهای ادمین ربات در کانال"""
        try:
            chat_id = self._extract_chat_identifier(channel_identifier)
            
            # دریافت اطلاعات عضویت ربات
            url = f"https://api.telegram.org/bot{self.bot_token}/getChatMember"
            params = {
                'chat_id': chat_id,
                'user_id': self._get_bot_id()
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    member_info = data['result']
                    status = member_info.get('status', '')
                    
                    permissions = {
                        'can_post_messages': member_info.get('can_post_messages', False),
                        'can_edit_messages': member_info.get('can_edit_messages', False),
                        'can_delete_messages': member_info.get('can_delete_messages', False),
                        'can_manage_chat': member_info.get('can_manage_chat', False)
                    }
                    
                    if status == 'administrator':
                        return True, "ربات ادمین است", permissions
                    elif status == 'member':
                        return True, "ربات عضو است", permissions
                    else:
                        return False, f"وضعیت: {status}", permissions
                else:
                    error_desc = data.get('description', 'خطای نامشخص')
                    return False, f"خطا: {error_desc}", {}
            else:
                return False, f"خطای HTTP: {response.status_code}", {}
                
        except Exception as e:
            return False, f"خطا: {str(e)}", {}
    
    def get_channel_info(self, channel_identifier: str) -> Optional[dict]:
        """دریافت اطلاعات کامل کانال"""
        try:
            chat_id = self._extract_chat_identifier(channel_identifier)
            
            url = f"https://api.telegram.org/bot{self.bot_token}/getChat"
            params = {'chat_id': chat_id}
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    chat_info = data['result']
                    return {
                        'id': chat_info.get('id'),
                        'title': chat_info.get('title', 'نامشخص'),
                        'type': chat_info.get('type', ''),
                        'username': chat_info.get('username', ''),
                        'description': chat_info.get('description', ''),
                        'member_count': chat_info.get('members_count', 0),
                        'invite_link': chat_info.get('invite_link', '')
                    }
            
            return None
            
        except Exception as e:
            print(f"Error getting channel info: {e}")
            return None
    
    def _normalize_url(self, url: str) -> str:
        """تصحیح فرمت URL"""
        url = url.strip()
        
        # حذف @ از ابتدا
        if url.startswith('@'):
            url = url[1:]
        
        # اضافه کردن https://t.me/ اگر لازم باشد
        if not url.startswith('https://') and not url.startswith('-') and not url.isdigit():
            if not url.startswith('t.me/'):
                url = 'https://t.me/' + url
            else:
                url = 'https://' + url
        
        return url
    
    def _extract_chat_identifier(self, channel_identifier: str) -> str:
        """استخراج شناسه مناسب برای API"""
        # اگر شناسه عددی است
        if channel_identifier.lstrip('-').isdigit():
            return channel_identifier
        
        # اگر username است
        if channel_identifier.startswith('@'):
            return channel_identifier
        
        # اگر URL است
        if 'https://t.me/' in channel_identifier:
            if '/joinchat/' in channel_identifier:
                # کانال خصوصی - نمی‌توان با getChat بررسی کرد
                raise ValueError("امکان بررسی کانال‌های خصوصی با لینک دعوت وجود ندارد")
            else:
                # استخراج username از URL
                username = channel_identifier.split('/')[-1]
                return f"@{username}"
        
        # اگر فقط username است
        if not channel_identifier.startswith('@'):
            return f"@{channel_identifier}"
        
        return channel_identifier
    
    def _get_bot_id(self) -> int:
        """دریافت شناسه ربات"""
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/getMe"
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('ok'):
                    return data['result']['id']
            
            return 0  # مقدار پیش‌فرض
            
        except:
            return 0

# نمونه سازی کلاس
channel_validator = ChannelValidator()