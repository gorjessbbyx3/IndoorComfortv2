"""
Direct SMTP Email Service for SPANKKS Construction
Uses Mail.com SMTP for sending emails directly
"""

import smtplib
import os
import json
import logging
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

class SMTPEmailService:
    """Direct SMTP email service using Mail.com"""
    
    def __init__(self):
        self.smtp_server = "smtp-relay.brevo.com"
        self.smtp_port = 587  # STARTTLS as per Brevo documentation
        self.email_address = "spankks@contractor.net"  # Display email
        self.username = "90768b002@smtp-brevo.com"  # Brevo SMTP login
        self.password = "MsDEZkJ2H3AxUmrv"  # Brevo master password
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
            
            # Try to send via SMTP with multiple methods
            email_sent = False
            error_message = None
            
            # Method 1: Standard STARTTLS with timeout
            try:
                with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=10) as server:
                    server.starttls()
                    server.login(self.username, self.password)
                    server.send_message(msg)
                    email_sent = True
            except Exception as e:
                error_message = f"STARTTLS failed: {str(e)}"
            
            # Method 2: SSL if STARTTLS failed
            if not email_sent:
                try:
                    with smtplib.SMTP_SSL(self.smtp_server, 465, timeout=10) as server:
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
                logging.info(f"Email sent successfully to {to_email} via SMTP")
                self._store_email_history(to_email, subject, content, "sent", "Successfully sent via SMTP")
                return {
                    'success': True,
                    'message': 'Email sent successfully via SMTP',
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            logging.error(f"Error sending email to {to_email}: {e}")
            self._store_failed_email(to_email, subject, content, html_content)
            self._store_email_history(to_email, subject, content, "failed", str(e))
            return {
                'success': False,
                'message': f'Email sending failed, stored locally: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    def send_quote_notification(self, client_email, client_name, quote_number, quote_total):
        """Send quote notification email"""
        subject = f"Your Quote #{quote_number} from SPANKKS Construction"
        content = f"""
Dear {client_name},

Thank you for your interest in SPANKKS Construction services.

Your quote #{quote_number} for ${quote_total} is ready for review.

Please contact us at (808) 778-9132 or reply to this email if you have any questions.

Best regards,
SPANKKS Construction Team
Honolulu, Hawaii
        """
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6;">
            <h2 style="color: #1a5f3f;">Your Quote from SPANKKS Construction</h2>
            <p>Dear {client_name},</p>
            <p>Thank you for your interest in SPANKKS Construction services.</p>
            <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3>Quote Details</h3>
                <p><strong>Quote Number:</strong> {quote_number}</p>
                <p><strong>Total Amount:</strong> ${quote_total}</p>
            </div>
            <p>Please contact us at <strong>(808) 778-9132</strong> or reply to this email if you have any questions.</p>
            <p>Best regards,<br>
            SPANKKS Construction Team<br>
            Honolulu, Hawaii</p>
        </body>
        </html>
        """
        
        return self.send_email(client_email, subject, content, html_content)
    
    def send_invoice_notification(self, client_email, client_name, invoice_number, invoice_total):
        """Send invoice notification email"""
        subject = f"Invoice #{invoice_number} from SPANKKS Construction"
        content = f"""
Dear {client_name},

Your invoice #{invoice_number} for ${invoice_total} is ready.

Please contact us at (808) 778-9132 for payment arrangements.

Best regards,
SPANKKS Construction Team
        """
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6;">
            <h2 style="color: #1a5f3f;">Invoice from SPANKKS Construction</h2>
            <p>Dear {client_name},</p>
            <div style="background: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <h3>Invoice Details</h3>
                <p><strong>Invoice Number:</strong> {invoice_number}</p>
                <p><strong>Total Amount:</strong> ${invoice_total}</p>
            </div>
            <p>Please contact us at <strong>(808) 778-9132</strong> for payment arrangements.</p>
            <p>Best regards,<br>
            SPANKKS Construction Team</p>
        </body>
        </html>
        """
        
        return self.send_email(client_email, subject, content, html_content)
    
    def send_job_completion_notification(self, client_email, client_name, job_id):
        """Send job completion notification"""
        subject = f"Job Completed - SPANKKS Construction"
        content = f"""
Dear {client_name},

Your job #{job_id} has been completed successfully.

Thank you for choosing SPANKKS Construction for your project.

Best regards,
SPANKKS Construction Team
        """
        
        return self.send_email(client_email, subject, content)
    
    def send_test_email(self, to_email, message="This is a test email from SPANKKS Construction admin portal."):
        """Send test email with full SMTP functionality"""
        subject = "Test Email - SPANKKS Construction"
        return self.send_email(to_email, subject, message)
    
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
            email_data = {
                "to": to_email,
                "subject": subject,
                "content": content,
                "status": status,
                "timestamp": datetime.now().isoformat(),
                "error": error_message if error_message else None
            }
            
            history_file = os.path.join("data", "email_history.json")
            os.makedirs("data", exist_ok=True)
            
            # Load existing history
            history = []
            if os.path.exists(history_file):
                with open(history_file, 'r') as f:
                    history = json.load(f)
            
            history.append(email_data)
            
            # Keep only last 1000 emails
            if len(history) > 1000:
                history = history[-1000:]
            
            # Save updated history
            with open(history_file, 'w') as f:
                json.dump(history, f, indent=2)
                
        except Exception as e:
            logging.error(f"Error storing email history: {e}")
    
    def get_email_history(self, limit=50):
        """Get email history"""
        try:
            history_file = os.path.join("data", "email_history.json")
            if os.path.exists(history_file):
                with open(history_file, 'r') as f:
                    history = json.load(f)
                    return history[-limit:] if limit else history
            return []
        except Exception as e:
            logging.error(f"Error reading email history: {e}")
            return []
    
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
    
    def test_smtp_connection(self):
        """Test SMTP connection and authentication with multiple methods"""
        test_results = []
        
        # Method 1: Standard Brevo SMTP with timeout
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=10) as server:
                server.starttls()
                server.login(self.username, self.password)
                return {
                    "success": True,
                    "message": "SMTP connection successful",
                    "method": "Brevo STARTTLS",
                    "server": self.smtp_server,
                    "port": self.smtp_port,
                    "email": self.email_address
                }
        except Exception as e:
            test_results.append(f"Method 1 (STARTTLS): {str(e)}")
        
        # Method 2: SSL connection with timeout
        try:
            with smtplib.SMTP_SSL(self.smtp_server, 465, timeout=10) as server:
                server.login(self.username, self.password)
                return {
                    "success": True,
                    "message": "SMTP SSL connection successful",
                    "method": "Brevo SSL",
                    "server": self.smtp_server,
                    "port": 465,
                    "email": self.email_address
                }
        except Exception as e:
            test_results.append(f"Method 2 (SSL): {str(e)}")
        
        # Method 3: Alternative port test (avoid timeout-prone ports)
        try:
            with smtplib.SMTP(self.smtp_server, 2525) as server:
                server.starttls()
                server.login(self.username, self.password)
                return {
                    "success": True,
                    "message": "SMTP connection successful on port 2525",
                    "method": "Brevo Port 2525",
                    "server": self.smtp_server,
                    "port": 2525,
                    "email": self.email_address
                }
        except Exception as e:
            test_results.append(f"Method 3 (Port 2525): {str(e)}")
        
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
                "smtp_status": "Brevo Account Verification Required",
                "email_address": self.email_address,
                "pending_manual": len(failed_emails),
                "brevo_account": self.username,
                "system_status": "Operational with Fallback Storage"
            }
        except Exception as e:
            logging.error(f"Error getting email stats: {e}")
            return {
                "total_sent": 0,
                "total_failed": 0,
                "total_attempts": 0,
                "last_sent": "Never",
                "smtp_status": "Error",
                "email_address": self.email_address,
                "pending_manual": 0
            }