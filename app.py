import os
import logging
from flask import Flask, render_template, request, redirect, url_for, flash

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "template-secret-key-2025")

# Simple in-memory storage for demonstration
contacts = []
services = [
    {
        'name': 'Business Consulting',
        'description': 'Strategic business consulting services',
        'price': 'Starting at $200/hour'
    },
    {
        'name': 'Process Automation',
        'description': 'Streamline your business processes',
        'price': 'Custom pricing'
    },
    {
        'name': 'Team Management',
        'description': 'Efficient team management solutions',
        'price': 'Starting at $150/hour'
    }
]

# Routes
@app.route('/')
def home():
    """Home page"""
    return render_template('public/home_simple.html', services=services[:3])

@app.route('/about')
def about():
    """About page"""
    return render_template('public/about_us.html')

@app.route('/services')
def services_page():
    """Services page"""
    return render_template('public/services.html', services=services)

@app.route('/consultation', methods=['GET', 'POST'])
def consultation():
    """Consultation request page"""
    if request.method == 'POST':
        contact_data = {
            'name': request.form.get('name'),
            'email': request.form.get('email'),
            'phone': request.form.get('phone'),
            'service': request.form.get('service'),
            'message': request.form.get('message')
        }
        contacts.append(contact_data)
        flash('Thank you for your consultation request. We will contact you soon!', 'success')
        return redirect(url_for('consultation'))
    
    return render_template('public/consultation.html', services=services)

@app.route('/contact')
def contact():
    """Contact page - redirects to consultation"""
    return redirect(url_for('consultation'))

@app.route('/admin')
def admin():
    """Simple admin page"""
    return render_template('admin/core/login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard"""
    stats = {
        'total_contacts': len(contacts),
        'total_services': len(services),
        'recent_contacts': contacts[-5:] if contacts else []
    }
    return render_template('admin/dashboard/main.html', stats=stats)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)