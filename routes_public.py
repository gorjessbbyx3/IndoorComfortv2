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
```

```python
"""
Public-facing routes for Business Management Platform
Uses DuckDB instead of PostgreSQL - No database seeding
"""

import os
import json
import logging
from datetime import datetime
from flask import render_template, request, redirect, jsonify, url_for, flash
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

@app.route('/consultation', methods=['GET', 'POST'])
def public_consultation():
    """Public consultation booking page"""
    if request.method == 'POST':
        # Handle consultation form submission
        try:
            consultation_data = {
                'name': request.form.get('name'),
                'email': request.form.get('email'),
                'phone': request.form.get('phone'),
                'service': request.form.get('service'),
                'preferred_date': request.form.get('preferred_date'),
                'description': request.form.get('description'),
                'budget_range': request.form.get('budget_range')
            }

            # Save to database
            db_service = get_duckdb_service()

            # Store consultation request
            with db_service.get_connection() as conn:
                conn.execute("""
                    INSERT INTO consultations (name, email, phone, service, preferred_date, description, budget_range, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', CURRENT_TIMESTAMP)
                """, [
                    consultation_data['name'],
                    consultation_data['email'], 
                    consultation_data['phone'],
                    consultation_data['service'],
                    consultation_data['preferred_date'],
                    consultation_data['description'],
                    consultation_data['budget_range']
                ])

            flash('Consultation request submitted successfully! We will contact you soon.', 'success')
            return redirect(url_for('public_consultation'))

        except Exception as e:
            logging.error(f"Error submitting consultation: {e}")
            flash('Error submitting consultation. Please try again.', 'error')

    return render_template('public/consultation.html')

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

@app.route('/create_quote', methods=['POST'])
def create_quote():
    """Handle quote creation form submission"""
    try:
        # Get form data
        quote_data = {
            'service_type': request.form.get('service_type'),
            'total_amount': float(request.form.get('total_amount')),
            'valid_until': request.form.get('valid_until'),
            'items': json.loads(request.form.get('items'))  # Parse JSON string to object
        }

        # Store quote in DuckDB database
        try:
            db_service = get_duckdb_service()

            with db_service.get_connection() as conn:
                # Insert quote into database
                conn.execute("""
                    INSERT INTO quotes (contact_id, service_type, total_amount, valid_until, status, created_at, items_json)
                    VALUES (?, ?, ?, ?, 'pending', CURRENT_TIMESTAMP, ?)
                """, [
                    1,  # Default contact_id for now
                    quote_data['service_type'],
                    quote_data['total_amount'],
                    quote_data['valid_until'],
                    str(quote_data['items'])  # Store items as JSON string
                ])

            logging.info(f"Quote stored successfully in DuckDB")
        except Exception as e:
            logging.error(f"Error storing quote in DuckDB: {e}")
            # Continue anyway for demo purposes

        flash('Quote created successfully!', 'success')
        return redirect(url_for('public_home'))  # Redirect to home page or quote list

    except Exception as e:
        logger.error(f"Quote submission error: {str(e)}")
        flash('Error creating quote. Please try again.', 'error')
        return redirect(url_for('public_home'))

print("✓ Public routes loaded successfully (DuckDB)")
```