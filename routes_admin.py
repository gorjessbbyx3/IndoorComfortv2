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

# Register blueprint with app
def register_admin_routes(app):
    app.register_blueprint(admin_bp)