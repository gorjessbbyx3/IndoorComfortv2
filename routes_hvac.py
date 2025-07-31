from flask import render_template, request, jsonify, redirect, url_for, flash
from services.hvac_ai_service import hvac_ai_service
import json
import logging
from datetime import datetime, timedelta

def register_hvac_routes(app):
    """Register all HVAC-specific routes"""
    
    # Main service pages
    @app.route('/air-conditioning')
    def air_conditioning():
        """Air Conditioning Services page"""
        services = [
            {
                'name': 'AC Installation',
                'description': 'Professional installation of new central air conditioning systems',
                'features': ['Energy-efficient systems', 'Proper sizing', 'Warranty included'],
                'price_range': '$3,500 - $8,500'
            },
            {
                'name': 'AC Repair',
                'description': 'Expert repair services for all AC brands and models',
                'features': ['Same-day service', 'Emergency repairs', 'Diagnostic testing'],
                'price_range': '$150 - $800'
            },
            {
                'name': 'AC Maintenance',
                'description': 'Preventive maintenance to keep your system running efficiently',
                'features': ['Seasonal tune-ups', 'Filter replacement', 'Performance optimization'],
                'price_range': '$99 - $299'
            }
        ]
        
        return render_template('air_conditioning.html', services=services)
    
    @app.route('/heating')
    def heating():
        """Heating Services page"""
        services = [
            {
                'name': 'Furnace Installation',
                'description': 'High-efficiency furnace installation and replacement',
                'features': ['Gas and electric options', 'Energy Star certified', 'Professional installation'],
                'price_range': '$2,800 - $7,500'
            },
            {
                'name': 'Heat Pump Services',
                'description': 'Heat pump installation, repair, and maintenance',
                'features': ['Dual heating/cooling', 'Energy efficient', 'Year-round comfort'],
                'price_range': '$4,000 - $12,000'
            },
            {
                'name': 'Heating Repair',
                'description': 'Emergency heating repairs and system diagnostics',
                'features': ['24/7 emergency service', 'All brands serviced', 'Fast response'],
                'price_range': '$125 - $600'
            }
        ]
        
        return render_template('heating.html', services=services)
    
    @app.route('/indoor-air-quality')
    def indoor_air_quality():
        """Indoor Air Quality Services page"""
        services = [
            {
                'name': 'Air Purification',
                'description': 'Whole-home air purification systems and UV lights',
                'features': ['HEPA filtration', 'UV sanitization', 'Allergen reduction'],
                'price_range': '$800 - $3,500'
            },
            {
                'name': 'Ductwork Services',
                'description': 'Duct cleaning, sealing, and replacement services',
                'features': ['Improved air flow', 'Energy savings', 'Better air quality'],
                'price_range': '$300 - $2,500'
            },
            {
                'name': 'Ventilation',
                'description': 'Proper ventilation solutions for healthy indoor air',
                'features': ['ERV/HRV systems', 'Exhaust fans', 'Fresh air intake'],
                'price_range': '$500 - $4,000'
            }
        ]
        
        return render_template('indoor_air_quality.html', services=services)
    
    @app.route('/emergency-hvac')
    def emergency_hvac():
        """Emergency HVAC Services page"""
        return render_template('emergency_hvac.html')
    
    @app.route('/commercial-hvac')
    def commercial_hvac():
        """Commercial HVAC Services page"""
        return render_template('commercial_hvac.html')
    
    @app.route('/financing')
    def financing():
        """Financing Options page with GreenSky integration"""
        return render_template('financing.html')
    
    @app.route('/service-areas')
    def service_areas():
        """Service Area Coverage page"""
        return render_template('service_areas.html')
    
    @app.route('/testimonials')
    def testimonials():
        """Customer Testimonials page"""
        return render_template('testimonials.html')
    
    @app.route('/warranties')
    def warranties():
        """Service Guarantees and Warranties page"""
        return render_template('warranties.html')
    
    # Interactive features
    @app.route('/schedule-appointment')
    def schedule_appointment():
        """Online Appointment Scheduling"""
        return render_template('schedule_appointment.html')
    
    @app.route('/maintenance-plans')
    def maintenance_plans():
        """Seasonal Maintenance Plans"""
        return render_template('maintenance_plans.html')
    
    @app.route('/energy-tips')
    def energy_tips():
        """Energy Efficiency Tips and Resources"""
        return render_template('energy_tips.html')
    
    @app.route('/about-us')
    def about_us():
        """About Us page with certifications and team"""
        return render_template('about_us.html')
    
    # API Routes for HVAC functionality
    @app.route('/api/generate-quote', methods=['POST'])
    def api_generate_quote():
        """Generate AI-powered HVAC quote"""
        try:
            data = request.get_json()
            
            # Extract property, system, and preferences data
            property_data = {
                'address': data.get('address'),
                'city': data.get('city'),
                'square_footage': data.get('square_footage'),
                'year_built': data.get('year_built'),
                'stories': data.get('stories'),
                'home_type': data.get('home_type'),
                'insulation': data.get('insulation'),
                'windows': data.get('windows'),
                'ceiling_height': data.get('ceiling_height'),
                'ductwork': data.get('ductwork')
            }
            
            system_data = {
                'service_type': data.get('service_type'),
                'current_system_type': data.get('current_system_type'),
                'system_age': data.get('system_age'),
                'brand': data.get('brand'),
                'issues': data.get('issues', []),
                'last_service': data.get('last_service'),
                'efficiency': data.get('efficiency')
            }
            
            preferences = {
                'budget_range': data.get('budget_range'),
                'timeline': data.get('timeline'),
                'energy_efficiency': data.get('energy_efficiency'),
                'financing': data.get('financing'),
                'brand_preference': data.get('brand_preference'),
                'special_requirements': data.get('special_requirements'),
                'customer_name': data.get('customer_name'),
                'phone': data.get('phone'),
                'email': data.get('email'),
                'preferred_contact': data.get('preferred_contact'),
                'best_time': data.get('best_time')
            }
            
            # Generate AI-powered quote
            quote_analysis = hvac_ai_service.analyze_hvac_quote_request(
                property_data, system_data, preferences
            )
            
            # Store quote for future reference
            quote_id = f"Q-{datetime.now().strftime('%Y%m%d')}-{datetime.now().strftime('%H%M%S')}"
            
            # Save quote data (in production, save to database)
            quote_data = {
                'quote_id': quote_id,
                'customer_data': preferences,
                'property_data': property_data,
                'system_data': system_data,
                'ai_analysis': quote_analysis,
                'created_at': datetime.now().isoformat(),
                'status': 'pending'
            }
            
            return jsonify({
                'success': True,
                'quote': quote_analysis,
                'quote_id': quote_id,
                'message': 'Quote generated successfully'
            })
            
        except Exception as e:
            logging.error(f"Quote generation error: {e}")
            return jsonify({
                'success': False,
                'error': 'Unable to generate quote at this time. Please contact us directly.',
                'message': 'Quote generation failed'
            }), 500
    
    @app.route('/api/schedule-appointment', methods=['POST'])
    def api_schedule_appointment():
        """Schedule HVAC service appointment"""
        try:
            data = request.get_json()
            
            appointment_data = {
                'customer_name': data.get('customer_name'),
                'phone': data.get('phone'),
                'email': data.get('email'),
                'service_type': data.get('service_type'),
                'preferred_date': data.get('preferred_date'),
                'preferred_time': data.get('preferred_time'),
                'address': data.get('address'),
                'city': data.get('city'),
                'urgency': data.get('urgency', 'normal'),
                'description': data.get('description'),
                'created_at': datetime.now().isoformat()
            }
            
            # Generate appointment ID
            appointment_id = f"APT-{datetime.now().strftime('%Y%m%d')}-{datetime.now().strftime('%H%M%S')}"
            appointment_data['appointment_id'] = appointment_id
            
            # In production, save to database and send notifications
            
            return jsonify({
                'success': True,
                'appointment_id': appointment_id,
                'message': 'Appointment scheduled successfully. We will contact you to confirm.'
            })
            
        except Exception as e:
            logging.error(f"Appointment scheduling error: {e}")
            return jsonify({
                'success': False,
                'error': 'Unable to schedule appointment. Please call us directly.',
                'message': 'Appointment scheduling failed'
            }), 500
    
    @app.route('/api/emergency-request', methods=['POST'])
    def api_emergency_request():
        """Handle emergency HVAC service requests"""
        try:
            data = request.get_json()
            
            emergency_data = {
                'customer_name': data.get('customer_name'),
                'phone': data.get('phone'),
                'address': data.get('address'),
                'city': data.get('city'),
                'emergency_type': data.get('emergency_type'),
                'description': data.get('description'),
                'severity': data.get('severity', 'high'),
                'created_at': datetime.now().isoformat(),
                'status': 'emergency'
            }
            
            # Generate emergency request ID
            emergency_id = f"EMG-{datetime.now().strftime('%Y%m%d')}-{datetime.now().strftime('%H%M%S')}"
            emergency_data['emergency_id'] = emergency_id
            
            # In production, trigger immediate notifications to on-call technicians
            
            return jsonify({
                'success': True,
                'emergency_id': emergency_id,
                'message': 'Emergency request received. A technician will contact you within 15 minutes.',
                'eta': '15-30 minutes for initial contact'
            })
            
        except Exception as e:
            logging.error(f"Emergency request error: {e}")
            return jsonify({
                'success': False,
                'error': 'Emergency request failed. Please call (256) 885-0430 immediately.',
                'message': 'Emergency request failed'
            }), 500
    
    @app.route('/api/service-area-check', methods=['POST'])
    def api_service_area_check():
        """Check if location is within service area"""
        try:
            data = request.get_json()
            address = data.get('address', '')
            city = data.get('city', '').lower()
            
            # Primary service areas
            primary_areas = ['huntsville', 'madison', 'decatur', 'athens', 'owens cross roads']
            
            # Check if in primary service area
            in_primary_area = any(area in city for area in primary_areas)
            
            if in_primary_area:
                response = {
                    'in_service_area': True,
                    'service_level': 'primary',
                    'response_time': 'Same day service available',
                    'additional_fees': False
                }
            else:
                # Check extended service area (within 30 miles)
                response = {
                    'in_service_area': True,
                    'service_level': 'extended',
                    'response_time': '24-48 hour response time',
                    'additional_fees': True,
                    'travel_fee': '$50-100 depending on distance'
                }
            
            return jsonify({
                'success': True,
                **response
            })
            
        except Exception as e:
            logging.error(f"Service area check error: {e}")
            return jsonify({
                'success': False,
                'error': 'Unable to verify service area. Please call for confirmation.'
            }), 500
    
    @app.route('/api/maintenance-reminder-signup', methods=['POST'])
    def api_maintenance_reminder_signup():
        """Sign up for seasonal maintenance reminders"""
        try:
            data = request.get_json()
            
            reminder_data = {
                'customer_name': data.get('customer_name'),
                'email': data.get('email'),
                'phone': data.get('phone'),
                'system_type': data.get('system_type'),
                'system_age': data.get('system_age'),
                'last_service_date': data.get('last_service_date'),
                'reminder_preferences': data.get('reminder_preferences', []),
                'created_at': datetime.now().isoformat()
            }
            
            return jsonify({
                'success': True,
                'message': 'Successfully signed up for maintenance reminders!'
            })
            
        except Exception as e:
            logging.error(f"Maintenance reminder signup error: {e}")
            return jsonify({
                'success': False,
                'error': 'Signup failed. Please try again.'
            }), 500
    
    @app.route('/api/customer-portal-login', methods=['POST'])
    def api_customer_portal_login():
        """Customer portal login endpoint"""
        try:
            data = request.get_json()
            email = data.get('email')
            reference_id = data.get('reference_id')
            
            # In production, validate against database
            # For now, return mock customer data
            customer_data = {
                'id': 'CUST001',
                'name': 'John Smith',
                'email': email,
                'phone': '(256) 555-0123',
                'address': '123 Main St, Huntsville, AL',
                'total_projects': 2,
                'total_quotes': 3,
                'years_customer': 2
            }
            
            return jsonify({
                'success': True,
                'customer': customer_data,
                'message': 'Login successful'
            })
            
        except Exception as e:
            logging.error(f"Customer portal login error: {e}")
            return jsonify({
                'success': False,
                'error': 'Login failed. Please check your credentials.'
            }), 500
    
    # Additional API endpoints for customer portal data
    @app.route('/api/customer-projects/<customer_id>')
    def api_customer_projects(customer_id):
        """Get customer's active projects"""
        try:
            # Mock data - in production, fetch from database
            projects = [
                {
                    'title': 'HVAC System Replacement',
                    'description': 'Complete system replacement with high-efficiency heat pump',
                    'status': 'In Progress',
                    'start_date': '2024-01-15',
                    'total_value': '$8,500',
                    'progress_percent': 75
                }
            ]
            
            return jsonify({
                'success': True,
                'projects': projects
            })
            
        except Exception as e:
            logging.error(f"Error loading customer projects: {e}")
            return jsonify({
                'success': False,
                'error': 'Unable to load projects'
            }), 500
    
    @app.route('/api/customer-quotes/<customer_id>')
    def api_customer_quotes(customer_id):
        """Get customer's quotes"""
        try:
            # Mock data - in production, fetch from database
            quotes = [
                {
                    'quote_id': 'Q-2024-001',
                    'service_description': 'AC Unit Replacement',
                    'total_amount': '$5,500',
                    'status': 'Pending',
                    'created_date': '2024-01-10'
                }
            ]
            
            return jsonify({
                'success': True,
                'quotes': quotes
            })
            
        except Exception as e:
            logging.error(f"Error loading customer quotes: {e}")
            return jsonify({
                'success': False,
                'error': 'Unable to load quotes'
            }), 500
    
    @app.route('/api/customer-service-history/<customer_id>')
    def api_customer_service_history(customer_id):
        """Get customer's service history"""
        try:
            # Mock data - in production, fetch from database
            services = [
                {
                    'service_type': 'AC Maintenance',
                    'description': 'Annual system tune-up and filter replacement',
                    'service_date': '2023-06-15',
                    'technician_name': 'Mike Johnson',
                    'total_cost': '$150',
                    'status': 'Completed',
                    'warranty_info': '90-day service warranty'
                }
            ]
            
            return jsonify({
                'success': True,
                'services': services
            })
            
        except Exception as e:
            logging.error(f"Error loading service history: {e}")
            return jsonify({
                'success': False,
                'error': 'Unable to load service history'
            }), 500
    
    @app.route('/api/customer-maintenance-reminders/<customer_id>')
    def api_customer_maintenance_reminders(customer_id):
        """Get customer's maintenance reminders"""
        try:
            # Mock data - in production, fetch from database
            reminders = [
                {
                    'id': 'REM001',
                    'service_type': 'Filter Replacement',
                    'description': 'Replace HVAC air filter',
                    'due_date': '2024-02-01',
                    'last_service': '2023-11-01',
                    'urgency': 'Medium',
                    'urgency_color': 'warning',
                    'priority_class': 'maintenance-upcoming'
                }
            ]
            
            return jsonify({
                'success': True,
                'reminders': reminders
            })
            
        except Exception as e:
            logging.error(f"Error loading maintenance reminders: {e}")
            return jsonify({
                'success': False,
                'error': 'Unable to load reminders'
            }), 500

    return app