from datetime import datetime
import pytz
from flask import request
import re

def get_user_timezone():
    """Get user timezone from browser or default to Hawaii"""
    try:
        # Try to get timezone from Accept-Language header or other indicators
        # In a real implementation, you might use JavaScript to detect timezone
        # and send it via header or session
        
        # Check if timezone is set in session/headers (would be set by frontend JS)
        user_tz = None
        
        # For now, we'll use a basic detection based on Accept-Language
        if request and hasattr(request, 'headers'):
            accept_lang = request.headers.get('Accept-Language', '')
            
            # Basic timezone mapping based on common locales
            timezone_map = {
                'en-US': 'America/New_York',
                'en-GB': 'Europe/London', 
                'de': 'Europe/Berlin',
                'fr': 'Europe/Paris',
                'ja': 'Asia/Tokyo',
                'zh': 'Asia/Shanghai',
                'es': 'Europe/Madrid',
                'pt': 'America/Sao_Paulo',
                'ru': 'Europe/Moscow',
                'it': 'Europe/Rome'
            }
            
            for lang, tz in timezone_map.items():
                if lang in accept_lang.lower():
                    user_tz = tz
                    break
        
        # Default to Hawaii if no detection
        if not user_tz:
            user_tz = 'Pacific/Honolulu'
            
        return pytz.timezone(user_tz)
        
    except Exception:
        # Fallback to Hawaii timezone
        return pytz.timezone('Pacific/Honolulu')

def get_hawaii_time():
    """Get current time in Hawaii timezone (legacy function)"""
    hawaii_tz = pytz.timezone('Pacific/Honolulu')
    utc_now = datetime.utcnow().replace(tzinfo=pytz.UTC)
    return utc_now.astimezone(hawaii_tz)

def get_user_time():
    """Get current time in user's timezone"""
    user_tz = get_user_timezone()
    utc_now = datetime.utcnow().replace(tzinfo=pytz.UTC)
    return utc_now.astimezone(user_tz)

def format_datetime_for_user(dt, format_str='%Y-%m-%d %H:%M:%S %Z'):
    """Format datetime in user's timezone"""
    if isinstance(dt, str):
        try:
            # Parse ISO format datetime
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        except:
            return dt
    
    if dt.tzinfo is None:
        # Assume UTC if no timezone info
        dt = pytz.UTC.localize(dt)
    
    user_tz = get_user_timezone()
    user_dt = dt.astimezone(user_tz)
    return user_dt.strftime(format_str)

def format_currency(amount):
    """Format amount as currency"""
    try:
        return f"${float(amount):,.2f}"
    except (ValueError, TypeError):
        return f"${0.00:,.2f}"

def format_phone(phone):
    """Format phone number"""
    if not phone:
        return ""
    # Remove all non-digits
    digits = ''.join(filter(str.isdigit, str(phone)))
    if len(digits) == 10:
        return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    return str(phone)

def register_template_helpers(app):
    """Register all template helpers with Flask app"""
    # Add custom filters
    app.jinja_env.filters['format_currency'] = format_currency
    app.jinja_env.filters['format_phone'] = format_phone
    app.jinja_env.filters['format_datetime_for_user'] = format_datetime_for_user
    
    # Add global functions
    app.jinja_env.globals['get_hawaii_time'] = get_hawaii_time
    app.jinja_env.globals['get_user_time'] = get_user_time
    app.jinja_env.globals['get_user_timezone'] = get_user_timezone
    app.jinja_env.globals['business_phone'] = '(256) 885-0430'
    app.jinja_env.globals['business_email'] = 'info@indoorcomfortsystems.com'

# Template helper functions
template_helpers = {
    'get_hawaii_time': get_hawaii_time,
    'get_user_time': get_user_time,
    'get_user_timezone': get_user_timezone,
    'format_currency': format_currency,
    'format_phone': format_phone,
    'format_datetime_for_user': format_datetime_for_user
}