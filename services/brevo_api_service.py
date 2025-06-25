"""
Brevo API Service for SPANKKS Construction
Advanced email campaigns and automation using Brevo API
"""

import logging
import sib_api_v3_sdk
from sib_api_v3_sdk.rest import ApiException
from datetime import datetime, timedelta

class BrevoAPIService:
    """Brevo API service for advanced email campaigns"""
    
    def __init__(self):
        # Configure Brevo API
        configuration = sib_api_v3_sdk.Configuration()
        configuration.api_key['api-key'] = 'xsmtpsib-c3807e22416905c8557b1f2823b92d515bb6003d84f36320a9932a35fc987296-FVCancq0Tz8g1xrE'
        
        self.api_client = sib_api_v3_sdk.ApiClient(configuration)
        self.email_campaigns_api = sib_api_v3_sdk.EmailCampaignsApi(self.api_client)
        self.contacts_api = sib_api_v3_sdk.ContactsApi(self.api_client)
        self.transactional_emails_api = sib_api_v3_sdk.TransactionalEmailsApi(self.api_client)
        
        self.sender_email = "spankks@contractor.net"
        self.sender_name = "SPANKKS Construction"
        
        logging.info(f"Brevo API Service initialized with sender: {self.sender_name} <{self.sender_email}>")
    
    def send_transactional_email(self, to_email, to_name, subject, html_content, text_content=None):
        """Send transactional email via Brevo API"""
        try:
            sender = {"name": self.sender_name, "email": self.sender_email}
            to = [{"email": to_email, "name": to_name}]
            
            send_smtp_email = sib_api_v3_sdk.SendSmtpEmail(
                to=to,
                sender=sender,
                subject=subject,
                html_content=html_content,
                text_content=text_content
            )
            
            api_response = self.transactional_emails_api.send_transac_email(send_smtp_email)
            
            logging.info(f"Transactional email sent successfully to {to_email}")
            return {
                "success": True,
                "message": "Email sent via Brevo API",
                "message_id": api_response.message_id,
                "timestamp": datetime.now().isoformat()
            }
            
        except ApiException as e:
            logging.error(f"Error sending transactional email: {e}")
            return {
                "success": False,
                "message": f"Brevo API error: {str(e)}",
                "timestamp": datetime.now().isoformat()
            }
    
    def send_quote_notification(self, client_email, client_name, quote_number, quote_total):
        """Send professional quote notification"""
        subject = f"Your Quote #{quote_number} from SPANKKS Construction"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background: #1a5f3f; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 30px; }}
                .quote-box {{ background: #f8f9fa; border-left: 4px solid #1a5f3f; padding: 20px; margin: 20px 0; }}
                .footer {{ background: #f8f9fa; padding: 20px; text-align: center; font-size: 12px; }}
                .btn {{ background: #1a5f3f; color: white; padding: 12px 24px; text-decoration: none; border-radius: 5px; display: inline-block; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>SPANKKS Construction</h1>
                <p>Your Quote is Ready</p>
            </div>
            
            <div class="content">
                <h2>Dear {client_name},</h2>
                
                <p>Thank you for your interest in SPANKKS Construction services. We're excited to work with you on your project!</p>
                
                <div class="quote-box">
                    <h3>Quote Details</h3>
                    <p><strong>Quote Number:</strong> {quote_number}</p>
                    <p><strong>Total Amount:</strong> ${quote_total}</p>
                    <p><strong>Valid Until:</strong> {(datetime.now() + timedelta(days=30)).strftime('%B %d, %Y')}</p>
                </div>
                
                <p>Our team is ready to begin your project. This quote includes all materials, labor, and cleanup for the scope discussed.</p>
                
                <p>Questions? Call us at <strong>(808) 778-9132</strong> or reply to this email.</p>
                
                <p>Best regards,<br>
                <strong>SPANKKS Construction Team</strong><br>
                Honolulu, Hawaii</p>
            </div>
            
            <div class="footer">
                <p>SPANKKS Construction | Honolulu, Hawaii | (808) 778-9132 | spankks@contractor.net</p>
            </div>
        </body>
        </html>
        """
        
        text_content = f"""
Dear {client_name},

Thank you for your interest in SPANKKS Construction services.

Quote Details:
- Quote Number: {quote_number}
- Total Amount: ${quote_total}
- Valid Until: {(datetime.now() + timedelta(days=30)).strftime('%B %d, %Y')}

Questions? Call us at (808) 778-9132 or reply to this email.

Best regards,
SPANKKS Construction Team
Honolulu, Hawaii
        """
        
        return self.send_transactional_email(client_email, client_name, subject, html_content, text_content)
    
    def send_invoice_notification(self, client_email, client_name, invoice_number, invoice_total):
        """Send professional invoice notification"""
        subject = f"Invoice #{invoice_number} from SPANKKS Construction"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .header {{ background: #1a5f3f; color: white; padding: 20px; text-align: center; }}
                .content {{ padding: 30px; }}
                .invoice-box {{ background: #f8f9fa; border-left: 4px solid #dc3545; padding: 20px; margin: 20px 0; }}
                .footer {{ background: #f8f9fa; padding: 20px; text-align: center; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>SPANKKS Construction</h1>
                <p>Invoice Ready</p>
            </div>
            
            <div class="content">
                <h2>Dear {client_name},</h2>
                
                <p>Your project has been completed successfully! Please find your invoice details below.</p>
                
                <div class="invoice-box">
                    <h3>Invoice Details</h3>
                    <p><strong>Invoice Number:</strong> {invoice_number}</p>
                    <p><strong>Total Amount:</strong> ${invoice_total}</p>
                    <p><strong>Due Date:</strong> {(datetime.now() + timedelta(days=30)).strftime('%B %d, %Y')}</p>
                </div>
                
                <p>Payment can be made via:</p>
                <ul>
                    <li>Cash or Check</li>
                    <li>Venmo: @spankks-construction</li>
                    <li>Zelle: (808) 778-9132</li>
                </ul>
                
                <p>Thank you for choosing SPANKKS Construction for your project!</p>
                
                <p>Questions? Call us at <strong>(808) 778-9132</strong></p>
                
                <p>Best regards,<br>
                <strong>SPANKKS Construction Team</strong></p>
            </div>
            
            <div class="footer">
                <p>SPANKKS Construction | Honolulu, Hawaii | (808) 778-9132 | spankks@contractor.net</p>
            </div>
        </body>
        </html>
        """
        
        return self.send_transactional_email(client_email, client_name, subject, html_content)
    
    def create_email_campaign(self, campaign_name, subject, html_content, list_ids=None, schedule_time=None):
        """Create and send email campaign"""
        try:
            sender = {"name": self.sender_name, "email": self.sender_email}
            
            # Recipients setup
            recipients = {}
            if list_ids:
                recipients["listIds"] = list_ids
            else:
                recipients["listIds"] = []  # Send to all contacts
            
            email_campaign = sib_api_v3_sdk.CreateEmailCampaign(
                name=campaign_name,
                subject=subject,
                sender=sender,
                type="classic",
                html_content=html_content,
                recipients=recipients
            )
            
            if schedule_time:
                email_campaign.scheduled_at = schedule_time
            
            api_response = self.email_campaigns_api.create_email_campaign(email_campaign)
            
            logging.info(f"Email campaign created: {campaign_name}")
            return {
                "success": True,
                "message": "Campaign created successfully",
                "campaign_id": api_response.id,
                "timestamp": datetime.now().isoformat()
            }
            
        except ApiException as e:
            logging.error(f"Error creating email campaign: {e}")
            return {
                "success": False,
                "message": f"Campaign creation failed: {str(e)}",
                "timestamp": datetime.now().isoformat()
            }
    
    def add_contact(self, email, first_name=None, last_name=None, phone=None, list_ids=None):
        """Add contact to Brevo"""
        try:
            attributes = {}
            if first_name:
                attributes["FIRSTNAME"] = first_name
            if last_name:
                attributes["LASTNAME"] = last_name
            if phone:
                attributes["SMS"] = phone
            
            create_contact = sib_api_v3_sdk.CreateContact(
                email=email,
                attributes=attributes,
                list_ids=list_ids or []
            )
            
            api_response = self.contacts_api.create_contact(create_contact)
            
            logging.info(f"Contact added to Brevo: {email}")
            return {
                "success": True,
                "message": "Contact added successfully",
                "contact_id": api_response.id,
                "timestamp": datetime.now().isoformat()
            }
            
        except ApiException as e:
            logging.error(f"Error adding contact: {e}")
            return {
                "success": False,
                "message": f"Contact creation failed: {str(e)}",
                "timestamp": datetime.now().isoformat()
            }
    
    def get_lists(self):
        """Get all contact lists"""
        try:
            api_response = self.contacts_api.get_lists()
            return {
                "success": True,
                "lists": [{"id": lst.id, "name": lst.name, "total_subscribers": lst.total_subscribers} for lst in api_response.lists],
                "timestamp": datetime.now().isoformat()
            }
        except ApiException as e:
            logging.error(f"Error getting lists: {e}")
            return {
                "success": False,
                "message": f"Failed to get lists: {str(e)}",
                "timestamp": datetime.now().isoformat()
            }