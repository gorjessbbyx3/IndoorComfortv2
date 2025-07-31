
"""
Portal Routes - Client Portal Authentication and Dashboard
Handles secure client access to project information, quotes, and invoices
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
import logging
from services.enhanced_client_portal_service import EnhancedClientPortalService
from auth.enhanced_auth_service import EnhancedAuthService
from models import HandymanStorage

# Create blueprint
portal_bp = Blueprint('portal', __name__, url_prefix='/portal')

# Initialize services
portal_service = EnhancedClientPortalService()
storage = HandymanStorage()
auth_service = EnhancedAuthService(storage)

@portal_bp.route('/')
def portal_home():
    """Portal home/login page"""
    # Check if already authenticated
    if 'portal_session' in session:
        return redirect(url_for('portal.dashboard'))
    
    return render_template('portal/client/login.html')

@portal_bp.route('/authenticate', methods=['POST'])
def authenticate():
    """Handle portal authentication"""
    try:
        client_id = request.form.get('client_id', '').strip()
        job_id = request.form.get('job_id', '').strip()
        pin = request.form.get('pin', '').strip()
        
        if not client_id or not job_id:
            flash('Please enter both Client ID and Job ID', 'error')
            return redirect(url_for('portal.portal_home'))
        
        # Try PIN authentication first (staff access)
        if pin:
            auth_result = auth_service.authenticate_staff_portal(client_id, job_id, pin)
            access_level = 'staff'
        else:
            # Client authentication without PIN
            auth_result = auth_service.authenticate_client_portal(client_id, job_id)
            access_level = 'client'
        
        if not auth_result['success']:
            flash(auth_result['error'], 'error')
            logging.warning(f"Portal authentication failed: {client_id}/{job_id} - {auth_result['error']}")
            return redirect(url_for('portal.portal_home'))
        
        # Create portal session
        session['portal_session'] = {
            'client_id': client_id,
            'job_id': job_id,
            'access_level': access_level,
            'client_name': auth_result['session_data']['client_name'],
            'authenticated_at': auth_result['session_data']['created_at']
        }
        
        # Log successful authentication
        logging.info(f"Portal authentication successful: {client_id}/{job_id} ({access_level})")
        
        flash(f'Welcome to your project portal, {auth_result["session_data"]["client_name"]}!', 'success')
        return redirect(url_for('portal.dashboard'))
        
    except Exception as e:
        logging.error(f"Portal authentication error: {e}")
        flash('Authentication system error. Please try again.', 'error')
        return redirect(url_for('portal.portal_home'))

@portal_bp.route('/dashboard')
def dashboard():
    """Portal dashboard"""
    # Check authentication
    if 'portal_session' not in session:
        flash('Please log in to access your portal', 'warning')
        return redirect(url_for('portal.portal_home'))
    
    try:
        portal_session = session['portal_session']
        client_id = portal_session['client_id']
        job_id = portal_session['job_id']
        access_level = portal_session.get('access_level', 'client')
        
        # Get comprehensive portal data
        portal_data = auth_service.get_portal_access_data(client_id, job_id, access_level)
        
        # If no data found, get basic data from portal service
        if not portal_data:
            portal_data = portal_service.get_client_portal_data(client_id, job_id)
        
        # Ensure data structure exists with safe defaults
        if not portal_data:
            portal_data = {}
        
        # Ensure all required keys exist with safe defaults
        portal_data.setdefault('client_info', {})
        portal_data['client_info'].setdefault('name', portal_session.get('client_name', 'Valued Customer'))
        
        portal_data.setdefault('job_info', {})
        portal_data['job_info'].setdefault('job_id', job_id)
        portal_data['job_info'].setdefault('project_name', f'Project {job_id}')
        portal_data['job_info'].setdefault('status', 'active')
        
        portal_data.setdefault('quotes', [])
        portal_data.setdefault('invoices', [])
        portal_data.setdefault('photos', {'before': [], 'progress': [], 'after': []})
        portal_data.setdefault('timeline', [])
        portal_data.setdefault('next_steps', ['Contact us for project updates'])
        
        return render_template('portal/client/dashboard.html', 
                             portal_data=portal_data,
                             access_level=access_level)
        
    except Exception as e:
        logging.error(f"Portal dashboard error: {e}")
        flash('Error loading portal data. Please try again.', 'error')
        return redirect(url_for('portal.portal_home'))

@portal_bp.route('/approve-quote', methods=['POST'])
def approve_quote():
    """Handle quote approval"""
    # Check authentication
    if 'portal_session' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'})
    
    try:
        portal_session = session['portal_session']
        client_id = portal_session['client_id']
        job_id = portal_session['job_id']
        
        data = request.get_json()
        quote_id = data.get('quote_id')
        
        if not quote_id:
            return jsonify({'success': False, 'error': 'Quote ID required'})
        
        # Process quote approval
        result = portal_service.approve_quote(client_id, job_id, quote_id, 'digital_signature')
        
        if result.get('success'):
            logging.info(f"Quote {quote_id} approved by client {client_id}")
            return jsonify(result)
        else:
            logging.warning(f"Quote approval failed for {quote_id}: {result.get('error', 'Unknown error')}")
            return jsonify(result), 400
        
    except Exception as e:
        logging.error(f"Quote approval error: {e}")
        return jsonify({'success': False, 'error': 'Approval system error'})

@portal_bp.route('/refresh-data')
def refresh_data():
    """Refresh portal data"""
    if 'portal_session' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'})
    
    try:
        # Simple endpoint to check for updates
        # In a real application, this could check timestamps and return update flags
        return jsonify({'success': True, 'updated': False})
        
    except Exception as e:
        logging.error(f"Portal refresh error: {e}")
        return jsonify({'success': False, 'error': str(e)})

@portal_bp.route('/logout')
def logout():
    """Logout from portal"""
    if 'portal_session' in session:
        client_name = session['portal_session'].get('client_name', 'Client')
        del session['portal_session']
        flash(f'Goodbye, {client_name}! You have been logged out successfully.', 'info')
        logging.info("Portal session ended")
    
    return redirect(url_for('portal.portal_home'))

@portal_bp.route('/support')
def support():
    """Support and help page"""
    return render_template('portal/client/support.html')

# Error handlers for portal
@portal_bp.errorhandler(404)
def portal_not_found(error):
    return render_template('portal/client/error.html', 
                         error_code=404, 
                         error_message="Page not found"), 404

@portal_bp.errorhandler(500)
def portal_server_error(error):
    return render_template('portal/client/error.html', 
                         error_code=500, 
                         error_message="Internal server error"), 500
