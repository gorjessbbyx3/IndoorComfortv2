"""
File Storage API Routes
Enhanced file management endpoints with database integration
"""

import json
import os
from flask import request, jsonify, send_file, current_app
from werkzeug.utils import secure_filename
from services.enhanced_file_storage_service import get_enhanced_file_storage
from services.enhanced_photo_management_service import get_enhanced_photo_management

def register_file_storage_routes(app):
    """Register all file storage related routes"""
    
    # Get services
    file_storage = get_enhanced_file_storage()
    photo_management = get_enhanced_photo_management()
    
    @app.route('/api/files/upload', methods=['POST'])
    def upload_file():
        """Upload file with metadata"""
        try:
            if 'file' not in request.files:
                return jsonify({'success': False, 'error': 'No file provided'}), 400
            
            file = request.files['file']
            if file.filename == '':
                return jsonify({'success': False, 'error': 'No file selected'}), 400
            
            # Get metadata from form
            category = request.form.get('category', 'document')
            job_id = request.form.get('job_id')
            uploaded_by = request.form.get('uploaded_by', 'system')
            description = request.form.get('description', '')
            tags = request.form.get('tags', '').split(',') if request.form.get('tags') else []
            
            metadata = {
                'description': description,
                'tags': tags,
                'upload_source': 'web_form'
            }
            
            # Save temporary file
            filename = secure_filename(file.filename)
            temp_path = f"storage/temp/{filename}"
            file.save(temp_path)
            
            # Store file
            result = file_storage.store_file(
                temp_path, category, metadata, uploaded_by, job_id
            )
            
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            return jsonify(result)
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/photos/upload', methods=['POST'])
    def upload_photo():
        """Upload photo with enhanced processing"""
        try:
            if 'photo' not in request.files:
                return jsonify({'success': False, 'error': 'No photo provided'}), 400
            
            photo = request.files['photo']
            if photo.filename == '':
                return jsonify({'success': False, 'error': 'No photo selected'}), 400
            
            # Get photo metadata
            job_id = request.form.get('job_id', 'UNKNOWN')
            photo_type = request.form.get('photo_type', 'progress')
            staff_id = request.form.get('staff_id', 'system')
            notes = request.form.get('notes', '')
            
            metadata = {
                'notes': notes,
                'upload_source': 'web_form'
            }
            
            # Upload photo
            result = photo_management.upload_photo(
                photo, job_id, photo_type, staff_id, metadata
            )
            
            return jsonify(result)
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/files/<file_id>', methods=['GET'])
    def get_file_info(file_id):
        """Get file information"""
        try:
            file_info = file_storage.get_file_info(file_id)
            if file_info:
                return jsonify({'success': True, 'file': file_info})
            else:
                return jsonify({'success': False, 'error': 'File not found'}), 404
                
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/files/<file_id>/download', methods=['GET'])
    def download_file(file_id):
        """Download file"""
        try:
            file_info = file_storage.get_file_info(file_id)
            if not file_info or not file_info['file_exists']:
                return jsonify({'success': False, 'error': 'File not found'}), 404
            
            # Log file access
            file_storage._log_file_access(file_id, 'download', 'web_user')
            
            return send_file(
                file_info['storage_path'],
                as_attachment=True,
                download_name=file_info['original_name']
            )
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/files/job/<job_id>', methods=['GET'])
    def get_job_files(job_id):
        """Get all files for a job"""
        try:
            include_photos = request.args.get('include_photos', 'true').lower() == 'true'
            include_documents = request.args.get('include_documents', 'true').lower() == 'true'
            
            files = file_storage.get_files_by_job(job_id, include_photos, include_documents)
            
            return jsonify({
                'success': True,
                'job_id': job_id,
                'files': files,
                'file_count': len(files)
            })
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/photos/job/<job_id>', methods=['GET'])
    def get_job_photos(job_id):
        """Get photos for a job"""
        try:
            photo_type = request.args.get('photo_type')
            photos = photo_management.get_job_photos(job_id, photo_type)
            
            return jsonify({
                'success': True,
                'job_id': job_id,
                'photos': photos,
                'photo_count': len(photos)
            })
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/photos/comparisons/<job_id>', methods=['GET'])
    def get_before_after_comparisons(job_id):
        """Get before/after photo comparisons"""
        try:
            comparisons = photo_management.get_before_after_comparisons(job_id)
            
            return jsonify({
                'success': True,
                'job_id': job_id,
                'comparisons': comparisons,
                'comparison_count': len(comparisons)
            })
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/photos/<photo_id>/cover', methods=['POST'])
    def set_cover_photo(photo_id):
        """Set photo as cover photo"""
        try:
            job_id = request.json.get('job_id')
            if not job_id:
                return jsonify({'success': False, 'error': 'job_id required'}), 400
            
            result = photo_management.set_cover_photo(photo_id, job_id)
            return jsonify(result)
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/photos/<photo_id>/tags', methods=['POST'])
    def add_photo_tags(photo_id):
        """Add tags to photo"""
        try:
            data = request.json
            tags = data.get('tags', [])
            staff_id = data.get('staff_id', 'system')
            
            result = photo_management.add_photo_tags(photo_id, tags, staff_id)
            return jsonify(result)
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/photos/<photo_id>/notes', methods=['POST'])
    def update_photo_notes(photo_id):
        """Update photo notes"""
        try:
            data = request.json
            notes = data.get('notes', '')
            staff_id = data.get('staff_id', 'system')
            
            result = photo_management.update_photo_notes(photo_id, notes, staff_id)
            return jsonify(result)
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/files/<file_id>', methods=['DELETE'])
    def delete_file(file_id):
        """Delete file"""
        try:
            data = request.json or {}
            deleted_by = data.get('deleted_by', 'system')
            hard_delete = data.get('hard_delete', False)
            
            result = file_storage.delete_file(file_id, deleted_by, hard_delete)
            return jsonify(result)
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/photos/<photo_id>', methods=['DELETE'])
    def delete_photo(photo_id):
        """Delete photo"""
        try:
            data = request.json or {}
            staff_id = data.get('staff_id', 'system')
            hard_delete = data.get('hard_delete', False)
            
            result = photo_management.delete_photo(photo_id, staff_id, hard_delete)
            return jsonify(result)
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/storage/stats', methods=['GET'])
    def get_storage_statistics():
        """Get storage statistics"""
        try:
            stats = file_storage.get_storage_statistics()
            return jsonify({'success': True, 'statistics': stats})
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/photos/stats', methods=['GET'])
    def get_photo_statistics():
        """Get photo statistics"""
        try:
            job_id = request.args.get('job_id')
            stats = photo_management.get_photo_statistics(job_id)
            return jsonify({'success': True, 'statistics': stats})
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/backup/create', methods=['POST'])
    def create_backup():
        """Create system backup"""
        try:
            data = request.json or {}
            backup_type = data.get('backup_type', 'manual')
            created_by = data.get('created_by', 'system')
            
            result = file_storage.create_backup(backup_type, created_by)
            return jsonify(result)
            
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/backup/history', methods=['GET'])
    def get_backup_history():
        """Get backup history"""
        try:
            with file_storage.db_service.get_connection() as conn:
                backups = conn.execute("""
                    SELECT * FROM backup_history 
                    ORDER BY backup_date DESC 
                    LIMIT 50
                """).fetchall()
                
                backup_list = []
                for backup in backups:
                    backup_dict = dict(zip([col[0] for col in conn.description], backup))
                    backup_list.append(backup_dict)
                
                return jsonify({
                    'success': True,
                    'backups': backup_list,
                    'backup_count': len(backup_list)
                })
                
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/files/audit/<file_id>', methods=['GET'])
    def get_file_audit_log(file_id):
        """Get file access audit log"""
        try:
            with file_storage.db_service.get_connection() as conn:
                logs = conn.execute("""
                    SELECT * FROM file_access_log 
                    WHERE file_id = ? 
                    ORDER BY access_date DESC
                """, (file_id,)).fetchall()
                
                log_list = []
                for log in logs:
                    log_dict = dict(zip([col[0] for col in conn.description], log))
                    log_list.append(log_dict)
                
                return jsonify({
                    'success': True,
                    'file_id': file_id,
                    'audit_log': log_list,
                    'log_count': len(log_list)
                })
                
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    # Serve static files from storage
    @app.route('/storage/<path:filename>')
    def serve_storage_file(filename):
        """Serve files from storage directory"""
        try:
            storage_path = os.path.join('storage', filename)
            if os.path.exists(storage_path):
                return send_file(storage_path)
            else:
                return jsonify({'error': 'File not found'}), 404
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500