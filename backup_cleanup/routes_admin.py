"""
The staff management section was pulling data from the incorrect API endpoint, this has been fixed by adding the correct endpoint in this commit.
"""
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash, session
from datetime import datetime
import logging

# Create admin blueprint
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/inbox')
def admin_inbox():
    """Inbox page for notifications"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/inbox_clean.html')

@admin_bp.route('/staff')
def admin_staff():
    """Staff management page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/sections/staff_management_section.html')

@admin_bp.route('/calendar')
def admin_calendar():
    """Calendar management page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/sections/calendar_section.html')

@admin_bp.route('/crm')
def admin_crm():
    """CRM management page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/sections/crm_section.html')

@admin_bp.route('/jobs')
def admin_jobs():
    """Jobs management page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    
    try:
        from services.storage_service import StorageService
        storage_service = StorageService()
        jobs = storage_service.load_data('jobs.json')
        if jobs is None:
            jobs = []
        return render_template('admin/sections/jobs_section.html', jobs=jobs)
    except Exception as e:
        logging.error(f"Error loading jobs: {e}")
        return render_template('admin/sections/jobs_section.html', jobs=[])

@admin_bp.route('/financial')
def admin_financial():
    """Financial management page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/sections/financial_section.html')

@admin_bp.route('/analytics')
def admin_analytics():
    """Analytics page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/sections/analytics_section.html')

@admin_bp.route('/inventory')
def admin_inventory():
    """Inventory management page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/sections/inventory_section.html')

@admin_bp.route('/invoices')
def admin_invoices():
    """Invoices management page"""
    if not session.get('admin_logged_in'):
        return redirect('/admin/login')
    return render_template('admin/sections/invoices_section.html')

@admin_bp.route('/api/admin/staff')
def api_admin_staff():
    """API endpoint for staff data"""
    try:
        from services.enhanced_staff_service import EnhancedStaffService
        from services.storage_service import StorageService

        storage_service = StorageService()
        staff_service = EnhancedStaffService(storage_service)
        staff_data = staff_service.get_all_staff()

        return jsonify({
            'success': True,
            'staff': staff_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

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
        # Handle special cases that need data
        if section_name == 'jobs':
            try:
                from services.storage_service import StorageService
                storage_service = StorageService()
                jobs = storage_service.load_data('jobs.json')
                if jobs is None:
                    jobs = []
                return render_template(template, jobs=jobs)
            except Exception as e:
                logging.error(f"Error loading jobs: {e}")
                return render_template(template, jobs=[])
        elif section_name == 'inventory':
            try:
                from services.storage_service import StorageService
                storage = StorageService()
                inventory = storage.load_data('inventory.json')
                if inventory is None:
                    inventory = []
                return render_template(template, inventory=inventory)
            except Exception as e:
                logging.error(f"Error loading inventory: {e}")
                return render_template(template, inventory=[])
        elif section_name == 'staff':
            try:
                from services.enhanced_staff_service import EnhancedStaffService
                from services.storage_service import StorageService
                storage_service = StorageService()
                staff_service = EnhancedStaffService(storage_service)
                staff_data = staff_service.get_all_staff()
                return render_template(template, staff=staff_data)
            except Exception as e:
                logging.error(f"Error loading staff: {e}")
                return render_template(template, staff=[])
        elif section_name in ['invoices']:
            try:
                from services.storage_service import StorageService
                storage = StorageService()
                invoices = storage.load_data('invoices.json') or []
                return render_template(template, invoices=invoices)
            except Exception as e:
                logging.error(f"Error loading {section_name}: {e}")
                return render_template(template, invoices=[])
        elif section_name in ['quotes']:
            try:
                from services.storage_service import StorageService
                storage = StorageService()
                quotes = storage.load_data('quotes.json') or []
                return render_template(template, quotes=quotes)
            except Exception as e:
                logging.error(f"Error loading {section_name}: {e}")
                return render_template(template, quotes=[])
        else:
            return render_template(template)
    else:
        return redirect('/admin-home')

# Register blueprint with app
def register_admin_routes(app):
    app.register_blueprint(admin_bp)