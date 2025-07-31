"""
Enhanced File Storage Service with DuckDB Integration
Comprehensive file management with database backing, security, and advanced features
"""

import json
import logging
import os
import shutil
import zipfile
import hashlib
import mimetypes
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any
from services.duckdb_service import DuckDBService

logger = logging.getLogger(__name__)

class EnhancedFileStorageService:
    """Enhanced file storage with DuckDB database integration"""
    
    def __init__(self, db_service: DuckDBService):
        self.db_service = db_service
        self.base_storage_path = Path('storage')
        self.backup_path = Path('backups')
        self.max_file_size = 50 * 1024 * 1024  # 50MB default
        self.allowed_extensions = {
            'photos': {'jpg', 'jpeg', 'png', 'heic', 'webp'},
            'documents': {'pdf', 'doc', 'docx', 'txt', 'rtf'},
            'spreadsheets': {'xls', 'xlsx', 'csv'},
            'presentations': {'ppt', 'pptx'},
            'archives': {'zip', 'rar', '7z'},
            'cad': {'dwg', 'dxf', 'skp'}
        }
        self._ensure_storage_structure()
    
    def _ensure_storage_structure(self):
        """Create comprehensive storage directory structure"""
        storage_dirs = [
            'storage/photos/before',
            'storage/photos/after', 
            'storage/photos/progress',
            'storage/photos/materials',
            'storage/documents/invoices',
            'storage/documents/quotes',
            'storage/documents/contracts',
            'storage/documents/permits',
            'storage/documents/receipts',
            'storage/documents/reports',
            'storage/backups/automatic',
            'storage/backups/manual',
            'storage/temp',
            'storage/cache',
            'backups/daily',
            'backups/weekly', 
            'backups/monthly'
        ]
        
        for directory in storage_dirs:
            Path(directory).mkdir(parents=True, exist_ok=True)
        
        logger.info("Storage structure initialized")
    
    def store_file(self, file_path: str, category: str, metadata: Dict, 
                  uploaded_by: str = None, job_id: str = None) -> Dict:
        """Store file with comprehensive database tracking"""
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                raise FileNotFoundError(f"Source file not found: {file_path}")
            
            # Validate file
            validation_result = self._validate_file(file_path, category)
            if not validation_result['valid']:
                return {'success': False, 'error': validation_result['error']}
            
            # Generate secure storage details
            file_hash = self._calculate_file_hash(file_path)
            file_size = file_path.stat().st_size
            mime_type = mimetypes.guess_type(str(file_path))[0] or 'application/octet-stream'
            
            # Check for duplicate files
            existing_file = self._check_duplicate_file(file_hash, file_size)
            if existing_file:
                return {
                    'success': True,
                    'file_id': existing_file['file_id'],
                    'message': 'File already exists',
                    'storage_path': existing_file['storage_path']
                }
            
            # Generate unique filename and storage path
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            unique_id = hashlib.md5(f"{file_hash}{timestamp}".encode()).hexdigest()[:8]
            safe_filename = self._sanitize_filename(file_path.name)
            stored_name = f"{timestamp}_{unique_id}_{safe_filename}"
            
            storage_location = self._get_storage_location(category, stored_name)
            
            # Copy file to storage
            shutil.copy2(file_path, storage_location)
            
            # Generate file ID
            file_id = f"FILE_{datetime.now().strftime('%Y%m%d%H%M%S')}_{unique_id}"
            
            # Store in database
            with self.db_service.get_connection() as conn:
                # Get next ID value
                max_id_result = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM file_storage").fetchone()
                next_id = max_id_result[0] if max_id_result else 1
                
                conn.execute("""
                    INSERT INTO file_storage (
                        id, file_id, original_name, stored_name, storage_path, category,
                        file_hash, file_size, mime_type, job_id, uploaded_by, metadata
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    next_id, file_id, file_path.name, stored_name, str(storage_location),
                    category, file_hash, file_size, mime_type, job_id, 
                    uploaded_by, json.dumps(metadata)
                ))
            
            # Log access
            self._log_file_access(file_id, 'upload', uploaded_by)
            
            logger.info(f"File stored successfully: {file_id}")
            
            return {
                'success': True,
                'file_id': file_id,
                'storage_path': str(storage_location),
                'file_url': f"/storage/{category}/{stored_name}",
                'file_size': file_size,
                'mime_type': mime_type
            }
            
        except Exception as e:
            logger.error(f"Error storing file: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_file_info(self, file_id: str) -> Optional[Dict]:
        """Get comprehensive file information"""
        try:
            with self.db_service.get_connection() as conn:
                result = conn.execute("""
                    SELECT * FROM file_storage WHERE file_id = ? AND is_active = TRUE
                """, (file_id,)).fetchone()
                
                if result:
                    # Convert to dict and parse JSON metadata
                    file_info = dict(zip([col[0] for col in conn.description], result))
                    file_info['metadata'] = json.loads(file_info['metadata']) if file_info['metadata'] else {}
                    
                    # Add file existence check
                    file_info['file_exists'] = os.path.exists(file_info['storage_path'])
                    
                    return file_info
                    
                return None
                
        except Exception as e:
            logger.error(f"Error getting file info: {e}")
            return None
    
    def get_files_by_job(self, job_id: str, include_photos: bool = True, 
                        include_documents: bool = True) -> List[Dict]:
        """Get all files for a specific job with categorization"""
        try:
            files = []
            
            with self.db_service.get_connection() as conn:
                # Get general files
                if include_documents:
                    file_results = conn.execute("""
                        SELECT * FROM file_storage 
                        WHERE job_id = ? AND is_active = TRUE 
                        ORDER BY upload_date DESC
                    """, (job_id,)).fetchall()
                    
                    for result in file_results:
                        file_info = dict(zip([col[0] for col in conn.description], result))
                        file_info['metadata'] = json.loads(file_info['metadata']) if file_info['metadata'] else {}
                        files.append(file_info)
                
                # Get photos with detailed info
                if include_photos:
                    photo_results = conn.execute("""
                        SELECT fs.*, pd.photo_type, pd.is_cover, pd.sequence_order, 
                               pd.tags, pd.notes, pd.gps_latitude, pd.gps_longitude
                        FROM file_storage fs
                        JOIN photo_documentation pd ON fs.id = pd.file_storage_id
                        WHERE pd.job_id = ? AND fs.is_active = TRUE
                        ORDER BY pd.sequence_order, fs.upload_date DESC
                    """, (job_id,)).fetchall()
                    
                    for result in photo_results:
                        photo_info = dict(zip([col[0] for col in conn.description], result))
                        photo_info['metadata'] = json.loads(photo_info['metadata']) if photo_info['metadata'] else {}
                        photo_info['tags'] = json.loads(photo_info['tags']) if photo_info['tags'] else []
                        photo_info['file_type'] = 'photo'
                        files.append(photo_info)
            
            return files
            
        except Exception as e:
            logger.error(f"Error getting files by job: {e}")
            return []
    
    def delete_file(self, file_id: str, deleted_by: str = None, 
                   hard_delete: bool = False) -> Dict:
        """Delete file with soft delete option"""
        try:
            with self.db_service.get_connection() as conn:
                # Get file info first
                file_info = self.get_file_info(file_id)
                if not file_info:
                    return {'success': False, 'error': 'File not found'}
                
                if hard_delete:
                    # Physical deletion
                    if os.path.exists(file_info['storage_path']):
                        os.remove(file_info['storage_path'])
                    
                    # Remove from database
                    conn.execute("DELETE FROM file_storage WHERE file_id = ?", (file_id,))
                    conn.execute("DELETE FROM photo_documentation WHERE file_storage_id = ?", (file_info['id'],))
                    conn.execute("DELETE FROM document_storage WHERE file_storage_id = ?", (file_info['id'],))
                else:
                    # Soft delete
                    conn.execute("""
                        UPDATE file_storage SET is_active = FALSE, 
                        metadata = json_set(metadata, '$.deleted_by', ?, '$.deleted_date', ?)
                        WHERE file_id = ?
                    """, (deleted_by, datetime.now().isoformat(), file_id))
                
                # Log deletion
                self._log_file_access(file_id, 'delete', deleted_by, success=True, 
                                    notes=f"{'Hard' if hard_delete else 'Soft'} delete")
                
                logger.info(f"File deleted: {file_id} ({'hard' if hard_delete else 'soft'})")
                
                return {'success': True}
                
        except Exception as e:
            logger.error(f"Error deleting file: {e}")
            return {'success': False, 'error': str(e)}
    
    def create_backup(self, backup_type: str = 'manual', created_by: str = None) -> Dict:
        """Create comprehensive backup with database tracking"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_id = f"BACKUP_{timestamp}"
            backup_filename = f"business_backup_{backup_type}_{timestamp}.zip"
            backup_path = self.backup_path / backup_type / backup_filename
            
            # Ensure backup directory exists
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_count = 0
            
            # Create comprehensive backup
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # Backup database file
                db_path = Path('business_platform.duckdb')
                if db_path.exists():
                    zipf.write(db_path, 'database/business_platform.duckdb')
                    file_count += 1
                
                # Backup all storage files
                storage_path = Path('storage')
                if storage_path.exists():
                    for file_path in storage_path.rglob('*'):
                        if file_path.is_file():
                            archive_path = file_path.relative_to(storage_path.parent)
                            zipf.write(file_path, archive_path)
                            file_count += 1
                
                # Backup configuration files
                config_files = ['replit.md', 'requirements.txt']
                for config_file in config_files:
                    config_path = Path(config_file)
                    if config_path.exists():
                        zipf.write(config_path, f'config/{config_file}')
                        file_count += 1
            
            backup_size = backup_path.stat().st_size
            
            # Record backup in database
            with self.db_service.get_connection() as conn:
                # Get next ID for backup history
                max_backup_id_result = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM backup_history").fetchone()
                next_backup_db_id = max_backup_id_result[0] if max_backup_id_result else 1
                
                conn.execute("""
                    INSERT INTO backup_history (
                        id, backup_id, backup_type, backup_path, file_count, 
                        backup_size, created_by, notes
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    next_backup_db_id, backup_id, backup_type, str(backup_path), file_count,
                    backup_size, created_by, f"Automatic {backup_type} backup"
                ))
            
            # Clean old backups
            self._cleanup_old_backups(backup_type)
            
            logger.info(f"Backup created: {backup_id} ({file_count} files, {backup_size} bytes)")
            
            return {
                'success': True,
                'backup_id': backup_id,
                'backup_path': str(backup_path),
                'file_count': file_count,
                'backup_size': backup_size
            }
            
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_storage_statistics(self) -> Dict:
        """Get comprehensive storage statistics"""
        try:
            with self.db_service.get_connection() as conn:
                # Get overall statistics
                total_stats = conn.execute("""
                    SELECT COUNT(*) as file_count, SUM(file_size) as total_size
                    FROM file_storage WHERE is_active = TRUE
                """).fetchone()
                
                # Get category breakdown
                category_stats = conn.execute("""
                    SELECT category, COUNT(*) as count, SUM(file_size) as size
                    FROM file_storage WHERE is_active = TRUE
                    GROUP BY category
                """).fetchall()
                
                # Get recent activity
                recent_uploads = conn.execute("""
                    SELECT COUNT(*) as recent_count
                    FROM file_storage 
                    WHERE is_active = TRUE AND upload_date >= ?
                """, (datetime.now() - timedelta(days=7),)).fetchone()
                
                # Get backup statistics
                backup_stats = conn.execute("""
                    SELECT COUNT(*) as backup_count, SUM(backup_size) as total_backup_size
                    FROM backup_history WHERE status = 'completed'
                """).fetchone()
                
                # Format results
                categories = {}
                for cat_stat in category_stats:
                    categories[cat_stat[0]] = {
                        'count': cat_stat[1],
                        'size': cat_stat[2],
                        'size_formatted': self._format_file_size(cat_stat[2])
                    }
                
                return {
                    'total_files': total_stats[0] or 0,
                    'total_size': total_stats[1] or 0,
                    'total_size_formatted': self._format_file_size(total_stats[1] or 0),
                    'categories': categories,
                    'recent_uploads': recent_uploads[0] or 0,
                    'backup_count': backup_stats[0] or 0,
                    'total_backup_size': backup_stats[1] or 0,
                    'total_backup_size_formatted': self._format_file_size(backup_stats[1] or 0)
                }
                
        except Exception as e:
            logger.error(f"Error getting storage statistics: {e}")
            return {
                'total_files': 0,
                'total_size': 0,
                'categories': {},
                'recent_uploads': 0,
                'backup_count': 0
            }
    
    def _validate_file(self, file_path: Path, category: str) -> Dict:
        """Comprehensive file validation"""
        # Check file size
        file_size = file_path.stat().st_size
        if file_size > self.max_file_size:
            return {
                'valid': False,
                'error': f"File too large. Maximum size: {self._format_file_size(self.max_file_size)}"
            }
        
        # Check file extension
        file_ext = file_path.suffix.lower().lstrip('.')
        category_map = {
            'photo_before': 'photos', 'photo_after': 'photos', 'photo_progress': 'photos',
            'invoice': 'documents', 'quote': 'documents', 'contract': 'documents',
            'permit': 'documents', 'receipt': 'documents'
        }
        
        allowed_category = category_map.get(category, 'documents')
        if file_ext not in self.allowed_extensions.get(allowed_category, set()):
            return {
                'valid': False,
                'error': f"Invalid file type. Allowed: {', '.join(self.allowed_extensions[allowed_category])}"
            }
        
        return {'valid': True}
    
    def _check_duplicate_file(self, file_hash: str, file_size: int) -> Optional[Dict]:
        """Check for duplicate files by hash and size"""
        try:
            with self.db_service.get_connection() as conn:
                result = conn.execute("""
                    SELECT file_id, storage_path FROM file_storage 
                    WHERE file_hash = ? AND file_size = ? AND is_active = TRUE
                    LIMIT 1
                """, (file_hash, file_size)).fetchone()
                
                if result:
                    return {'file_id': result[0], 'storage_path': result[1]}
                    
                return None
                
        except Exception as e:
            logger.error(f"Error checking duplicate file: {e}")
            return None
    
    def _get_storage_location(self, category: str, filename: str) -> Path:
        """Get storage location based on category"""
        category_paths = {
            'photo_before': 'storage/photos/before',
            'photo_after': 'storage/photos/after', 
            'photo_progress': 'storage/photos/progress',
            'photo_materials': 'storage/photos/materials',
            'invoice': 'storage/documents/invoices',
            'quote': 'storage/documents/quotes',
            'contract': 'storage/documents/contracts',
            'permit': 'storage/documents/permits',
            'receipt': 'storage/documents/receipts',
            'report': 'storage/documents/reports'
        }
        
        storage_dir = category_paths.get(category, 'storage/temp')
        return Path(storage_dir) / filename
    
    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA-256 hash for file integrity"""
        hash_sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename for safe storage"""
        unsafe_chars = '<>:"/\\|?*'
        for char in unsafe_chars:
            filename = filename.replace(char, '_')
        
        if len(filename) > 100:
            name, ext = os.path.splitext(filename)
            filename = name[:96] + ext
        
        return filename
    
    def _log_file_access(self, file_id: str, action: str, user_id: str = None, 
                        success: bool = True, notes: str = None):
        """Log file access for security audit"""
        try:
            with self.db_service.get_connection() as conn:
                # Get next ID for access log
                max_log_id_result = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM file_access_log").fetchone()
                next_log_id = max_log_id_result[0] if max_log_id_result else 1
                
                conn.execute("""
                    INSERT INTO file_access_log (id, file_id, action, user_id, success, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (next_log_id, file_id, action, user_id, success, notes))
                
        except Exception as e:
            logger.error(f"Error logging file access: {e}")
    
    def _cleanup_old_backups(self, backup_type: str):
        """Clean up old backups based on retention policy"""
        retention_days = {'daily': 30, 'weekly': 90, 'monthly': 365, 'manual': 180}
        cutoff_date = datetime.now() - timedelta(days=retention_days.get(backup_type, 30))
        
        try:
            with self.db_service.get_connection() as conn:
                old_backups = conn.execute("""
                    SELECT backup_path FROM backup_history 
                    WHERE backup_type = ? AND backup_date < ?
                """, (backup_type, cutoff_date)).fetchall()
                
                for backup_path_tuple in old_backups:
                    backup_path = Path(backup_path_tuple[0])
                    if backup_path.exists():
                        backup_path.unlink()
                        logger.info(f"Deleted old backup: {backup_path.name}")
                
                # Remove from database
                conn.execute("""
                    DELETE FROM backup_history 
                    WHERE backup_type = ? AND backup_date < ?
                """, (backup_type, cutoff_date))
                
        except Exception as e:
            logger.error(f"Error cleaning up old backups: {e}")
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format"""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        size = float(size_bytes)
        
        while size >= 1024.0 and i < len(size_names) - 1:
            size /= 1024.0
            i += 1
        
        return f"{size:.1f} {size_names[i]}"

# Initialize service
enhanced_file_storage = None

def get_enhanced_file_storage():
    """Get or create enhanced file storage service"""
    global enhanced_file_storage
    if enhanced_file_storage is None:
        from services.duckdb_service import DuckDBService
        db_service = DuckDBService('business_platform.duckdb')
        enhanced_file_storage = EnhancedFileStorageService(db_service)
    return enhanced_file_storage