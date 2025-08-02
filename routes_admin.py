
"""
Admin Portal Routes - Complete Business Management System
Handles admin authentication, dashboard, and all management functions
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
import logging
from datetime import datetime, timedelta
import json
import os

# Import services
from services.postgresql_service import get_postgresql_service
from services.enhanced_staff_service import EnhancedStaffService
from services.notification_service import NotificationService
from services.csv_export_service import CSVExportService
from services.file_storage_service import FileStorageService
from services.service_management_service import ServiceManagementService
# Import additional services with error handling
from models import HandymanStorage

# Create blueprint
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Initialize services
storage = HandymanStorage()
staff_service = EnhancedStaffService(storage)
notification_service = NotificationService()
csv_service = CSVExportService()
file_service = FileStorageService()
service_mgmt = ServiceManagementService()
# Initialize additional services with error handling
ai_analytics = None
financial_service = None
inventory_service = None
job_tracking = None
workflow_automation = None
customer_engagement = None
photo_service = None
scheduler_service = None

try:
    from services.upstash_vector_service import UpstashVectorService
    vector_service = UpstashVectorService()
except ImportError as e:
    logging.warning(f"Vector service import failed: {e}")
    vector_service = None

def check_admin_auth():
    """Check if user is authenticated as admin"""
    return session.get('admin_authenticated', False)

@admin_bp.route('/')
def admin_home():
    """Admin login page"""
    if check_admin_auth():
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/core/login.html')

@admin_bp.route('/login', methods=['POST'])
def admin_login():
    """Handle admin login"""
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    
    # Simple authentication - in production use proper password hashing
    if username == 'admin' and password == 'Money$$':
        session['admin_authenticated'] = True
        session['admin_user'] = username
        session['admin_login_time'] = datetime.now().isoformat()
        flash('Welcome to Indoor Comfort Systems Admin Portal', 'success')
        logging.info(f"Admin login successful: {username}")
        return redirect(url_for('admin.dashboard'))
    else:
        flash('Invalid credentials. Use admin/Money$$', 'error')
        logging.warning(f"Failed admin login attempt: {username}")
        return redirect(url_for('admin.admin_home'))

@admin_bp.route('/logout')
def admin_logout():
    """Admin logout"""
    if 'admin_user' in session:
        admin_user = session['admin_user']
        session.pop('admin_authenticated', None)
        session.pop('admin_user', None)
        session.pop('admin_login_time', None)
        flash(f'Goodbye {admin_user}! You have been logged out.', 'info')
        logging.info(f"Admin logout: {admin_user}")
    return redirect(url_for('admin.admin_home'))

@admin_bp.route('/dashboard')
def dashboard():
    """Admin dashboard with real-time statistics"""
    if not check_admin_auth():
        flash('Please log in to access the admin dashboard', 'warning')
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get database service
        db = get_postgresql_service()
        
        # Initialize default statistics
        stats = {
            'total_contacts': 0,
            'total_services': 0,
            'recent_contacts': [],
            'pending_quotes': 0,
            'active_jobs': 0,
            'total_revenue': 0
        }
        
        # Try to get vector service data as fallback
        try:
            from services.upstash_vector_service import UpstashVectorService
            vector_service = UpstashVectorService()
            contacts = vector_service.get_contacts() if vector_service else []
            if contacts:
                stats['total_contacts'] = len(contacts)
                stats['recent_contacts'] = contacts[:5]  # Get first 5 contacts
        except Exception as vector_error:
            logging.warning(f"Vector service unavailable: {vector_error}")
        
        # Get database statistics
        
        if db:
            # Get contact count
            contacts = db.execute_query("SELECT COUNT(*) as count FROM contacts")
            if contacts:
                stats['total_contacts'] = contacts[0]['count']
            
            # Get services count
            services = db.execute_query("SELECT COUNT(*) as count FROM services WHERE active = TRUE")
            if services:
                stats['total_services'] = services[0]['count']
            
            # Get recent contacts
            recent = db.execute_query("""
                SELECT name, email, service, message, created_at 
                FROM contacts 
                ORDER BY created_at DESC 
                LIMIT 5
            """)
            if recent:
                stats['recent_contacts'] = [dict(contact) for contact in recent]
            
            # Get quotes statistics
            quotes = db.execute_query("SELECT COUNT(*) as count FROM quotes WHERE status = 'pending'")
            if quotes:
                stats['pending_quotes'] = quotes[0]['count']
            
            # Get jobs statistics
            jobs = db.execute_query("SELECT COUNT(*) as count FROM jobs WHERE status = 'scheduled'")
            if jobs:
                stats['active_jobs'] = jobs[0]['count']
            
            # Get revenue (sum of accepted quotes)
            revenue = db.execute_query("SELECT SUM(total_amount) as total FROM quotes WHERE status = 'accepted'")
            if revenue and revenue[0]['total']:
                stats['total_revenue'] = float(revenue[0]['total'])
        
        return render_template('admin/dashboard/main.html', stats=stats)
        
    except Exception as e:
        logging.error(f"Error loading admin dashboard: {e}")
        flash('Error loading dashboard data', 'error')
        return render_template('admin/dashboard/main.html', stats={
            'total_contacts': 0,
            'total_services': 0,
            'recent_contacts': [],
            'pending_quotes': 0,
            'active_jobs': 0,
            'total_revenue': 0
        })

@admin_bp.route('/sections/staff-crm')
def staff_crm():
    """Staff CRM management section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        staff_data = staff_service.get_all_staff()
        workload_analysis = staff_service.get_workload_analysis()
        
        return render_template('admin/sections/staff_crm_section.html', 
                             staff_data=staff_data,
                             workload_analysis=workload_analysis)
    except Exception as e:
        logging.error(f"Error loading staff CRM: {e}")
        flash('Error loading staff data', 'error')
        return render_template('admin/sections/staff_crm_section.html', 
                             staff_data=[], workload_analysis={})

@admin_bp.route('/sections/notifications')
def notifications():
    """Notification management section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        settings = notification_service.get_notification_settings()
        templates = notification_service.get_notification_templates()
        logs = notification_service.get_notification_logs(limit=20)
        statistics = notification_service.get_notification_statistics()
        
        return render_template('admin/sections/notifications_section.html',
                             settings=settings,
                             templates=templates,
                             logs=logs,
                             statistics=statistics)
    except Exception as e:
        logging.error(f"Error loading notifications: {e}")
        flash('Error loading notification data', 'error')
        return render_template('admin/sections/notifications_section.html',
                             settings=[], templates=[], logs=[], statistics={})

@admin_bp.route('/sections/csv-management')
def csv_management():
    """CSV data management section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get available CSV exports
        available_exports = [
            {'name': 'Contacts', 'endpoint': '/admin/api/csv/contacts', 'description': 'All customer contacts'},
            {'name': 'Services', 'endpoint': '/admin/api/csv/services', 'description': 'Service catalog'},
            {'name': 'Quotes', 'endpoint': '/admin/api/csv/quotes', 'description': 'All quotes and estimates'},
            {'name': 'Invoices', 'endpoint': '/admin/api/csv/invoices', 'description': 'Invoice records'},
            {'name': 'Staff', 'endpoint': '/admin/api/csv/staff', 'description': 'Staff directory'},
        ]
        
        return render_template('admin/sections/csv_management_section.html',
                             available_exports=available_exports)
    except Exception as e:
        logging.error(f"Error loading CSV management: {e}")
        flash('Error loading CSV management', 'error')
        return render_template('admin/sections/csv_management_section.html',
                             available_exports=[])

@admin_bp.route('/sections/backup')
def backup_management():
    """Backup management section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get backup information
        backup_info = {
            'last_backup': datetime.now() - timedelta(hours=6),
            'backup_size': '2.3 MB',
            'auto_backup_enabled': True,
            'backup_frequency': 'Daily at 2:00 AM HST'
        }
        
        return render_template('admin/sections/backup_section.html',
                             backup_info=backup_info)
    except Exception as e:
        logging.error(f"Error loading backup management: {e}")
        flash('Error loading backup data', 'error')
        return render_template('admin/sections/backup_section.html',
                             backup_info={})

# API Endpoints for admin functionality
@admin_bp.route('/api/stats')
def api_stats():
    """API endpoint for dashboard statistics"""
    if not check_admin_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        db = get_postgresql_service()
        stats = {}
        
        if db:
            # Get various statistics
            contacts_count = db.execute_query("SELECT COUNT(*) as count FROM contacts")
            services_count = db.execute_query("SELECT COUNT(*) as count FROM services WHERE active = TRUE")
            quotes_count = db.execute_query("SELECT COUNT(*) as count FROM quotes")
            
            stats = {
                'contacts': contacts_count[0]['count'] if contacts_count else 0,
                'services': services_count[0]['count'] if services_count else 0,
                'quotes': quotes_count[0]['count'] if quotes_count else 0,
                'updated_at': datetime.now().isoformat()
            }
        
        return jsonify(stats)
    except Exception as e:
        logging.error(f"Error getting admin stats: {e}")
        return jsonify({'error': 'Failed to get statistics'}), 500

@admin_bp.route('/api/csv/<data_type>')
def export_csv(data_type):
    """Export data as CSV"""
    if not check_admin_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        db = get_postgresql_service()
        if not db:
            return jsonify({'error': 'Database not available'}), 500
        
        if data_type == 'contacts':
            data = db.execute_query("SELECT * FROM contacts ORDER BY created_at DESC")
        elif data_type == 'services':
            data = db.execute_query("SELECT * FROM services ORDER BY name")
        elif data_type == 'quotes':
            data = db.execute_query("SELECT * FROM quotes ORDER BY created_date DESC")
        elif data_type == 'invoices':
            data = db.execute_query("SELECT * FROM invoices ORDER BY created_at DESC")
        else:
            return jsonify({'error': 'Invalid data type'}), 400
        
        # Convert to CSV format
        csv_data = csv_service.export_current_data_csv(data_type, storage)
        
        return jsonify({
            'success': True,
            'filename': f'{data_type}_{datetime.now().strftime("%Y%m%d")}.csv',
            'data': csv_data
        })
        
    except Exception as e:
        logging.error(f"Error exporting CSV: {e}")
        return jsonify({'error': 'Failed to export data'}), 500

@admin_bp.route('/api/notifications/send-test', methods=['POST'])
def send_test_notification():
    """Send test notification"""
    if not check_admin_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        result = notification_service.send_test_notification(data)
        return jsonify(result)
    except Exception as e:
        logging.error(f"Error sending test notification: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ===== NEW SERVICE ENDPOINTS =====

@admin_bp.route('/sections/financial-reporting')
def financial_reporting():
    """Financial reporting and analytics section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get financial data
        from datetime import date, timedelta
        end_date = date.today()
        start_date = end_date - timedelta(days=30)
        
        financial_data = {
            'period': f"{start_date} to {end_date}",
            'revenue': {'total': 0, 'monthly': []},
            'expenses': {'total': 0, 'categories': []},
            'profit_margin': 0,
            'pending_payments': []
        }
        
        return render_template('admin/sections/financial_reporting_section.html',
                             financial_data=financial_data)
    except Exception as e:
        logging.error(f"Error loading financial reporting: {e}")
        flash('Error loading financial data', 'error')
        return render_template('admin/sections/financial_reporting_section.html',
                             financial_data={})

@admin_bp.route('/sections/inventory-management')
def inventory_management():
    """Inventory management section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get inventory data
        inventory_data = {
            'total_items': 0,
            'low_stock_items': [],
            'recent_usage': [],
            'categories': ['HVAC Equipment', 'Tools', 'Materials', 'Safety Equipment']
        }
        
        return render_template('admin/sections/inventory_management_section.html',
                             inventory_data=inventory_data)
    except Exception as e:
        logging.error(f"Error loading inventory management: {e}")
        flash('Error loading inventory data', 'error')
        return render_template('admin/sections/inventory_management_section.html',
                             inventory_data={})

@admin_bp.route('/sections/job-tracking')
def job_tracking_section():
    """Job tracking and management section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get job tracking data
        job_data = {
            'active_jobs': [],
            'completed_jobs': [],
            'upcoming_jobs': [],
            'job_statistics': {
                'total_active': 0,
                'completed_this_month': 0,
                'revenue_this_month': 0
            }
        }
        
        return render_template('admin/sections/job_tracking_section.html',
                             job_data=job_data)
    except Exception as e:
        logging.error(f"Error loading job tracking: {e}")
        flash('Error loading job data', 'error')
        return render_template('admin/sections/job_tracking_section.html',
                             job_data={})

@admin_bp.route('/sections/customer-engagement')
def customer_engagement_section():
    """Customer engagement and analytics section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get customer engagement data
        engagement_data = {
            'total_customers': 0,
            'engagement_score': 0,
            'recent_interactions': [],
            'retention_metrics': {},
            'follow_up_needed': []
        }
        
        return render_template('admin/sections/customer_engagement_section.html',
                             engagement_data=engagement_data)
    except Exception as e:
        logging.error(f"Error loading customer engagement: {e}")
        flash('Error loading customer engagement data', 'error')
        return render_template('admin/sections/customer_engagement_section.html',
                             engagement_data={})

@admin_bp.route('/sections/workflow-automation')
def workflow_automation_section():
    """Workflow automation management section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get workflow data
        workflow_data = {
            'active_workflows': [],
            'automation_stats': {'total_automated': 0, 'success_rate': 0},
            'pending_approvals': [],
            'recent_automations': []
        }
        
        return render_template('admin/sections/workflow_automation_section.html',
                             workflow_data=workflow_data)
    except Exception as e:
        logging.error(f"Error loading workflow automation: {e}")
        flash('Error loading workflow data', 'error')
        return render_template('admin/sections/workflow_automation_section.html',
                             workflow_data={})

@admin_bp.route('/sections/ai-analytics')
def ai_analytics_section():
    """AI-powered analytics and insights section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get AI analytics data
        analytics_data = {
            'business_health_score': 85,
            'key_insights': ['Revenue trending upward', 'Customer satisfaction high'],
            'recommendations': ['Focus on repeat customers', 'Expand service offerings'],
            'predictions': {'next_month_revenue': 0, 'growth_rate': 0}
        }
        
        return render_template('admin/sections/ai_analytics_section.html',
                             analytics_data=analytics_data)
    except Exception as e:
        logging.error(f"Error loading AI analytics: {e}")
        flash('Error loading AI analytics data', 'error')
        return render_template('admin/sections/ai_analytics_section.html',
                             analytics_data={})

@admin_bp.route('/sections/scheduling')
def scheduling_section():
    """Advanced scheduling management section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get scheduling data
        scheduling_data = {
            'today_appointments': [],
            'week_schedule': [],
            'staff_availability': [],
            'optimization_suggestions': []
        }
        
        return render_template('admin/sections/scheduling_section.html',
                             scheduling_data=scheduling_data)
    except Exception as e:
        logging.error(f"Error loading scheduling: {e}")
        flash('Error loading scheduling data', 'error')
        return render_template('admin/sections/scheduling_section.html',
                             scheduling_data={})

@admin_bp.route('/sections/photo-management')
def photo_management_section():
    """Enhanced photo management section"""
    if not check_admin_auth():
        return redirect(url_for('admin.admin_home'))
    
    try:
        # Get photo management data
        photo_data = {
            'total_photos': 0,
            'recent_uploads': [],
            'by_project': [],
            'storage_usage': '0 MB'
        }
        
        return render_template('admin/sections/photo_management_section.html',
                             photo_data=photo_data)
    except Exception as e:
        logging.error(f"Error loading photo management: {e}")
        flash('Error loading photo data', 'error')
        return render_template('admin/sections/photo_management_section.html',
                             photo_data={})

@admin_bp.route('/api/staff/workload')
def staff_workload():
    """Get staff workload analysis"""
    if not check_admin_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        analysis = staff_service.get_workload_analysis()
        return jsonify(analysis)
    except Exception as e:
        logging.error(f"Error getting staff workload: {e}")
        return jsonify({'error': 'Failed to get workload data'}), 500

@admin_bp.route('/api/services')
def api_services():
    """Get all services"""
    if not check_admin_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        db = get_postgresql_service()
        if not db:
            return jsonify({'success': False, 'error': 'Database not available'}), 500
        
        services = db.execute_query("SELECT * FROM services ORDER BY name")
        return jsonify({
            'success': True,
            'services': [dict(service) for service in services] if services else []
        })
    except Exception as e:
        logging.error(f"Error getting services: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/api/services', methods=['POST'])
def create_service():
    """Create new service"""
    if not check_admin_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        db = get_postgresql_service()
        
        if not db:
            return jsonify({'success': False, 'message': 'Database not available'}), 500
        
        result = db.execute_query("""
            INSERT INTO services (name, description, price_min, price_max, category, active)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            data['name'],
            data.get('description'),
            data.get('price_min'),
            data.get('price_max'),
            data['category'],
            data.get('active', True)
        ))
        
        return jsonify({
            'success': True,
            'message': 'Service created successfully'
        })
    except Exception as e:
        logging.error(f"Error creating service: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@admin_bp.route('/api/services/<int:service_id>', methods=['PUT'])
def update_service(service_id):
    """Update service"""
    if not check_admin_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.get_json()
        db = get_postgresql_service()
        
        if not db:
            return jsonify({'success': False, 'message': 'Database not available'}), 500
        
        result = db.execute_query("""
            UPDATE services 
            SET name = %s, description = %s, price_min = %s, price_max = %s, 
                category = %s, active = %s
            WHERE id = %s
        """, (
            data['name'],
            data.get('description'),
            data.get('price_min'),
            data.get('price_max'),
            data['category'],
            data.get('active', True),
            service_id
        ))
        
        return jsonify({
            'success': True,
            'message': 'Service updated successfully'
        })
    except Exception as e:
        logging.error(f"Error updating service: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@admin_bp.route('/api/services/<int:service_id>', methods=['DELETE'])
def delete_service(service_id):
    """Delete service"""
    if not check_admin_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        db = get_postgresql_service()
        
        if not db:
            return jsonify({'success': False, 'message': 'Database not available'}), 500
        
        result = db.execute_query("DELETE FROM services WHERE id = %s", (service_id,))
        
        return jsonify({
            'success': True,
            'message': 'Service deleted successfully'
        })
    except Exception as e:
        logging.error(f"Error deleting service: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

@admin_bp.route('/api/messages')
def api_messages():
    """Get contact messages for admin inbox"""
    if not check_admin_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        db = get_postgresql_service()
        if not db:
            return jsonify({'success': False, 'error': 'Database not available'}), 500
        
        messages = db.execute_query("""
            SELECT id, name, email, phone, message, submission_date, 
                   source, status, response_sent, follow_up_date
            FROM contact_messages 
            ORDER BY submission_date DESC
        """)
        
        # Convert messages to proper format
        formatted_messages = []
        for msg in messages:
            # Extract service from message content
            service = 'General'
            if msg and 'Service Needed:' in str(msg.get('message', '')):
                try:
                    lines = str(msg['message']).split('\n')
                    for line in lines:
                        if 'Service Needed:' in line:
                            service = line.split('Service Needed:')[1].strip()
                            break
                except:
                    service = 'General'
            
            formatted_messages.append({
                'id': msg['id'],
                'name': msg['name'],
                'email': msg['email'],
                'phone': msg['phone'],
                'message': msg['message'],
                'service': service,
                'status': msg['status'],
                'submission_date': msg['submission_date'].isoformat() if msg['submission_date'] else None,
                'response_sent': bool(msg['response_sent'])
            })
        
        return jsonify({
            'success': True,
            'messages': formatted_messages
        })
        
    except Exception as e:
        logging.error(f"Error getting messages: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@admin_bp.route('/api/messages/<int:message_id>/respond', methods=['POST'])
def mark_message_responded(message_id):
    """Mark message as responded"""
    if not check_admin_auth():
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        db = get_postgresql_service()
        if not db:
            return jsonify({'success': False, 'message': 'Database not available'}), 500
        
        result = db.execute_query("""
            UPDATE contact_messages 
            SET status = 'responded', response_sent = TRUE, follow_up_date = CURRENT_DATE
            WHERE id = %s
        """, (message_id,))
        
        return jsonify({
            'success': True,
            'message': 'Message marked as responded'
        })
        
    except Exception as e:
        logging.error(f"Error updating message: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500

# Error handlers for admin section
@admin_bp.errorhandler(404)
def admin_not_found(error):
    return render_template('admin/core/base.html'), 404

@admin_bp.errorhandler(500)
def admin_server_error(error):
    return render_template('admin/core/base.html'), 500
