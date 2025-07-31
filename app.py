import os
import logging
from flask import Flask, render_template, request, redirect, url_for, flash
from services.duckdb_service import DuckDBService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "template-secret-key-2025")

# Initialize DuckDB service (MotherDuck cloud storage)
db_service = DuckDBService()

# Initialize services data in database if not exists
def init_services_data():
    """Initialize services in database if not already present"""
    try:
        with db_service.get_connection() as conn:
            # Check if services exist
            result = conn.execute("SELECT COUNT(*) FROM services").fetchone()
            if result and result[0] == 0:
                # Insert default HVAC services
                services_data = [
                    ('Air Conditioning', 'Complete AC installation, repair and maintenance', 89.00, 500.00, 'HVAC', True),
                    ('Heating Systems', 'Heating installation and repair services', 100.00, 800.00, 'HVAC', True),
                    ('Indoor Air Quality', 'Improve your home air quality systems', 150.00, 600.00, 'HVAC', True)
                ]

                for i, (name, desc, price_min, price_max, category, active) in enumerate(services_data, 1):
                    conn.execute("""
                        INSERT INTO services (id, name, description, price_min, price_max, category, active)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (i, name, desc, price_min, price_max, category, active))

                logging.info("✓ Initialized HVAC services in database")
    except Exception as e:
        logging.error(f"Error initializing services: {e}")

# Initialize services data
init_services_data()

def get_services():
    """Get services from database"""
    try:
        with db_service.get_connection() as conn:
            result = conn.execute("""
                SELECT name, description, 
                       CASE 
                           WHEN price_min = price_max THEN CONCAT('$', CAST(price_min AS VARCHAR))
                           ELSE CONCAT('Starting at $', CAST(price_min AS VARCHAR), '/service')
                       END as price
                FROM services 
                WHERE active = TRUE 
                ORDER BY name
            """).fetchall()

            return [{'name': row[0], 'description': row[1], 'price': row[2]} for row in result]
    except Exception as e:
        logging.error(f"Error fetching services: {e}")
        # Fallback to default services
        return [
            {'name': 'Air Conditioning', 'description': 'Complete AC installation, repair and maintenance', 'price': 'Starting at $89/service'},
            {'name': 'Heating Systems', 'description': 'Heating installation and repair services', 'price': 'Custom pricing'},
            {'name': 'Indoor Air Quality', 'description': 'Improve your home air quality systems', 'price': 'Starting at $150/service'}
        ]

# Routes
@app.route('/')
def home():
    """Home page"""
    services = get_services()
    return render_template('public/home.html', services=services[:3])

@app.route('/about')
def about():
    """About page"""
    return render_template('public/about_us.html')

@app.route('/services')
def services_page():
    """Services page"""
    services = get_services()
    return render_template('public/services.html', services=services)

@app.route('/air-conditioning')
def air_conditioning():
    """Air conditioning services page"""
    services = get_services()
    return render_template('public/air_conditioning.html', services=services)

@app.route('/heating')
def heating():
    """Heating services page"""
    services = get_services()
    return render_template('public/heating_services.html', services=services)

@app.route('/indoor-air-quality')
def indoor_air_quality():
    """Indoor air quality page"""
    services = get_services()
    return render_template('public/indoor_air_quality.html', services=services)

@app.route('/consultation', methods=['GET', 'POST'])
def consultation():
    """Consultation request page"""
    if request.method == 'POST':
        try:
            with db_service.get_connection() as conn:
                # Get next ID for contact
                max_id_result = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM contacts").fetchone()
                next_id = max_id_result[0] if max_id_result else 1

                conn.execute("""
                    INSERT INTO contacts (id, name, email, phone, service, message)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    next_id,
                    request.form.get('name'),
                    request.form.get('email'),
                    request.form.get('phone'),
                    request.form.get('service'),
                    request.form.get('message')
                ))
            flash('Thank you for your consultation request. We will contact you soon!', 'success')
            logging.info(f"New consultation request from {request.form.get('name')}")
        except Exception as e:
            flash('Sorry, there was an error processing your request. Please try again.', 'error')
            logging.error(f"Error saving consultation: {e}")

        return redirect(url_for('consultation'))

    services = get_services()
    return render_template('public/consultation.html', services=services)

@app.route('/contact')
def contact():
    """Contact page - redirects to consultation"""
    return redirect(url_for('consultation'))

@app.route('/admin')
def admin():
    """Simple admin page"""
    return render_template('admin/core/login.html')

@app.route('/portal')
def client_portal_login():
    """Client portal login page"""
    return render_template('portal/client/login.html')

@app.route('/portal/set-timezone', methods=['POST'])
def set_user_timezone():
    """Set user timezone in session"""
    from flask import session, jsonify
    try:
        data = request.get_json()
        if data and 'timezone' in data:
            session['user_timezone'] = data['timezone']
            return jsonify({'status': 'success', 'timezone': data['timezone']})
        return jsonify({'status': 'error', 'message': 'Invalid timezone data'}), 400
    except Exception as e:
        logging.error(f"Error setting timezone: {e}")
        return jsonify({'status': 'error', 'message': 'Server error'}), 500

@app.route('/portal/dashboard')
def client_portal_dashboard():
    """Client portal dashboard"""
    from flask import session
    # This would normally check for authentication
    # For demo purposes, showing sample data
    from services.enhanced_client_portal_service import EnhancedClientPortalService

    portal_service = EnhancedClientPortalService()

    # Demo client data
    client_id = "CUST001"
    job_id = "1"

    # Get user timezone from session or default to UTC
    user_timezone = session.get('user_timezone', 'UTC')

    portal_data = portal_service.get_client_portal_data(client_id, job_id, user_timezone=user_timezone)

    return render_template('portal/client/dashboard.html', portal_data=portal_data, user_timezone=user_timezone)

@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard"""
    try:
        with db_service.get_connection() as conn:
            # Get contact statistics
            contacts_result = conn.execute("SELECT COUNT(*) FROM contacts").fetchone()
            services_result = conn.execute("SELECT COUNT(*) FROM services WHERE active = TRUE").fetchone()

            total_contacts = contacts_result[0] if contacts_result else 0
            total_services = services_result[0] if services_result else 0

            # Get recent contacts
            recent_contacts_data = conn.execute("""
                SELECT name, email, phone, service, message, created_at 
                FROM contacts 
                ORDER BY created_at DESC 
                LIMIT 5
            """).fetchall()

            recent_contacts = [
                {
                    'name': row[0],
                    'email': row[1], 
                    'phone': row[2],
                    'service': row[3],
                    'message': row[4],
                    'created_at': row[5]
                }
                for row in recent_contacts_data
            ]

        stats = {
            'total_contacts': total_contacts,
            'total_services': total_services,
            'recent_contacts': recent_contacts
        }
    except Exception as e:
        logging.error(f"Error loading dashboard stats: {e}")
        stats = {
            'total_contacts': 0,
            'total_services': 0,
            'recent_contacts': []
        }

    return render_template('admin/dashboard/main.html', stats=stats)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)