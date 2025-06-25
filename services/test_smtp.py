"""
Test SMTP connection with detailed debugging
"""
import smtplib
import logging
from email.mime.text import MIMEText

# Set up logging
logging.basicConfig(level=logging.DEBUG)

def test_smtp_connection():
    """Test SMTP connection with various configurations"""
    
    email_configs = [
        {
            'server': 'smtp.mail.com',
            'port': 587,
            'use_tls': True,
            'email': 'spankks@contractor.net',
            'password': 'Camputer69!'
        },
        {
            'server': 'smtp.mail.com', 
            'port': 465,
            'use_ssl': True,
            'email': 'spankks@contractor.net',
            'password': 'Camputer69!'
        }
    ]
    
    for config in email_configs:
        try:
            print(f"\n--- Testing {config['server']}:{config['port']} ---")
            
            if config.get('use_ssl'):
                server = smtplib.SMTP_SSL(config['server'], config['port'])
            else:
                server = smtplib.SMTP(config['server'], config['port'])
                if config.get('use_tls'):
                    server.starttls()
            
            server.set_debuglevel(1)
            print(f"Attempting login with {config['email']}")
            server.login(config['email'], config['password'])
            print("SUCCESS: Login successful!")
            
            # Test sending a simple email
            msg = MIMEText("Test email from SPANKKS Construction")
            msg['Subject'] = 'SMTP Test'
            msg['From'] = config['email']
            msg['To'] = 'jhoutz@hawaii.edu'
            
            server.send_message(msg)
            print("SUCCESS: Test email sent!")
            server.quit()
            return True
            
        except Exception as e:
            print(f"ERROR: {e}")
            try:
                server.quit()
            except:
                pass
    
    return False

if __name__ == "__main__":
    test_smtp_connection()