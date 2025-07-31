import os
import logging
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from services.upstash_vector_service import init_upstash_vector_service, get_upstash_vector_service
from services.enhanced_client_portal_service import EnhancedClientPortalService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "template-secret-key-2025")

# Global variables for services
db_service = None
portal_service = None

# Initialize services data in database if not exists
def init_services_data():
    """Initialize services in database if not already present"""
    try:
        if db_service is None:
            return
        with db_service.get_connection() as conn:
            with conn.cursor() as cursor:
                # Check if services exist
                cursor.execute("SELECT COUNT(*) FROM services")
                result = cursor.fetchone()
                if result and result[0] == 0:
                    # Insert default HVAC services
                    services_data = [
                        ('Air Conditioning', 'Complete AC installation, repair and maintenance', 89.00, 500.00, 'HVAC', True),
                        ('Heating Systems', 'Heating installation and repair services', 100.00, 800.00, 'HVAC', True),
                        ('Indoor Air Quality', 'Improve your home air quality systems', 150.00, 600.00, 'HVAC', True)
                    ]

                    for i, (name, desc, price_min, price_max, category, active) in enumerate(services_data, 1):
                        cursor.execute("""
                            INSERT INTO services (id, name, description, price_min, price_max, category, active)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """, (i, name, desc, price_min, price_max, category, active))

                    conn.commit()
                    logging.info("✓ Initialized HVAC services in database")
    except Exception as e:
        logging.error(f"Error initializing services: {e}")

# Initialize services data
init_services_data()

def get_services():
    """Get services from database"""
    try:
        if db_service:
            with db_service.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT name, description, 
                               CASE 
                                   WHEN price_min = price_max THEN CONCAT('$', CAST(price_min AS VARCHAR))
                                   ELSE CONCAT('Starting at $', CAST(price_min AS VARCHAR), '/service')
                               END as price
                        FROM services 
                        WHERE active = TRUE 
                        ORDER BY name
                    """)
                    result = cursor.fetchall()
                    return [{'name': row[0], 'description': row[1], 'price': row[2]} for row in result]
    except Exception as e:
        logging.error(f"Error fetching services: {e}")

    # Fallback to default services
    return [
        {'name': 'Air Conditioning', 'description': 'Complete AC installation, repair and maintenance', 'price': 'Starting at $89/service'},
        {'name': 'Heating Systems', 'description': 'Heating installation and repair services', 'price': 'Custom pricing'},
        {'name': 'Indoor Air Quality', 'description': 'Improve your home air quality systems', 'price': 'Starting at $150/service'}
    ]

# Initialize services
def init_services():
    """Initialize all application services"""
    try:
        # Initialize PostgreSQL service
        from services.postgresql_service import init_postgresql_service
        global db_service, portal_service
        db_service = init_postgresql_service()
        logging.info("✓ PostgreSQL service initialized")

        # Initialize Upstash Vector service
        vector_service = init_upstash_vector_service()
        logging.info("✓ Upstash Vector service initialized")

        # Initialize Enhanced Client Portal Service
        portal_service = EnhancedClientPortalService()
        logging.info("✓ Enhanced Client Portal service initialized")

        logging.info("✓ All services initialized successfully")
        return vector_service

    except Exception as e:
        logging.error(f"Error initializing services: {e}")
        return None

# Initialize vector database and services
vector_service = init_services()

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

@app.route('/team')
def team():
    """Meet our team page"""
    return render_template('public/team.html')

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

@app.route('/services/air-conditioning')
def air_conditioning_service():
    """Air conditioning service page"""
    services = get_services()
    return render_template('public/air_conditioning.html', services=services)

@app.route('/services/heating')
def heating_service():
    """Heating service page"""
    services = get_services()
    return render_template('public/heating_services.html', services=services)

@app.route('/services/air-quality')
def air_quality_service():
    """Air quality service page"""
    services = get_services()
    return render_template('public/indoor_air_quality.html', services=services)

@app.route('/services/commercial')
def commercial_service():
    """Commercial HVAC service page"""
    services = get_services()
    return render_template('public/commercial_hvac.html', services=services)

@app.route('/services/emergency')
def emergency_service():
    """Emergency HVAC service page"""
    services = get_services()
    return render_template('public/emergency_hvac.html', services=services)

@app.route('/reviews')
def reviews():
    """Reviews page"""
    return render_template('public/testimonials.html')

@app.route('/financing')
def financing():
    """Financing page"""
    return render_template('public/financing.html')

@app.route('/consultation', methods=['GET', 'POST'])
def consultation():
    """Consultation request page"""
    if request.method == 'POST':
        try:
            name = request.form.get('name')
            email = request.form.get('email')
            phone = request.form.get('phone')
            service = request.form.get('service')
            budget_range = request.form.get('budget_range')
            message = request.form.get('message')

            # Save to vector database
            if vector_service and name and email and phone:
                success = vector_service.insert_contact(
                    name=name,
                    email=email,
                    phone=phone,
                    message=f"Service: {service or 'Not specified'}\nBudget: {budget_range or 'Not specified'}\nMessage: {message or 'No message'}"
                )

            flash('Thank you for your consultation request. We will contact you soon!', 'success')
            logging.info(f"New consultation request from {request.form.get('name')}")
        except Exception as e:
            flash('Sorry, there was an error processing your request. Please try again.', 'error')
            logging.error(f"Error saving consultation: {e}")

        return redirect(url_for('consultation'))

    services = get_services()
    return render_template('public/consultation.html', services=services)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact form page with database integration"""
    if request.method == 'POST':
        try:
            # Get form data
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            phone = request.form.get('phone', '').strip()
            service = request.form.get('service', '').strip()
            budget_range = request.form.get('budget_range', '').strip()
            urgency = request.form.get('urgency', '').strip()
            address = request.form.get('address', '').strip()
            message = request.form.get('message', '').strip()

            # Validate required fields
            if not all([name, email, phone, message]):
                flash('Please fill in all required fields.', 'error')
                return redirect(url_for('contact'))

            # Create comprehensive message for storage
            full_message = f"""
HVAC Service Request

Customer Details:
- Name: {name}
- Email: {email}
- Phone: {phone}
- Address: {address if address else 'Not provided'}

Service Information:
- Service Needed: {service if service else 'General inquiry'}
- Budget Range: {budget_range if budget_range else 'Not specified'}
- Urgency: {urgency if urgency else 'Normal'}

Message:
{message}
            """.strip()

            # Save to PostgreSQL database
            if db_service:
                try:
                    with db_service.get_connection() as conn:
                        with conn.cursor() as cursor:
                            cursor.execute("""
                                INSERT INTO contact_messages 
                                (name, email, phone, message, source, status, response_sent, follow_up_date)
                                VALUES (%s, %s, %s, %s, %s, %s, %s, CURRENT_DATE + INTERVAL '1 day')
                                RETURNING id
                            """, (name, email, phone, full_message, 'contact_form', 'new', False))
                            contact_id = cursor.fetchone()[0]
                            conn.commit()
                            logging.info(f"Contact message saved with ID: {contact_id}")
                except Exception as db_error:
                    logging.error(f"Database error saving contact: {db_error}")

            # Also save to vector database for AI search
            if vector_service:
                vector_service.insert_contact(
                    name=name,
                    email=email,
                    phone=phone,
                    message=full_message
                )

            flash('Thank you for contacting Indoor Comfort Systems! We will respond within 24 hours.', 'success')
            logging.info(f"New contact form submission from {name} - {service}")

        except Exception as e:
            flash('Sorry, there was an error processing your request. Please call us directly at (256) 885-0430.', 'error')
            logging.error(f"Error processing contact form: {e}")

        return redirect(url_for('contact'))

    # GET request - show contact form
    return render_template('public/contact.html')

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

@app.route('/quote')
def quote_request():
    """Quote request page"""
    services = get_services()
    return render_template('public/quote_request.html', services=services)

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

    portal_data = portal_service.get_client_portal_data(client_id, job_id)

    return render_template('portal/client/dashboard.html', portal_data=portal_data, user_timezone=user_timezone)

@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard with enhanced features"""
    try:
        contacts = []
        if vector_service:
            contacts = vector_service.get_contacts()

        # Enhanced dashboard stats
        total_contacts = len(contacts)
        recent_contacts = len([c for c in contacts if 'created_at' in c])

        # Calculate conversion metrics
        services_requested = {}
        for contact in contacts:
            service = contact.get('service', 'General Inquiry')
            services_requested[service] = services_requested.get(service, 0) + 1

        stats = {
            'total_contacts': total_contacts,
            'recent_contacts': recent_contacts,
            'services_requested': services_requested
        }

        return render_template('admin/dashboard/main.html', stats=stats)
    except Exception as e:
        logging.error(f"Error loading dashboard stats: {e}")
        return render_template('admin/dashboard/main.html', stats={})

# Import and register image scraper service
from services.image_scraper_service import ImageScraperService

# Image scraper routes
@app.route('/admin/image-scraper')
def image_scraper_dashboard():
    """Image scraper dashboard for admins"""
    try:
        scraper = ImageScraperService()
        existing_images = scraper.get_scraped_images_inventory()
        
        return render_template('admin/image_scraper.html', 
                             existing_images=existing_images,
                             total_images=len(existing_images))
    except Exception as e:
        logging.error(f"Error loading scraper dashboard: {str(e)}")
        flash('Error loading image scraper dashboard', 'error')
        return redirect(url_for('admin_dashboard'))

@app.route('/api/scrape-images', methods=['POST'])
def scrape_images():
    """API endpoint to trigger image scraping"""
    try:
        data = request.get_json() or {}
        scrape_type = data.get('type', 'all')  # 'all', 'hero', 'service'
        
        scraper = ImageScraperService()
        
        scraped_images = []
        
        if scrape_type == 'all':
            scraped_images = scraper.scrape_website_images()
        elif scrape_type == 'hero':
            scraped_images = scraper.get_hero_images()
        elif scrape_type == 'service':
            scraped_images = scraper.get_service_images()
        else:
            return jsonify({
                'success': False,
                'error': 'Invalid scrape type. Use: all, hero, or service'
            }), 400
            
        return jsonify({
            'success': True,
            'scraped_count': len(scraped_images),
            'images': scraped_images,
            'message': f'Successfully scraped {len(scraped_images)} images from IndoorComfortHSV.com'
        })
        
    except Exception as e:
        logging.error(f"Error scraping images: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/scraped-images')
def get_scraped_images():
    """Get list of all scraped images"""
    try:
        scraper = ImageScraperService()
        images = scraper.get_scraped_images_inventory()
        
        return jsonify({
            'success': True,
            'images': images,
            'total': len(images)
        })
        
    except Exception as e:
        logging.error(f"Error getting scraped images: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# Register blueprints
from routes_portal import portal_bp
from routes_admin import admin_bp

app.register_blueprint(portal_bp)
app.register_blueprint(admin_bp, url_prefix='/admin')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)