from flask import render_template, request, jsonify, redirect, url_for
import logging
from services.hvac_ai_service import HVACAnalysisService

def register_hvac_routes(app):
    
    @app.route('/air-conditioning')
    def air_conditioning_services():
        """Air conditioning services page"""
        services = [
            {
                'name': 'AC Installation & Replacement',
                'description': 'Professional central air conditioning installation and system replacement with energy-efficient units.',
                'features': [
                    'Energy-efficient system selection',
                    'Professional installation',
                    'Warranty protection',
                    'Post-installation support'
                ],
                'price_range': '$3,000 - $8,000'
            },
            {
                'name': 'Emergency AC Repair',
                'description': '24/7 emergency air conditioning repair services for when your system fails unexpectedly.',
                'features': [
                    '24/7 availability',
                    'Same-day service',
                    'All makes and models',
                    'Upfront pricing'
                ],
                'price_range': '$150 - $800'
            },
            {
                'name': 'AC Maintenance & Tune-ups',
                'description': 'Preventive maintenance services to keep your AC running efficiently and extend its lifespan.',
                'features': [
                    'Complete system inspection',
                    'Filter replacement',
                    'Refrigerant level check',
                    'Energy efficiency optimization'
                ],
                'price_range': '$120 - $250'
            }
        ]
        return render_template('air_conditioning.html', services=services)
    
    @app.route('/heating')
    def heating_services():
        """Heating services page"""
        return render_template('heating_services.html')
    
    @app.route('/indoor-air-quality')
    def indoor_air_quality():
        """Indoor air quality services page"""
        return render_template('indoor_air_quality.html')
    
    @app.route('/emergency-hvac')
    def emergency_hvac():
        """Emergency HVAC services page"""
        return render_template('emergency_hvac.html')
    
    @app.route('/commercial-hvac')
    def commercial_hvac():
        """Commercial HVAC services page"""
        return render_template('commercial_hvac.html')
    
    @app.route('/about-us')
    def about_us():
        """About us page"""
        return render_template('about_us.html')
    
    @app.route('/financing')
    def financing():
        """Financing options page"""
        return render_template('financing.html')
    
    @app.route('/api/service-area-check', methods=['POST'])
    def service_area_check():
        """Check if location is in service area"""
        try:
            data = request.get_json()
            
            # Primary service areas (same-day service)
            primary_areas = ['huntsville', 'madison', 'decatur', 'athens']
            
            # Extended service areas (next-day service)
            extended_areas = [
                'owens cross roads', 'harvest', 'meridianville', 
                'hazel green', 'new market', 'toney'
            ]
            
            city = data.get('city', '').lower()
            
            if any(area in city for area in primary_areas):
                return jsonify({
                    'success': True,
                    'in_service_area': True,
                    'service_level': 'primary',
                    'response_time': 'Same-day service available',
                    'travel_fee': None
                })
            elif any(area in city for area in extended_areas):
                return jsonify({
                    'success': True,
                    'in_service_area': True,
                    'service_level': 'extended',
                    'response_time': 'Next-day service available',
                    'travel_fee': '$25 travel fee may apply'
                })
            else:
                return jsonify({
                    'success': True,
                    'in_service_area': False,
                    'message': 'Outside primary service area. Please call for availability.'
                })
                
        except Exception as e:
            logging.error(f"Service area check error: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/generate-quote', methods=['POST'])
    def generate_ai_quote():
        """Generate AI-powered HVAC quote"""
        try:
            data = request.get_json()
            
            # Initialize HVAC AI service
            hvac_ai = HVACAnalysisService()
            
            # Generate quote with AI analysis
            quote_result = hvac_ai.generate_instant_quote(
                service_type=data.get('service_type'),
                description=data.get('description', ''),
                property_info={
                    'home_type': data.get('home_type'),
                    'square_footage': data.get('square_footage'),
                    'year_built': data.get('year_built'),
                    'current_system': data.get('current_system_type')
                },
                customer_info={
                    'name': data.get('customer_name'),
                    'phone': data.get('phone'),
                    'email': data.get('email'),
                    'address': data.get('address')
                }
            )
            
            if quote_result.get('success'):
                return jsonify({
                    'success': True,
                    'quote': quote_result.get('quote'),
                    'ai_analysis': quote_result.get('analysis'),
                    'recommendations': quote_result.get('recommendations'),
                    'quote_id': quote_result.get('quote_id')
                })
            else:
                return jsonify({
                    'success': False,
                    'error': quote_result.get('error', 'Failed to generate quote')
                }), 400
                
        except Exception as e:
            logging.error(f"AI quote generation error: {e}")
            return jsonify({
                'success': False,
                'error': 'Unable to generate quote at this time. Please call for assistance.'
            }), 500

    print("✓ HVAC routes registered successfully")