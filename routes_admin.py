"""
Admin routes for SPANKKS Construction - Clean version
"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, session
from datetime import datetime
import logging

# Create admin blueprint
admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin/inbox')
def admin_inbox():
    """Inbox page for notifications"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/inbox.html')

@admin_bp.route('/admin/crm')
def admin_crm():
    """Customer CRM page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/crm.html')

@admin_bp.route('/admin/jobs')
def admin_jobs():
    """Job management page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/jobs.html')

@admin_bp.route('/admin/financial')
def admin_financial():
    """Financial reports page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/financial.html')

@admin_bp.route('/admin/analytics')
def admin_analytics():
    """Analytics dashboard"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/analytics.html')

@admin_bp.route('/admin/quotes')
def admin_quotes():
    """Quote management page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/quotes.html')

@admin_bp.route('/admin/settings')
def admin_settings():
    """Admin settings page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/settings.html')

@admin_bp.route('/sections/<section_name>')
def admin_section(section_name):
    """Admin section pages"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    
    # Map section names to templates
    section_templates = {
        'quote-builder': 'admin/sections/quote_builder_section.html',
        'crm': 'admin/sections/crm_section.html',
        'calendar': 'admin/sections/calendar_section.html',
        'jobs': 'admin/sections/jobs_section.html',
        'financial': 'admin/sections/financial_section.html',
        'analytics': 'admin/sections/analytics_section.html',
        'quotes': 'admin/sections/quotes_section.html',
        'invoices': 'admin/sections/invoices_section.html',
        'staff': 'admin/sections/staff_management_section.html',
        'inventory': 'admin/sections/inventory_section.html',
        'photos': 'admin/sections/photos_section.html',
        'checklists': 'admin/sections/checklists_section.html',
        'performance': 'admin/sections/performance_section.html',
        'csv-management': 'admin/sections/csv_management_section.html',
        'portal': 'admin/sections/portal_section.html',
        'service_management': 'admin/sections/service_management_section.html',
        'notifications': 'admin/sections/notifications_section.html',
        'backup': 'admin/sections/backup_section.html',
        'settings': 'admin/sections/settings_section.html'
    }
    
    template = section_templates.get(section_name)
    if template:
        return render_template(template)
    else:
        return redirect('/admin-home')

# Register blueprint with app
def register_admin_routes(app):
    app.register_blueprint(admin_bp)