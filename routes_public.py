"""
Public-facing routes for Business Management Platform
Uses DuckDB instead of PostgreSQL - No database seeding
"""

import os
import json
import logging
from datetime import datetime
from flask import render_template, request, redirect, jsonify
from config.app import app
from services.duckdb_service import get_duckdb_service

logger = logging.getLogger(__name__)

@app.route('/')
def public_home():
    """Home page - clean template without database seeding"""
    # Get services from DuckDB if available
    db_service = get_duckdb_service()
    featured_services = db_service.get_services()[:6] if db_service else []
    
    return render_template('public/home.html', 
                         featured_services=featured_services)

@app.route('/about')
def public_about():
    """About page"""
    return render_template('public/about.html')

@app.route('/services')
def public_services():
    """Services page - clean template without seeded data"""
    # Get services from DuckDB
    db_service = get_duckdb_service()
    services = db_service.get_services() if db_service else []
    
    # Basic services structure for template
    services_by_category = {
        'General Services': [
            {'name': 'Consultation', 'price_min': 0, 'price_max': 0, 'description': 'Initial consultation'},
            {'name': 'Assessment', 'price_min': 100, 'price_max': 200, 'description': 'Service assessment'}
        ]
    }
    
    return render_template('public/services.html', 
                         services_by_category=services_by_category)

@app.route('/contact')
def public_contact():
    """Contact page"""
    return render_template('public/contact.html')

@app.route('/pricing')
def public_pricing():
    """Pricing page"""
    return render_template('public/pricing.html')

@app.route('/specials-financing')
def specials_financing():
    """Specials & Financing page"""
    return render_template('specials_financing.html')

@app.route('/contact', methods=['POST'])
def contact_submit():
    """Handle contact form submission"""
    try:
        # Get form data
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        message = request.form.get('message', '').strip()

        # Validate required fields
        if not all([name, email, message]):
            return jsonify({'success': False, 'error': 'Please fill in all required fields.'}), 400

        # Save to DuckDB
        db_service = get_duckdb_service()
        if db_service:
            success = db_service.insert_contact(name, email, phone, message)
            if success:
                return redirect(f'/form-confirmation?type=contact&ref=CON-{datetime.now().strftime("%Y%m%d")}')

        return jsonify({'success': False, 'error': 'Database error. Please try again.'}), 500

    except Exception as e:
        logger.error(f"Contact submission error: {str(e)}")
        return jsonify({'success': False, 'error': 'Internal server error. Please try again.'}), 500

@app.route('/consultation')
def consultation():
    """Consultation booking page - clean template"""
    # Basic services structure for template
    services_by_category = {
        'General Services': [
            {'name': 'Consultation', 'price_min': 0, 'price_max': 0},
            {'name': 'Assessment', 'price_min': 100, 'price_max': 200}
        ]
    }
    
    return render_template('public/consultation.html', 
                         services_by_category=services_by_category)

@app.route('/consultation', methods=['POST'])
def consultation_submit():
    """Handle consultation form submission"""
    try:
        # Get form data
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        message = request.form.get('message', '').strip()

        # Validate required fields
        if not all([name, email]):
            return jsonify({'success': False, 'error': 'Please fill in all required fields.'}), 400

        # Save to DuckDB
        db_service = get_duckdb_service()
        if db_service:
            success = db_service.insert_contact(name, email, phone, message)
            if success:
                return redirect(f'/form-confirmation?type=consultation&ref=CON-{datetime.now().strftime("%Y%m%d")}')

        return jsonify({'success': False, 'error': 'Database error. Please try again.'}), 500

    except Exception as e:
        logger.error(f"Consultation submission error: {str(e)}")
        return jsonify({'success': False, 'error': 'Internal server error. Please try again.'}), 500

@app.route('/resources')
def spankks_skool():
    """Resources page - clean template for customization"""
    return render_template('public/spankks_skool.html', 
                         courses_by_category={},
                         courses=[],
                         total_rewards=0,
                         total_lessons=0)

@app.route('/form-confirmation')
def form_confirmation():
    """Form confirmation page"""
    form_type = request.args.get('type', 'inquiry')
    reference_number = request.args.get('ref', None)
    return render_template('public/form_confirmation.html', 
                         form_type=form_type,
                         reference_number=reference_number)

# Client portal route (simplified)
@app.route('/client-portal')
def client_portal_login():
    """Client portal login page"""
    return render_template('client_portal/login.html')

print("✓ Public routes loaded successfully (DuckDB)")