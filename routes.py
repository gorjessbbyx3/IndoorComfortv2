import os
import json
import logging
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, make_response, send_file, abort
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
import uuid
import pytz
from utils import phone_formatter

# Import fallback services and models
# Import models
try:
    from models.models import HandymanStorage as ModelsHandymanStorage, Contact as ModelsContact, Job, Quote, Invoice
    HandymanStorage = ModelsHandymanStorage
    Contact = ModelsContact
except ImportError:
    # Create fallback classes if models not available
    class HandymanStorage:
        def __init__(self):
            pass
    class Contact:
        def __init__(self, **kwargs):
            pass

# Initialize database service for authentic data only
try:
    from services.database_service import database_service
    logging.info("Database service initialized")
except ImportError:
    database_service = None
    logging.warning("Database service not available")

logging.info("All services initialized successfully")

# App is imported directly from config.app at module level

# Additional storage for appointments and staff
appointments = []
staff_members = []
staff_logins = []

# Staff class
class Staff:
    def __init__(self, name, email, phone=None, role=None, hire_date=None, active=True):
        self.id = len(staff_members) + 1
        self.name = name
        self.email = email
        self.phone = phone
        self.role = role or 'Technician'
        self.hire_date = hire_date or datetime.now().strftime('%Y-%m-%d')
        self.active = active

# Staff login class
class StaffLogin:
    def __init__(self, staff_id, username, password):
        self.id = len(staff_logins) + 1
        self.staff_id = staff_id
        self.username = username
        self.password = password
        self.role = 'staff'
        self.created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

# Admin credentials
ADMIN_USERNAME = "Admin123"
ADMIN_PASSWORD = "Password3211"

# Helper function for Hawaii timezone
def get_hawaii_time():
    """Get current time in Hawaii timezone"""
    hawaii_tz = pytz.timezone('Pacific/Honolulu')
    utc_now = datetime.utcnow().replace(tzinfo=pytz.UTC)
    return utc_now.astimezone(hawaii_tz)

# Import app here to register routes
from config.app import app

@app.route('/admin-home')
def admin_home_redirect():
    """Admin homepage - comprehensive dashboard"""
    if not session.get('admin_logged_in'):
        flash('Please log in to access the admin portal.', 'warning')
        return redirect('/admin/login')

    try:
        # Get dashboard stats
        dashboard_stats = get_dashboard_stats()
        return render_template('admin/dashboard/main.html', stats=dashboard_stats)
    except Exception as e:
        logging.error(f"Admin dashboard error: {e}")
        return render_template('admin/dashboard/main.html', stats={})

def get_dashboard_stats():
    """Get comprehensive dashboard statistics from DuckDB"""
    # Initialize variables to avoid undefined variable errors
    stats = {
        'overview': {
            'total_revenue': 0,
            'active_jobs': 0,
            'pending_quotes': 0,
            'overdue_invoices': 0
        },
        'recent_activity': [],
        'upcoming_jobs': [],
        'kpis': {
            'conversion_rate': 0,
            'avg_job_value': 0,
            'customer_satisfaction': 0,
            'staff_utilization': 0
        },
        'quick_actions': [
            {'title': 'Generate Quote', 'url': '/generate-quote', 'icon': 'fas fa-file-invoice'},
            {'title': 'View Calendar', 'url': '/admin/calendar', 'icon': 'fas fa-calendar-plus'},
            {'title': 'Customer CRM', 'url': '/admin/crm', 'icon': 'fas fa-user-plus'},
            {'title': 'Staff Management', 'url': '/admin/staff', 'icon': 'fas fa-users'},
            {'title': 'Financial Reports', 'url': '/admin/financial', 'icon': 'fas fa-chart-line'},
            {'title': 'Job Tracking', 'url': '/admin/jobs', 'icon': 'fas fa-tasks'},
            {'title': 'Inventory', 'url': '/admin/inventory', 'icon': 'fas fa-boxes'},
            {'title': 'Analytics', 'url': '/admin/analytics', 'icon': 'fas fa-analytics'}
        ]
    }
    
    use_database = True  # Initialize use_database variable
    storage_service = None  # Initialize storage_service variable
    
    try:
        from services.duckdb_service import get_duckdb_service
        db_service = get_duckdb_service()
        
        if db_service:
            with db_service.get_connection() as conn:
                # Get authentic data from DuckDB database
                try:
                    result = conn.execute("SELECT COUNT(*) as count FROM contacts").fetchone()
                    total_clients = result[0] if result else 0
                except:
                    total_clients = 0
                    
                try:
                    result = conn.execute("SELECT COUNT(*) as count FROM quotes").fetchone()
                    total_quotes = result[0] if result else 0
                except:
                    total_quotes = 0
                    
                try:
                    result = conn.execute("SELECT COALESCE(SUM(total_amount), 0) as revenue FROM invoices WHERE status = 'paid'").fetchone()
                    total_revenue = float(result[0]) if result and result[0] else 0.0
                except:
                    total_revenue = 0.0
                    
                try:
                    result = conn.execute("SELECT COUNT(*) as count FROM jobs WHERE status IN ('scheduled', 'in_progress')").fetchone()
                    active_jobs = result[0] if result else 0
                except:
                    active_jobs = 0
                    
                try:
                    result = conn.execute("SELECT COUNT(*) as count FROM quotes WHERE status = 'pending'").fetchone()
                    pending_quotes = result[0] if result else 0
                except:
                    pending_quotes = 0
                    
                try:
                    result = conn.execute("SELECT COUNT(*) as count FROM invoices WHERE status = 'overdue'").fetchone()
                    overdue_invoices = result[0] if result else 0
                except:
                    overdue_invoices = 0
                    
                # Get upcoming jobs
                try:
                    upcoming_jobs_result = conn.execute("SELECT * FROM jobs WHERE status = 'scheduled' ORDER BY created_at DESC LIMIT 5").fetchall()
                    upcoming_jobs = [dict(zip([desc[0] for desc in conn.description], row)) for row in upcoming_jobs_result if conn.description]
                except:
                    upcoming_jobs = []
                    
                # Update stats with DuckDB data
                stats['overview'].update({
                    'total_revenue': total_revenue,
                    'active_jobs': active_jobs,
                    'pending_quotes': pending_quotes,
                    'overdue_invoices': overdue_invoices
                })
                stats['upcoming_jobs'] = upcoming_jobs

        # Initialize storage service for fallback
        try:
            from services.storage_service import storage_service
        except ImportError:
            storage_service = None
            logging.warning("Storage service not available")

        # Skip PostgreSQL section since this is a DuckDB-based application
        # DuckDB data has already been loaded above
        
    except Exception as e:
        logging.error(f"Error getting dashboard stats: {e}")
        use_database = False
        
    # Fallback to JSON only if database fails
    if not use_database and storage_service:
        try:
            invoices = storage_service.load_data('invoices.json') or []
            quotes = storage_service.load_data('quotes.json') or []
            jobs = storage_service.load_data('jobs.json') or []
            contacts = storage_service.get_all_contacts() or []

            paid_invoices = [i for i in invoices if i.get('status') == 'paid']
            stats['overview']['total_revenue'] = sum(float(i.get('total_amount', 0)) for i in paid_invoices)
            stats['overview']['active_jobs'] = len([j for j in jobs if j.get('status') in ['scheduled', 'in_progress']])
            stats['overview']['pending_quotes'] = len([q for q in quotes if q.get('status') == 'pending'])
            stats['overview']['overdue_invoices'] = len([i for i in invoices if i.get('status') == 'overdue'])

            # Recent activity from JSON data
            recent_activity = []

            # Add recent quotes
            recent_quotes = sorted([q for q in quotes if q.get('created_date')], 
                                 key=lambda x: x.get('created_date', ''), reverse=True)[:3]
            for quote in recent_quotes:
                recent_activity.append({
                    'action': f"Quote {quote.get('quote_id', 'Unknown')} generated for {quote.get('client_name', 'Client')}",
                    'time': 'Recently',
                    'type': 'quote'
                })

            # Add recent payments
            recent_payments = sorted([i for i in paid_invoices if i.get('payment_date')], 
                                   key=lambda x: x.get('payment_date', ''), reverse=True)[:2]
            for payment in recent_payments:
                recent_activity.append({
                    'action': f"Payment received ${payment.get('total_amount', 0)} - {payment.get('invoice_id', 'Unknown')}",
                    'time': 'Recently',
                    'type': 'payment'
                })

            stats['recent_activity'] = recent_activity[:5]
        except Exception as e:
            logging.error(f"Error loading JSON fallback data: {e}")
    
    return stats

# Legacy admin routes - public routes handled by routes_public.py

@app.route('/admin')
def admin_redirect():
    """Redirect to admin login"""
    return redirect('/admin-home')

@app.route('/staff-portal')
def staff_portal_redirect():
    """Staff portal login page"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>SPANKKS Construction - Staff Portal</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light">
        <div class="container mt-5">
            <div class="row justify-content-center">
                <div class="col-md-6">
                    <div class="card">
                        <div class="card-header bg-success text-white">
                            <h4 class="mb-0">SPANKKS Construction Staff Portal</h4>
                        </div>
                        <div class="card-body">
                            <p>Welcome to the SPANKKS Construction staff portal.</p>
                            <div class="d-grid gap-2">
                                <a href="/" class="btn btn-secondary">Return to Website</a>
                                <a href="/consultation" class="btn btn-success">View Jobs</a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    '''

@app.route('/test-email-interface')
def test_email_interface():
    """Email testing interface for SPANK Buck rewards"""
    return render_template('test_email.html')

@app.route('/admin-consultation', methods=['GET', 'POST'])
def admin_consultation():
    """Consultation booking page - redirects to public consultation"""
    return redirect('/consultation')

# Portal Routes
@app.route('/portal/<client_id>')
def client_portal_dashboard(client_id):
    """Client portal dashboard with read-only access"""
    # Show simple portal interface for any client ID
    return render_template('portal/simple_client.html', client_id=client_id)

@app.route('/jobsite/<job_id>')
def staff_job_portal(job_id):
    """Staff job portal with full write access"""
    # Show simple staff portal interface for any job ID
    return render_template('portal/simple_staff.html', job_id=job_id)

# Admin Authentication Routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login with hardcoded credentials for demo"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Demo admin credentials
        valid_credentials = {
            'spankysadmin808': 'Money$$',
            'admin': 'Money$$',
            'robert': 'spankks123',
            'maria': 'spankks123'
        }

        if username in valid_credentials and valid_credentials[username] == password:
            session['admin_logged_in'] = True
            session['admin_username'] = username
            session['admin_login_time'] = datetime.now().isoformat()

            flash('Login successful!', 'success')
            return redirect('/admin-home')
        else:
            flash('Invalid username or password. Try: spankysadmin808 / Money$$', 'error')

    return render_template('admin/core/login.html')

@app.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect('/admin/login')

@app.route('/client-portal')
def client_portal():
    """Client portal landing page"""
    return render_template('portal/client_portal_landing.html')