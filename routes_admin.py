"""
Admin-specific routes for SPANKKS Construction
All admin functionality using PostgreSQL database
"""

import os
import json
import logging
from flask import render_template, request, jsonify, redirect, url_for, flash, session
from datetime import datetime, timedelta
from config.app import app, db
# Import what's available from database models
try:
    from services.storage_service import StorageService
except ImportError:
    database_available = False
from services.storage_service import StorageService
from sqlalchemy import func, desc

# Initialize services
storage_service = StorageService()

@app.route('/admin/crm')
def admin_crm():
    """Customer CRM page with PostgreSQL data"""
    # Check admin authentication
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
    except Exception as e:
        logging.error(f"CRM page error: {e}")
        flash('Error loading CRM data', 'error')
        return redirect('/admin-home')

@app.route('/admin/jobs')
def admin_jobs():
    """Job management page with PostgreSQL data"""
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
    except Exception as e:
        logging.error(f"Jobs page error: {e}")
        flash('Error loading jobs data', 'error')
        return redirect('/admin-home')

@app.route('/admin/financial')
def admin_financial():
    """Financial reports page with PostgreSQL data"""
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
    except Exception as e:
        logging.error(f"Financial page error: {e}")
        flash('Error loading financial data', 'error')
        return redirect('/admin-home')

@app.route('/admin/staff')
def admin_staff():
    """Comprehensive staff management page with PostgreSQL data"""
    try:
            try:
            except Exception as time_log_error:
                logging.error(f"Time logs query error: {time_log_error}")
                time_logs = []

            # Get job assignments for each staff member
            job_assignments_result = conn.execute(db.text("""
                SELECT j.job_id, j.client_id, j.status, j.service_type, j.scheduled_date,
                       j.assigned_staff_ids, c.name as client_name
                FROM jobs j
                LEFT JOIN clients c ON j.client_id = c.client_id
                WHERE j.status IN ('scheduled', 'in_progress')
                ORDER BY j.scheduled_date ASC
            """))
            job_assignments = [dict(row._mapping) for row in job_assignments_result]

            # Add fallback staff if database is empty
            if not staff_data:
                staff_data = [
                    {
                        'staff_id': 'SPK001', 'name': 'Robert Spank', 'email': 'robert@spankks.com',
                        'phone': '(808) 778-9132', 'role': 'Owner/Lead Contractor', 
                        'skills': 'All Services', 'availability': 'Full-time',
                        'created_at': '2025-01-01', 'pin': '30078'
                    },
                    {
                        'staff_id': 'SPK002', 'name': 'Maria Spank', 'email': 'maria@spankks.com',
                        'phone': '(808) 555-0102', 'role': 'Co-Owner/Admin', 
                        'skills': 'Administration, Client Relations', 'availability': 'Full-time',
                        'created_at': '2025-01-01', 'pin': '30079'
                    }
                ]

            # Calculate staff metrics
            for staff in staff_data:
                staff_id = staff['staff_id']

                # Hours worked this week - handle UUID comparison
                staff_logs = [log for log in time_logs if str(log['staff_id']) == str(staff_id)]
                total_hours = 0
                for log in staff_logs:
                    if log['check_in'] and log['check_out']:
                        hours = (log['check_out'] - log['check_in']).total_seconds() / 3600
                        total_hours += hours
                staff['hours_this_week'] = round(total_hours, 1)

                # Active jobs - handle UUID comparison
                staff_jobs = [job for job in job_assignments if str(staff_id) in str(job['assigned_staff_ids'] or '')]
                staff['active_jobs'] = len(staff_jobs)
                staff['assigned_jobs'] = staff_jobs[:3]  # Show first 3 jobs

        return render_template('admin/sections/staff_management_section.html', 
                             staff=staff_data, 
                             time_logs=time_logs,
                             job_assignments=job_assignments)
    except Exception as e:
        logging.error(f"Staff management page error: {e}")
        flash('Error loading staff management data', 'error')
        return redirect('/admin-home')

@app.route('/admin/inventory')
def admin_inventory():
    """Advanced inventory management page with PostgreSQL data"""
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
    except Exception as e:
        logging.error(f"Inventory page error: {e}")
        flash('Error loading inventory data', 'error')
        return redirect('/admin-home')

@app.route('/admin/performance')
def admin_performance():
    """Performance dashboard with comprehensive business metrics"""
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
    except Exception as e:
        logging.error(f"Performance page error: {e}")
        flash('Error loading performance data', 'error')
        return redirect('/admin-home')

@app.route('/admin/financial-reports')
def admin_financial_reports():
    """Financial reports page with comprehensive business reports"""
    try:
    except Exception as e:
        logging.error(f"Financial reports page error: {e}")
        flash('Error loading financial reports', 'error')
        return redirect('/admin-home')

@app.route('/admin/quotes')
def admin_quotes():
    """Quote management page with comprehensive quote workflow"""
    try:
    except Exception as e:
        logging.error(f"Quotes page error: {e}")
        flash('Error loading quotes data', 'error')
        return redirect('/admin-home')

@app.route('/admin/checklists')
def admin_checklists():
    """Job checklists management page"""
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
    except Exception as e:
        logging.error(f"Checklists page error: {e}")
        flash('Error loading checklists page', 'error')
        return redirect('/admin-home')

@app.route('/admin/photos')
def admin_photos():
    """Photo management page"""
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
    except Exception as e:
        logging.error(f"Photos page error: {e}")
        flash('Error loading photos page', 'error')
        return redirect('/admin-home')

@app.route('/admin/analytics')
def admin_analytics():
    """Business analytics dashboard with authentic data"""
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
        try:
        except Exception as analytics_error:
            logging.error(f"Analytics error: {analytics_error}")
            # Provide basic analytics data structure
            analytics_data = {
                'revenue_metrics': {'total_revenue': 0, 'monthly_revenue': 0},
                'customer_insights': {'total_customers': 0, 'retention_rate': 0},
                'performance_alerts': [],
                'business_health_score': 0,
                'ml_insights': {'confidence_level': 'developing'},
                'system_status': 'limited'
            }

        return render_template('admin/sections/analytics_section.html', 
                             analytics=analytics_data)
    except Exception as e:
        logging.error(f"Analytics page error: {e}")
        flash('Analytics system temporarily unavailable', 'warning')
        return redirect('/admin-home')

@app.route('/admin/jobs/<job_id>/checklist')
def admin_job_checklist(job_id):
    """Job checklist management page"""
    try:
    except Exception as e:
        logging.error(f"Job checklist error: {e}")
        flash('Error loading job checklist', 'error')
        return redirect('/admin/jobs')

@app.route('/admin/sections/portal')
def admin_portal_management():
    """Portal management page for client and staff access"""
    try:
    except Exception as e:
        logging.error(f"Portal management page error: {e}")
        flash('Error loading portal management data', 'error')
        return redirect('/admin-home')

@app.route('/admin/sections/service-management')
def admin_service_management():
    """Service management page using new services table"""
    try:
    except Exception as e:
        logging.error(f"Service management error: {e}")
        flash('Error loading service management', 'error')
        return redirect('/admin-home')

@app.route('/admin/sections/notifications')
def admin_notifications():
    """Notifications management page"""
    try:
    except Exception as e:
        logging.error(f"Notifications error: {e}")
        flash('Error loading notifications', 'error')
        return redirect('/admin-home')

@app.route('/admin/data-management')
def admin_data_management():
    """Data management and CSV operations page"""
    try:
    except Exception as e:
        logging.error(f"Data management error: {e}")
        flash('Error loading data management', 'error')
        return redirect('/admin-home')

# Duplicate admin_notifications route removed to avoid conflicts

@app.route('/admin/settings')
def admin_settings():
    """Admin settings and configuration page"""
    # Check admin authentication
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
    except Exception as e:
        logging.error(f"Settings error: {e}")
        flash('Error loading settings', 'error')
        return redirect('/admin-home')

@app.route('/admin/backup')
def admin_backup():
    """Admin backup and data export page"""
    try:
    except Exception as e:
        logging.error(f"Backup error: {e}")
        flash('Error loading backup page', 'error')
        return redirect('/admin-home')

@app.route('/admin/email-management')
def admin_email_management():
    """Email management page"""
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
    except Exception as e:
        flash('Error loading email management page', 'error')
        return redirect('/admin-home')

# API endpoints for settings
@app.route('/api/admin/settings', methods=['POST'])
def api_save_admin_settings():
    """Save admin settings"""
    try:
