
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
        
        # Ensure data structure exists
        if not portal_data:
            portal_data = {
                'client_info': {'name': portal_session.get('client_name', 'Valued Customer')},
                'job_info': {'project_name': f'Project {job_id}', 'status': 'active'},
                'quotes': [],
                'invoices': [],
                'photos': {'before': [], 'progress': [], 'after': []},
                'timeline': [],
                'next_steps': ['Contact us for project updates']
            }
        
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
        
        if result['success']:
            logging.info(f"Quote {quote_id} approved by client {client_id}")
        
        return jsonify(result)
        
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

# ===== NEW CLIENT PORTAL FEATURES =====

@portal_bp.route('/photos')
def view_photos():
    """View project photos"""
    if 'portal_session' not in session:
        flash('Please log in to access photos', 'warning')
        return redirect(url_for('portal.portal_home'))
    
    try:
        portal_session = session['portal_session']
        client_id = portal_session['client_id']
        job_id = portal_session['job_id']
        
        # Get project photos
        photo_data = {
            'before_photos': [],
            'progress_photos': [],
            'after_photos': [],
            'total_photos': 0
        }
        
        return render_template('portal/client/photos.html', photo_data=photo_data)
        
    except Exception as e:
        logging.error(f"Portal photos error: {e}")
        flash('Error loading photos', 'error')
        return redirect(url_for('portal.dashboard'))

@portal_bp.route('/schedule')
def view_schedule():
    """View project schedule and appointments"""
    if 'portal_session' not in session:
        flash('Please log in to access schedule', 'warning')
        return redirect(url_for('portal.portal_home'))
    
    try:
        portal_session = session['portal_session']
        client_id = portal_session['client_id']
        job_id = portal_session['job_id']
        
        # Get schedule data
        schedule_data = {
            'upcoming_appointments': [],
            'completed_appointments': [],
            'project_timeline': [],
            'next_appointment': None
        }
        
        return render_template('portal/client/schedule.html', schedule_data=schedule_data)
        
    except Exception as e:
        logging.error(f"Portal schedule error: {e}")
        flash('Error loading schedule', 'error')
        return redirect(url_for('portal.dashboard'))

@portal_bp.route('/documents')
def view_documents():
    """View project documents, quotes, and invoices"""
    if 'portal_session' not in session:
        flash('Please log in to access documents', 'warning')
        return redirect(url_for('portal.portal_home'))
    
    try:
        portal_session = session['portal_session']
        client_id = portal_session['client_id']
        job_id = portal_session['job_id']
        
        # Get document data
        document_data = {
            'quotes': [],
            'invoices': [],  
            'contracts': [],
            'warranties': [],
            'permits': []
        }
        
        return render_template('portal/client/documents.html', document_data=document_data)
        
    except Exception as e:
        logging.error(f"Portal documents error: {e}")
        flash('Error loading documents', 'error')
        return redirect(url_for('portal.dashboard'))

@portal_bp.route('/communication')
def communication():
    """Communication center for messages and updates"""
    if 'portal_session' not in session:
        flash('Please log in to access communication', 'warning')
        return redirect(url_for('portal.portal_home'))
    
    try:
        portal_session = session['portal_session']
        client_id = portal_session['client_id']
        job_id = portal_session['job_id']
        
        # Get communication data
        communication_data = {
            'recent_messages': [],
            'project_updates': [],
            'notifications': [],
            'contact_info': {
                'phone': '(808) 550-5865',
                'email': 'service@indoorcomfortsystems.com'
            }
        }
        
        return render_template('portal/client/communication.html', 
                             communication_data=communication_data)
        
    except Exception as e:
        logging.error(f"Portal communication error: {e}")
        flash('Error loading communication', 'error')
        return redirect(url_for('portal.dashboard'))

@portal_bp.route('/payments')
def payments():
    """Payment tracking and history"""
    if 'portal_session' not in session:
        flash('Please log in to access payments', 'warning')
        return redirect(url_for('portal.portal_home'))
    
    try:
        portal_session = session['portal_session']
        client_id = portal_session['client_id']
        job_id = portal_session['job_id']
        
        # Get payment data
        payment_data = {
            'outstanding_balance': 0,
            'payment_history': [],
            'next_payment_due': None,
            'payment_methods': ['Check', 'Bank Transfer', 'Credit Card']
        }
        
        return render_template('portal/client/payments.html', payment_data=payment_data)
        
    except Exception as e:
        logging.error(f"Portal payments error: {e}")
        flash('Error loading payments', 'error')
        return redirect(url_for('portal.dashboard'))

@portal_bp.route('/feedback')
def feedback():
    """Project feedback and satisfaction survey"""
    if 'portal_session' not in session:
        flash('Please log in to provide feedback', 'warning')
        return redirect(url_for('portal.portal_home'))
    
    try:
        portal_session = session['portal_session']
        client_id = portal_session['client_id']
        job_id = portal_session['job_id']
        
        # Get feedback data
        feedback_data = {
            'completed_surveys': [],
            'pending_feedback': [],
            'satisfaction_score': None
        }
        
        return render_template('portal/client/feedback.html', feedback_data=feedback_data)
        
    except Exception as e:
        logging.error(f"Portal feedback error: {e}")
        flash('Error loading feedback', 'error')
        return redirect(url_for('portal.dashboard'))

@portal_bp.route('/api/send-message', methods=['POST'])
def send_message():
    """Send message to Indoor Comfort Systems team"""
    if 'portal_session' not in session:
        return jsonify({'success': False, 'error': 'Not authenticated'})
    
    try:
        portal_session = session['portal_session']
        client_id = portal_session['client_id']
        job_id = portal_session['job_id']
        
        data = request.get_json()
        message = data.get('message', '').strip()
        
        if not message:
            return jsonify({'success': False, 'error': 'Message cannot be empty'})
        
        # Save message (implement actual message saving)
        message_data = {
            'client_id': client_id,
            'job_id': job_id,
            'message': message,
            'timestamp': datetime.now().isoformat(),
            'status': 'sent'
        }
        
        logging.info(f"Client message received from {client_id}: {message[:50]}...")
        
        return jsonify({
            'success': True,
            'message': 'Your message has been sent successfully. We will respond within 24 hours.'
        })
        
    except Exception as e:
        logging.error(f"Send message error: {e}")
        return jsonify({'success': False, 'error': 'Failed to send message'})
