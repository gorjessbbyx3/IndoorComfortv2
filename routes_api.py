from flask import request, jsonify
from datetime import datetime
import logging
from config.app import app

@app.route('/api/admin/staff/<staff_id>/toggle-status', methods=['POST'])
def api_toggle_staff_status(staff_id):
    """Toggle staff member active status"""
    try:
        data = request.get_json()
        new_status = data.get('active', True)

        from services.storage_service import StorageService
        storage_service = StorageService()

        staff_list = storage_service.load_data('staff.json')

        for member in staff_list:
            if member.get('staff_id') == staff_id:
                member['active'] = new_status
                break

        storage_service.save_data('staff.json', staff_list)

        return jsonify({'success': True})

    except Exception as e:
        logging.error(f"API toggle staff status error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# Service Management API endpoints
@app.route('/api/service-types', methods=['GET'])
def api_get_service_types():
    """Get all service types"""
    try:
        from services.storage_service import StorageService
        storage = StorageService()
        service_types = storage.load_data('service_types.json')
        if service_types is None:
            service_types = []
        return jsonify(service_types)
    except Exception as e:
        logging.error(f"Error loading service types: {e}")
        return jsonify([])

@app.route('/api/service-types', methods=['POST'])
def api_create_service_type():
    """Create new service type"""
    try:
        data = request.get_json()

        # Generate ID
        service_id = int(datetime.now().timestamp() * 1000)

        # Create service type
        service_type = {
            'id': service_id,
            'service_code': data.get('service_code', f'SVC{service_id}'),
            'name': data.get('name'),
            'description': data.get('description', ''),
            'category_id': data.get('category_id'),
            'price_min': data.get('price_min'),
            'price_max': data.get('price_max'),
            'price_type': data.get('price_type', 'fixed'),
            'duration_min': data.get('duration_min'),
            'duration_max': data.get('duration_max'),
            'duration_unit': data.get('duration_unit', 'hours'),
            'requires_portal': data.get('requires_portal', False),
            'user_type': data.get('user_type'),
            'status': data.get('status', 'active'),
            'taxable': data.get('taxable', True),
            'available_online': data.get('available_online', True),
            'created_at': datetime.now().isoformat()
        }

        from services.storage_service import StorageService
        storage = StorageService()
        service_types = storage.load_data('service_types.json') or []
        service_types.append(service_type)
        storage.save_data('service_types.json', service_types)

        return jsonify({'success': True, 'service_id': service_id})
    except Exception as e:
        logging.error(f"Error creating service type: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/service-types/<int:service_id>', methods=['PUT'])
def api_update_service_type(service_id):
    """Update service type"""
    try:
        data = request.get_json()

        from services.storage_service import StorageService
        storage = StorageService()
        service_types = storage.load_data('service_types.json') or []

        for i, service in enumerate(service_types):
            if service.get('id') == service_id:
                # Update service
                service_types[i].update({
                    'name': data.get('name', service.get('name')),
                    'description': data.get('description', service.get('description')),
                    'category_id': data.get('category_id', service.get('category_id')),
                    'price_min': data.get('price_min', service.get('price_min')),
                    'price_max': data.get('price_max', service.get('price_max')),
                    'price_type': data.get('price_type', service.get('price_type')),
                    'duration_min': data.get('duration_min', service.get('duration_min')),
                    'duration_max': data.get('duration_max', service.get('duration_max')),
                    'duration_unit': data.get('duration_unit', service.get('duration_unit')),
                    'requires_portal': data.get('requires_portal', service.get('requires_portal')),
                    'user_type': data.get('user_type', service.get('user_type')),
                    'status': data.get('status', service.get('status')),
                    'taxable': data.get('taxable', service.get('taxable')),
                    'available_online': data.get('available_online', service.get('available_online')),
                    'updated_at': datetime.now().isoformat()
                })
                break

        storage.save_data('service_types.json', service_types)
        return jsonify({'success': True})
    except Exception as e:
        logging.error(f"Error updating service type: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/service-types/<int:service_id>', methods=['DELETE'])
def api_delete_service_type(service_id):
    """Delete service type"""
    try:
        from services.storage_service import StorageService
        storage = StorageService()
        service_types = storage.load_data('service_types.json') or []

        service_types = [s for s in service_types if s.get('id') != service_id]
        storage.save_data('service_types.json', service_types)

        return jsonify({'success': True})
    except Exception as e:
        logging.error(f"Error deleting service type: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/service-categories', methods=['GET'])
def api_get_service_categories():
    """Get all service categories"""
    try:
        categories = [
            {'id': 1, 'name': 'Drywall'},
            {'id': 2, 'name': 'Flooring'},
            {'id': 3, 'name': 'Painting'},
            {'id': 4, 'name': 'Electrical'},
            {'id': 5, 'name': 'Plumbing'},
            {'id': 6, 'name': 'General'}
        ]
        return jsonify(categories)
    except Exception as e:
        logging.error(f"Error loading categories: {e}")
        return jsonify([])

@app.route('/api/seed-all-data', methods=['POST'])
def api_seed_all_data():
    """Seed database with default service types and categories"""
    try:
        from services.storage_service import StorageService
        storage = StorageService()

        # Check if already seeded
        existing_services = storage.load_data('service_types.json') or []
        if len(existing_services) > 20:
            return jsonify({'success': True, 'message': 'Database already seeded'})

        # Sample service types
        sample_services = [
            {
                'id': 1001,
                'service_code': 'DW001',
                'name': 'Drywall Installation',
                'description': 'Professional drywall installation and finishing',
                'category_id': 1,
                'price_min': 300,
                'price_max': 800,
                'price_type': 'sqft',
                'duration_min': 4,
                'duration_max': 12,
                'duration_unit': 'hours',
                'requires_portal': True,
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'created_at': datetime.now().isoformat()
            },
            {
                'id': 1002,
                'service_code': 'FL001',
                'name': 'Laminate Flooring Installation',
                'description': 'Premium laminate flooring installation',
                'category_id': 2,
                'price_min': 500,
                'price_max': 1500,
                'price_type': 'sqft',
                'duration_min': 6,
                'duration_max': 16,
                'duration_unit': 'hours',
                'requires_portal': True,
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'created_at': datetime.now().isoformat()
            }
        ]

        # Add more services with random variations
        for i in range(3, 30):
            service_names = ['Electrical Repair', 'Plumbing Fix', 'Interior Painting', 'Deck Repair', 'Fence Installation', 'Tile Work', 'Cabinet Installation', 'Window Repair', 'Door Installation', 'Bathroom Renovation']
            service = {
                'id': 1000 + i,
                'service_code': f'SVC{i:03d}',
                'name': service_names[i % len(service_names)],
                'description': f'Professional {service_names[i % len(service_names)].lower()} services',
                'category_id': (i % 6) + 1,
                'price_min': 200 + (i * 50),
                'price_max': 800 + (i * 100),
                'price_type': 'fixed',
                'duration_min': 2 + (i % 4),
                'duration_max': 8 + (i % 8),
                'duration_unit': 'hours',
                'requires_portal': i % 3 == 0,
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'created_at': datetime.now().isoformat()
            }
            sample_services.append(service)

        storage.save_data('service_types.json', sample_services)

        return jsonify({
            'success': True,
            'created': {
                'categories': 6,
                'services': len(sample_services),
                'packages': 0,
                'memberships': 0
            }
        })
    except Exception as e:
        logging.error(f"Error seeding data: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# Jobs API endpoints
@app.route('/api/jobs', methods=['GET'])
def api_get_jobs():
    """Get all jobs"""
    try:
        from services.storage_service import StorageService
        storage_service = StorageService()
        jobs = storage_service.load_data('jobs.json')
        
        return jsonify({
            'success': True,
            'jobs': jobs or []
        })
    except Exception as e:
        logging.error(f"Error loading jobs: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# Staff API endpoints
@app.route('/api/staff/all', methods=['GET'])
def api_get_all_staff():
    """Get all staff members"""
    try:
        from services.enhanced_staff_service import EnhancedStaffService
        from services.storage_service import StorageService

        storage_service = StorageService()
        staff_service = EnhancedStaffService(storage_service)
        staff_data = staff_service.get_all_staff()

        return jsonify({
            'success': True,
            'staff': staff_data
        })
    except Exception as e:
        logging.error(f"API get all staff error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/admin/staff', methods=['GET'])
def api_admin_staff_data():
    """Admin staff data endpoint"""
    try:
        from services.enhanced_staff_service import EnhancedStaffService
        from services.storage_service import StorageService

        storage_service = StorageService()
        staff_service = EnhancedStaffService(storage_service)
        staff_data = staff_service.get_all_staff()

        return jsonify({
            'success': True,
            'staff': staff_data
        })
    except Exception as e:
        logging.error(f"API admin staff error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# MailerLite API endpoints