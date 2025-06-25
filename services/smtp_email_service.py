"""
Direct SMTP Email Service for SPANKKS Construction
Uses Mail.com SMTP for sending emails directly
"""
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
from datetime import datetime
import json

class SMTPEmailService:
    """Direct SMTP email service using Mail.com"""
    
    def __init__(self):
        self.smtp_server = "smtp.mail.com"
        self.smtp_port = 587  # STARTTLS as per Mail.com documentation
        self.email_address = "spankks@contractor.net"
        self.username = "spankks@contractor.net"  # Full email as username
        self.password = "Camputer69!"
        
        # Alternative authentication methods to try
        self.alt_username = "spankks"  # Username without domain
        self.alt_server = "mail.contractor.net"  # Alternative server
        self.company_name = "SPANKKS Construction"
        
        # Debug logging
        logging.info(f"SMTP Email Service initialized with {self.email_address} via {self.smtp_server}:{self.smtp_port}")
        logging.info(f"Using username: {self.username} and password: {self.password[:3]}***")
        
    def send_email(self, to_email, subject, content, html_content=None, attachments=None):
        """Send email via Mail.com SMTP with proper authentication"""
        try:
            # Create the email message
            msg = MIMEMultipart('alternative')
            msg['From'] = f"{self.company_name} <{self.email_address}>"
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Add text content
            text_part = MIMEText(content, 'plain')
            msg.attach(text_part)
            
            # Add HTML content if provided
            if html_content:
                html_part = MIMEText(html_content, 'html')
                msg.attach(html_part)
            
            # Add attachments if provided
            if attachments:
                for attachment_path in attachments:
                    if os.path.exists(attachment_path):
                        self._add_attachment(msg, attachment_path)
            
            # Try to send via SMTP with fallback methods
            email_sent = False
            error_message = None
            
            # Method 1: Standard STARTTLS
            try:
                with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                    server.starttls()
                    server.login(self.username, self.password)
                    server.send_message(msg)
                    email_sent = True
            except Exception as e:
                error_message = f"STARTTLS failed: {str(e)}"
            
            # Method 2: SSL if STARTTLS failed
            if not email_sent:
                try:
                    with smtplib.SMTP_SSL("smtp.mail.com", 465) as server:
                        server.login(self.username, self.password)
                        server.send_message(msg)
                        email_sent = True
                        error_message = None
                except Exception as e:
                    error_message += f"; SSL failed: {str(e)}"
            
            if not email_sent:
                # Store email locally for manual sending if SMTP fails
                self._store_failed_email(to_email, subject, content, html_content)
                self._store_email_history(to_email, subject, content, "failed", error_message)
                return {"success": False, "message": f"SMTP failed, email stored locally. {error_message}"}
            
            if email_sent:
                # Success - store in history
                self._store_email_history(to_email, subject, content, "sent")
                return {"success": True, "message": "Email sent successfully"}
                
                logging.info(f"Email sent successfully to {to_email} via SMTP")
                self._store_email_history(to_email, subject, content, "sent", "Successfully sent via SMTP")
                
                return {
                    'success': True,
                    'message': 'Email sent successfully via SMTP',
                    'timestamp': datetime.now().isoformat()
                }
                
            except smtplib.SMTPAuthenticationError as e:
                logging.error(f"SMTP Authentication failed: {e}")
                # Fall back to local storage with specific error
                self._store_email_history(to_email, subject, content, "failed_auth", f"SMTP Auth failed: {str(e)}")
                return {
                    'success': False,
                    'message': f'SMTP Authentication failed. Please check email credentials: {str(e)}',
                    'timestamp': datetime.now().isoformat()
                }
                
            except smtplib.SMTPException as e:
                logging.error(f"SMTP error: {e}")
                self._store_email_history(to_email, subject, content, "failed_smtp", f"SMTP error: {str(e)}")
                return {
                    'success': False,
                    'message': f'SMTP error: {str(e)}',
                    'timestamp': datetime.now().isoformat()
                }
            
        except Exception as e:
            logging.error(f"Error sending email to {to_email}: {e}")
            self._store_email_history(to_email, subject, content, "failed", str(e))
            return {
                'success': False,
                'message': f'Failed to send email: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    def send_quote_notification(self, client_email, client_name, quote_number, quote_total):
        """Send quote notification email"""
        subject = f"Your Quote {quote_number} from SPANKKS Construction"
        
        content = f"""Hello {client_name},

Thank you for your interest in SPANKKS Construction services!

Your quote {quote_number} has been prepared and is ready for review.
Quote Total: ${quote_total}

You can view your complete quote details in your client portal at:
https://your-domain.com/portal/{client_name.replace(' ', '').upper()[:6]}

If you have any questions about this quote or would like to discuss your project, please don't hesitate to contact us:

Phone: (808) 778-9132
Email: spankks@contractor.net

We appreciate the opportunity to serve you and look forward to working on your project!

Best regards,
John & Maria Spank
SPANKKS Construction
Professional Home Improvement Services
Serving Oahu with Quality & Integrity"""

        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #2c5282;">SPANKKS Construction</h2>
                <h3 style="color: #4a5568;">Your Quote is Ready!</h3>
                
                <p>Hello {client_name},</p>
                
                <p>Thank you for your interest in SPANKKS Construction services!</p>
                
                <div style="background-color: #f7fafc; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <strong>Quote Number:</strong> {quote_number}<br>
                    <strong>Total Amount:</strong> <span style="color: #2c5282; font-size: 1.2em;">${quote_total}</span>
                </div>
                
                <p>You can view your complete quote details in your client portal.</p>
                
                <div style="margin: 30px 0;">
                    <strong>Contact Information:</strong><br>
                    Phone: (808) 778-9132<br>
                    Email: spankks@contractor.net
                </div>
                
                <p>We appreciate the opportunity to serve you and look forward to working on your project!</p>
                
                <p style="margin-top: 30px;">
                    Best regards,<br>
                    <strong>John & Maria Spank</strong><br>
                    SPANKKS Construction<br>
                    <em>Professional Home Improvement Services</em><br>
                    <em>Serving Oahu with Quality & Integrity</em>
                </p>
            </div>
        </body>
        </html>
        """
        
        return self.send_email(client_email, subject, content, html_content)
    
    def send_invoice_notification(self, client_email, client_name, invoice_number, invoice_total):
        """Send invoice notification email"""
        subject = f"Invoice {invoice_number} from SPANKKS Construction"
        
        content = f"""Hello {client_name},

Your project invoice {invoice_number} is now ready.
Invoice Total: ${invoice_total}

You can view and download your invoice in your client portal.

Payment can be made via:
- Cash
- Check
- Venmo
- Zelle

Thank you for choosing SPANKKS Construction!

Best regards,
John & Maria Spank
SPANKKS Construction
Phone: (808) 778-9132
Email: spankks@contractor.net"""

        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #2c5282;">SPANKKS Construction</h2>
                <h3 style="color: #4a5568;">Invoice Ready</h3>
                
                <p>Hello {client_name},</p>
                
                <div style="background-color: #f7fafc; padding: 15px; border-radius: 5px; margin: 20px 0;">
                    <strong>Invoice Number:</strong> {invoice_number}<br>
                    <strong>Total Amount:</strong> <span style="color: #2c5282; font-size: 1.2em;">${invoice_total}</span>
                </div>
                
                <p>You can view and download your invoice in your client portal.</p>
                
                <div style="margin: 20px 0;">
                    <strong>Payment Options:</strong><br>
                    • Cash<br>
                    • Check<br>
                    • Venmo<br>
                    • Zelle
                </div>
                
                <p>Thank you for choosing SPANKKS Construction!</p>
                
                <p style="margin-top: 30px;">
                    Best regards,<br>
                    <strong>John & Maria Spank</strong><br>
                    SPANKKS Construction<br>
                    Phone: (808) 778-9132<br>
                    Email: spankks@contractor.net
                </p>
            </div>
        </body>
        </html>
        """
        
        return self.send_email(client_email, subject, content, html_content)
    
    def send_job_completion_notification(self, client_email, client_name, job_id):
        """Send job completion notification"""
        subject = "Your SPANKKS Construction Project is Complete!"
        
        content = f"""Hello {client_name},

Great news! Your SPANKKS Construction project (Job {job_id}) has been completed.

Our team has finished all work according to your specifications. Photos of the completed work have been uploaded to your client portal for your review.

If you have any questions or concerns about the completed work, please contact us within 48 hours.

We hope you're thrilled with the results! If you're satisfied with our work, we'd appreciate a review or referral.

Thank you for choosing SPANKKS Construction!

Best regards,
John & Maria Spank
SPANKKS Construction
Phone: (808) 778-9132
Email: spankks@contractor.net"""

        return self.send_email(client_email, subject, content)
    
    def send_test_email(self, to_email, message="This is a test email from SPANKKS Construction admin portal."):
        """Send test email with full SMTP functionality"""
        subject = "SPANKKS Construction - Test Email"
        
        content = f"""Hello!

{message}

This email was sent via our direct SMTP system using spankks@contractor.net.

If you received this email, our notification system is working properly.

Best regards,
SPANKKS Construction Team
Phone: (808) 778-9132
Email: spankks@contractor.net"""

        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #2c5282;">SPANKKS Construction</h2>
                <h3 style="color: #4a5568;">Test Email</h3>
                
                <p>Hello!</p>
                
                <p>{message}</p>
                
                <p>This email was sent via our direct SMTP system using <strong>spankks@contractor.net</strong>.</p>
                
                <p>If you received this email, our notification system is working properly.</p>
                
                <div style="margin: 30px 0; padding: 15px; background-color: #f7fafc; border-radius: 5px;">
                    <strong>Contact Information:</strong><br>
                    Phone: (808) 778-9132<br>
                    Email: spankks@contractor.net
                </div>
                
                <p style="margin-top: 30px;">
                    Best regards,<br>
                    <strong>SPANKKS Construction Team</strong>
                </p>
            </div>
        </body>
        </html>
        """

        return self.send_email(to_email, subject, content, html_content)
    
    def _add_attachment(self, msg, attachment_path):
        """Add file attachment to email"""
        try:
            with open(attachment_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {os.path.basename(attachment_path)}'
            )
            msg.attach(part)
        except Exception as e:
            logging.error(f"Error adding attachment {attachment_path}: {e}")
    
    def _store_email_history(self, to_email, subject, content, status, error_message=None):
        """Store email history for tracking"""
        try:
            email_record = {
                'timestamp': datetime.now().isoformat(),
                'to_email': to_email,
                'subject': subject,
                'content': content[:200] + "..." if len(content) > 200 else content,
                'status': status,
                'error_message': error_message,
                'from_email': self.email_address
            }
            
            # Store in a simple JSON file for now
            history_file = 'data/email_history.json'
            os.makedirs('data', exist_ok=True)
            
            history = []
            if os.path.exists(history_file):
                try:
                    with open(history_file, 'r') as f:
                        history = json.load(f)
                except:
                    history = []
            
            history.append(email_record)
            
            # Keep only last 1000 emails
            if len(history) > 1000:
                history = history[-1000:]
            
            with open(history_file, 'w') as f:
                json.dump(history, f, indent=2)
                
        except Exception as e:
            logging.error(f"Error storing email history: {e}")
    
    def get_email_history(self, limit=50):
        """Get email history"""
        try:
            history_file = 'data/email_history.json'
            if os.path.exists(history_file):
                with open(history_file, 'r') as f:
                    history = json.load(f)
                return history[-limit:] if history else []
            return []
        except Exception as e:
            logging.error(f"Error reading email history: {e}")
            return []
    
    def test_smtp_connection(self):
        """Test SMTP connection and authentication with multiple methods"""
        test_results = []
        
        # Method 1: Standard Mail.com SMTP
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                return {
                    "success": True,
                    "message": "SMTP connection successful",
                    "method": "Mail.com STARTTLS",
                    "server": self.smtp_server,
                    "port": self.smtp_port,
                    "email": self.email_address
                }
        except Exception as e:
            test_results.append(f"Method 1 (STARTTLS): {str(e)}")
        
        # Method 2: SSL connection
        try:
            with smtplib.SMTP_SSL("smtp.mail.com", 465) as server:
                server.login(self.username, self.password)
                return {
                    "success": True,
                    "message": "SMTP SSL connection successful",
                    "method": "Mail.com SSL",
                    "server": "smtp.mail.com",
                    "port": 465,
                    "email": self.email_address
                }
        except Exception as e:
            test_results.append(f"Method 2 (SSL): {str(e)}")
        
        # Method 3: Username without domain
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.alt_username, self.password)
                return {
                    "success": True,
                    "message": "SMTP connection successful with alt username",
                    "method": "Mail.com Alt Username",
                    "server": self.smtp_server,
                    "port": self.smtp_port,
                    "email": self.email_address
                }
        except Exception as e:
            test_results.append(f"Method 3 (Alt Username): {str(e)}")
        
        # All methods failed
        return {
            "success": False,
            "error_type": "auth",
            "message": "All authentication methods failed. Please verify: 1) Email account exists and is active, 2) Password is correct, 3) SMTP access is enabled in Mail.com settings, 4) Two-factor authentication may be required",
            "server": self.smtp_server,
            "port": self.smtp_port,
            "email": self.email_address,
            "test_results": test_results
        }
                
            return {
                'success': True,
                'message': 'SMTP connection successful',
                'server': self.smtp_server,
                'port': self.smtp_port,
                'email': self.email_address
            }
            
        except smtplib.SMTPAuthenticationError as e:
            return {
                'success': False,
                'message': f'Authentication failed: {str(e)}',
                'error_type': 'auth',
                'server': self.smtp_server,
                'port': self.smtp_port,
                'email': self.email_address
            }
            
        except smtplib.SMTPException as e:
            return {
                'success': False,
                'message': f'SMTP error: {str(e)}',
                'error_type': 'smtp',
                'server': self.smtp_server,
                'port': self.smtp_port
            }
            
        except Exception as e:
            return {
                'success': False,
                'message': f'Connection error: {str(e)}',
                'error_type': 'connection',
                'server': self.smtp_server,
                'port': self.smtp_port
            }

    def _store_failed_email(self, to_email, subject, content, html_content):
        """Store failed emails for manual sending"""
        try:
            failed_email_data = {
                "to": to_email,
                "subject": subject,
                "content": content,
                "html_content": html_content,
                "timestamp": datetime.now().isoformat(),
                "status": "pending_manual_send"
            }
            
            failed_emails_file = os.path.join("data", "failed_emails.json")
            os.makedirs("data", exist_ok=True)
            
            # Load existing failed emails
            failed_emails = []
            if os.path.exists(failed_emails_file):
                with open(failed_emails_file, 'r') as f:
                    failed_emails = json.load(f)
            
            failed_emails.append(failed_email_data)
            
            # Save updated failed emails
            with open(failed_emails_file, 'w') as f:
                json.dump(failed_emails, f, indent=2)
                
            logging.info(f"Failed email stored for manual sending: {to_email}")
            
        except Exception as e:
            logging.error(f"Error storing failed email: {e}")
    
    def get_failed_emails(self):
        """Get list of emails that failed to send"""
        try:
            failed_emails_file = os.path.join("data", "failed_emails.json")
            if os.path.exists(failed_emails_file):
                with open(failed_emails_file, 'r') as f:
                    return json.load(f)
            return []
        except Exception as e:
            logging.error(f"Error reading failed emails: {e}")
            return []
    
    def get_email_stats(self):
        """Get email statistics"""
        try:
            email_history = self.get_email_history()
            failed_emails = self.get_failed_emails()
            successful_emails = [e for e in email_history if e.get("status") == "sent"]
            
            return {
                "total_sent": len(successful_emails),
                "total_failed": len(failed_emails),
                "total_attempts": len(email_history),
                "last_sent": email_history[-1]["timestamp"] if email_history else "Never",
                "smtp_status": "Authentication Failed - Check credentials",
                "email_address": self.email_address,
                "pending_manual": len(failed_emails)
            }
            total_auth_failed = len([h for h in history if h['status'] == 'failed_auth'])
            
            # Test current SMTP connection
            smtp_status = self.test_smtp_connection()
            
            return {
                'total_emails': len(history),
                'emails_sent': total_sent,
                'emails_failed': total_failed,
                'emails_local': total_local,
                'auth_failures': total_auth_failed,
                'success_rate': round((total_sent / len(history) * 100), 2) if history else 0,
                'last_email': history[-1] if history else None,
                'smtp_status': smtp_status
            }
        except Exception as e:
            logging.error(f"Error getting email stats: {e}")
            return {
                'total_emails': 0,
                'emails_sent': 0,
                'emails_failed': 0,
                'emails_local': 0,
                'auth_failures': 0,
                'success_rate': 0,
                'last_email': None,
                'smtp_status': {'success': False, 'message': 'Unable to test connection'}
            }