"""
Enhanced Photo Management Service with DuckDB Integration
Advanced photo handling with database storage, GPS tracking, and organization features
"""

import os
import json
import logging
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage
import uuid
from PIL import Image, ExifTags
from services.duckdb_service import DuckDBService
from services.enhanced_file_storage_service import EnhancedFileStorageService

logger = logging.getLogger(__name__)

class EnhancedPhotoManagementService:
    """Enhanced photo management with database integration and advanced features"""
    
    def __init__(self, db_service: DuckDBService, file_storage: EnhancedFileStorageService):
        self.db_service = db_service
        self.file_storage = file_storage
        self.upload_folder = 'storage/photos'
        self.allowed_extensions = {'jpg', 'jpeg', 'png', 'heic', 'webp'}
        self.max_file_size = 25 * 1024 * 1024  # 25MB for photos
        self.thumbnail_size = (300, 300)
        self.preview_size = (800, 600)
        
        os.makedirs(self.upload_folder, exist_ok=True)
        os.makedirs(f"{self.upload_folder}/thumbnails", exist_ok=True)
        os.makedirs(f"{self.upload_folder}/previews", exist_ok=True)
    
    def upload_photo(self, file: FileStorage, job_id: str, photo_type: str, 
                    staff_id: str, metadata: Dict = None) -> Dict:
        """Upload photo with comprehensive processing and database storage"""
        try:
            # Validate file
            if not file or not file.filename:
                return {'success': False, 'error': 'No file provided'}
            
            if not self._is_allowed_file(file.filename):
                return {'success': False, 'error': 'Invalid file type. Only JPG, PNG, HEIC, WEBP allowed.'}
            
            # Read file data
            file_data = file.read()
            file.seek(0)  # Reset file pointer
            
            if len(file_data) > self.max_file_size:
                return {'success': False, 'error': f'File too large. Maximum {self.max_file_size // (1024*1024)}MB allowed.'}
            
            # Save temporary file for processing
            temp_filename = f"temp_{uuid.uuid4().hex}_{secure_filename(file.filename)}"
            temp_path = f"storage/temp/{temp_filename}"
            
            with open(temp_path, 'wb') as f:
                f.write(file_data)
            
            # Store file using enhanced storage service
            storage_result = self.file_storage.store_file(
                temp_path, 
                f"photo_{photo_type}",
                metadata or {},
                uploaded_by=staff_id,
                job_id=job_id
            )
            
            # Clean up temp file
            os.remove(temp_path)
            
            if not storage_result['success']:
                return storage_result
            
            # Extract photo metadata and GPS
            photo_metadata = self._extract_photo_metadata(file_data)
            
            # Generate thumbnails and previews
            thumbnail_path, preview_path = self._generate_thumbnails(file_data, storage_result['file_id'])
            
            # Get next sequence order for this job
            sequence_order = self._get_next_sequence_order(job_id, photo_type)
            
            # Create photo documentation record
            photo_id = f"PHOTO_{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}"
            
            with self.db_service.get_connection() as conn:
                # Get file storage ID
                file_storage_id = conn.execute("""
                    SELECT id FROM file_storage WHERE file_id = ?
                """, (storage_result['file_id'],)).fetchone()[0]
                
                # Get next ID for photo documentation
                max_photo_id_result = conn.execute("SELECT COALESCE(MAX(id), 0) + 1 FROM photo_documentation").fetchone()
                next_photo_id = max_photo_id_result[0] if max_photo_id_result else 1
                
                # Insert photo documentation
                conn.execute("""
                    INSERT INTO photo_documentation (
                        id, photo_id, job_id, file_storage_id, photo_type, sequence_order,
                        tags, gps_latitude, gps_longitude, device_info, uploaded_by
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    next_photo_id, photo_id, job_id, file_storage_id, photo_type, sequence_order,
                    json.dumps([]), photo_metadata.get('gps_latitude'), 
                    photo_metadata.get('gps_longitude'), json.dumps(photo_metadata.get('device_info', {})),
                    staff_id
                ))
            
            logger.info(f"Photo uploaded successfully: {photo_id}")
            
            return {
                'success': True,
                'photo_id': photo_id,
                'file_id': storage_result['file_id'],
                'filename': os.path.basename(storage_result['storage_path']),
                'thumbnail_url': f"/storage/photos/thumbnails/{storage_result['file_id']}.jpg",
                'preview_url': f"/storage/photos/previews/{storage_result['file_id']}.jpg",
                'metadata': photo_metadata
            }
            
        except Exception as e:
            logger.error(f"Error uploading photo: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_job_photos(self, job_id: str, photo_type: str = None) -> List[Dict]:
        """Get photos for a job with comprehensive details"""
        try:
            with self.db_service.get_connection() as conn:
                if photo_type:
                    query = """
                        SELECT pd.*, fs.original_name, fs.stored_name, fs.storage_path, 
                               fs.file_size, fs.upload_date, fs.metadata as file_metadata
                        FROM photo_documentation pd
                        JOIN file_storage fs ON pd.file_storage_id = fs.id
                        WHERE pd.job_id = ? AND pd.photo_type = ? AND fs.is_active = TRUE
                        ORDER BY pd.sequence_order, pd.upload_date
                    """
                    params = (job_id, photo_type)
                else:
                    query = """
                        SELECT pd.*, fs.original_name, fs.stored_name, fs.storage_path, 
                               fs.file_size, fs.upload_date, fs.metadata as file_metadata
                        FROM photo_documentation pd
                        JOIN file_storage fs ON pd.file_storage_id = fs.id
                        WHERE pd.job_id = ? AND fs.is_active = TRUE
                        ORDER BY pd.photo_type, pd.sequence_order, pd.upload_date
                    """
                    params = (job_id,)
                
                results = conn.execute(query, params).fetchall()
                
                photos = []
                for result in results:
                    photo_data = dict(zip([col[0] for col in conn.description], result))
                    
                    # Parse JSON fields
                    photo_data['tags'] = json.loads(photo_data['tags']) if photo_data['tags'] else []
                    photo_data['device_info'] = json.loads(photo_data['device_info']) if photo_data['device_info'] else {}
                    photo_data['file_metadata'] = json.loads(photo_data['file_metadata']) if photo_data['file_metadata'] else {}
                    
                    # Add URLs
                    photo_data['file_url'] = f"/storage/photos/{photo_data['stored_name']}"
                    photo_data['thumbnail_url'] = f"/storage/photos/thumbnails/{photo_data['photo_id']}.jpg"
                    photo_data['preview_url'] = f"/storage/photos/previews/{photo_data['photo_id']}.jpg"
                    
                    photos.append(photo_data)
                
                return photos
                
        except Exception as e:
            logger.error(f"Error getting job photos: {e}")
            return []
    
    def get_before_after_comparisons(self, job_id: str) -> List[Dict]:
        """Get before/after photo comparisons with intelligent pairing"""
        try:
            before_photos = self.get_job_photos(job_id, 'before')
            after_photos = self.get_job_photos(job_id, 'after')
            
            comparisons = []
            
            # Smart pairing algorithm
            for before in before_photos:
                best_match = None
                best_score = 0
                
                for after in after_photos:
                    score = self._calculate_pairing_score(before, after)
                    if score > best_score:
                        best_score = score
                        best_match = after
                
                comparison = {
                    'comparison_id': f"COMP_{before['photo_id']}_{best_match['photo_id'] if best_match else 'none'}",
                    'before_photo': before,
                    'after_photo': best_match,
                    'match_score': best_score,
                    'has_gps': bool(before.get('gps_latitude') and before.get('gps_longitude')),
                    'location_match': False
                }
                
                # Check GPS proximity if both photos have coordinates
                if (best_match and before.get('gps_latitude') and after.get('gps_latitude')):
                    distance = self._calculate_gps_distance(
                        before['gps_latitude'], before['gps_longitude'],
                        best_match['gps_latitude'], best_match['gps_longitude']
                    )
                    comparison['location_match'] = distance < 50  # Within 50 meters
                    comparison['gps_distance_meters'] = distance
                
                comparisons.append(comparison)
            
            return comparisons
            
        except Exception as e:
            logger.error(f"Error getting before/after comparisons: {e}")
            return []
    
    def set_cover_photo(self, photo_id: str, job_id: str) -> Dict:
        """Set photo as job cover photo"""
        try:
            with self.db_service.get_connection() as conn:
                # Remove existing cover designation
                conn.execute("""
                    UPDATE photo_documentation 
                    SET is_cover = FALSE, modified_date = ?, modified_by = ?
                    WHERE job_id = ?
                """, (datetime.now(), 'system', job_id))
                
                # Set new cover photo
                result = conn.execute("""
                    UPDATE photo_documentation 
                    SET is_cover = TRUE, modified_date = ?, modified_by = ?
                    WHERE photo_id = ? AND job_id = ?
                """, (datetime.now(), 'system', photo_id, job_id))
                
                if result.rowcount > 0:
                    return {'success': True}
                else:
                    return {'success': False, 'error': 'Photo not found'}
                    
        except Exception as e:
            logger.error(f"Error setting cover photo: {e}")
            return {'success': False, 'error': str(e)}
    
    def add_photo_tags(self, photo_id: str, tags: List[str], staff_id: str) -> Dict:
        """Add tags to photo"""
        try:
            with self.db_service.get_connection() as conn:
                # Get current tags
                current_tags_result = conn.execute("""
                    SELECT tags FROM photo_documentation WHERE photo_id = ?
                """, (photo_id,)).fetchone()
                
                if not current_tags_result:
                    return {'success': False, 'error': 'Photo not found'}
                
                current_tags = json.loads(current_tags_result[0]) if current_tags_result[0] else []
                
                # Add new tags (avoid duplicates)
                updated_tags = list(set(current_tags + tags))
                
                # Update database
                conn.execute("""
                    UPDATE photo_documentation 
                    SET tags = ?, modified_date = ?, modified_by = ?
                    WHERE photo_id = ?
                """, (json.dumps(updated_tags), datetime.now(), staff_id, photo_id))
                
                return {'success': True, 'tags': updated_tags}
                
        except Exception as e:
            logger.error(f"Error adding photo tags: {e}")
            return {'success': False, 'error': str(e)}
    
    def update_photo_notes(self, photo_id: str, notes: str, staff_id: str) -> Dict:
        """Update photo notes"""
        try:
            with self.db_service.get_connection() as conn:
                result = conn.execute("""
                    UPDATE photo_documentation 
                    SET notes = ?, modified_date = ?, modified_by = ?
                    WHERE photo_id = ?
                """, (notes, datetime.now(), staff_id, photo_id))
                
                if result.rowcount > 0:
                    return {'success': True}
                else:
                    return {'success': False, 'error': 'Photo not found'}
                    
        except Exception as e:
            logger.error(f"Error updating photo notes: {e}")
            return {'success': False, 'error': str(e)}
    
    def delete_photo(self, photo_id: str, staff_id: str, hard_delete: bool = False) -> Dict:
        """Delete photo with cascade to file storage"""
        try:
            with self.db_service.get_connection() as conn:
                # Get file storage ID
                file_storage_result = conn.execute("""
                    SELECT file_storage_id FROM photo_documentation WHERE photo_id = ?
                """, (photo_id,)).fetchone()
                
                if not file_storage_result:
                    return {'success': False, 'error': 'Photo not found'}
                
                file_storage_id = file_storage_result[0]
                
                # Get file ID for storage service
                file_id_result = conn.execute("""
                    SELECT file_id FROM file_storage WHERE id = ?
                """, (file_storage_id,)).fetchone()
                
                if file_id_result:
                    # Delete through file storage service
                    delete_result = self.file_storage.delete_file(file_id_result[0], staff_id, hard_delete)
                    
                    if delete_result['success']:
                        # Delete photo documentation record
                        if hard_delete:
                            conn.execute("DELETE FROM photo_documentation WHERE photo_id = ?", (photo_id,))
                        
                        # Clean up thumbnails and previews
                        self._cleanup_photo_files(photo_id)
                        
                        return {'success': True}
                    else:
                        return delete_result
                else:
                    return {'success': False, 'error': 'File not found'}
                    
        except Exception as e:
            logger.error(f"Error deleting photo: {e}")
            return {'success': False, 'error': str(e)}
    
    def get_photo_statistics(self, job_id: str = None) -> Dict:
        """Get comprehensive photo statistics"""
        try:
            with self.db_service.get_connection() as conn:
                if job_id:
                    stats_query = """
                        SELECT pd.photo_type, COUNT(*) as count, SUM(fs.file_size) as total_size
                        FROM photo_documentation pd
                        JOIN file_storage fs ON pd.file_storage_id = fs.id
                        WHERE pd.job_id = ? AND fs.is_active = TRUE
                        GROUP BY pd.photo_type
                    """
                    params = (job_id,)
                else:
                    stats_query = """
                        SELECT pd.photo_type, COUNT(*) as count, SUM(fs.file_size) as total_size
                        FROM photo_documentation pd
                        JOIN file_storage fs ON pd.file_storage_id = fs.id
                        WHERE fs.is_active = TRUE
                        GROUP BY pd.photo_type
                    """
                    params = ()
                
                type_stats = conn.execute(stats_query, params).fetchall()
                
                # Get total counts
                if job_id:
                    total_query = """
                        SELECT COUNT(*) as total_photos, SUM(fs.file_size) as total_size
                        FROM photo_documentation pd
                        JOIN file_storage fs ON pd.file_storage_id = fs.id
                        WHERE pd.job_id = ? AND fs.is_active = TRUE
                    """
                    total_params = (job_id,)
                else:
                    total_query = """
                        SELECT COUNT(*) as total_photos, SUM(fs.file_size) as total_size
                        FROM photo_documentation pd
                        JOIN file_storage fs ON pd.file_storage_id = fs.id
                        WHERE fs.is_active = TRUE
                    """
                    total_params = ()
                
                total_result = conn.execute(total_query, total_params).fetchone()
                
                # Format results
                type_breakdown = {}
                for stat in type_stats:
                    type_breakdown[stat[0]] = {
                        'count': stat[1],
                        'size': stat[2] or 0,
                        'size_formatted': self._format_file_size(stat[2] or 0)
                    }
                
                return {
                    'total_photos': total_result[0] or 0,
                    'total_size': total_result[1] or 0,
                    'total_size_formatted': self._format_file_size(total_result[1] or 0),
                    'type_breakdown': type_breakdown,
                    'job_id': job_id
                }
                
        except Exception as e:
            logger.error(f"Error getting photo statistics: {e}")
            return {
                'total_photos': 0,
                'total_size': 0,
                'type_breakdown': {},
                'job_id': job_id
            }
    
    def _is_allowed_file(self, filename: str) -> bool:
        """Check if file extension is allowed"""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in self.allowed_extensions
    
    def _extract_photo_metadata(self, file_data: bytes) -> Dict:
        """Extract metadata from photo including GPS and device info"""
        try:
            # Save temp file for PIL processing
            temp_path = f"storage/temp/metadata_temp_{uuid.uuid4().hex}.jpg"
            with open(temp_path, 'wb') as f:
                f.write(file_data)
            
            metadata = {
                'width': None,
                'height': None,
                'gps_latitude': None,
                'gps_longitude': None,
                'device_info': {},
                'datetime_taken': None,
                'orientation': None
            }
            
            try:
                with Image.open(temp_path) as img:
                    metadata['width'], metadata['height'] = img.size
                    
                    # Extract EXIF data
                    exifdata = img.getexif()
                    if exifdata:
                        for tag_id in exifdata:
                            tag = ExifTags.TAGS.get(tag_id, tag_id)
                            data = exifdata.get(tag_id)
                            
                            if tag == "DateTime":
                                metadata['datetime_taken'] = str(data)
                            elif tag == "Orientation":
                                metadata['orientation'] = data
                            elif tag == "Make":
                                metadata['device_info']['make'] = str(data)
                            elif tag == "Model":
                                metadata['device_info']['model'] = str(data)
                            elif tag == "Software":
                                metadata['device_info']['software'] = str(data)
                        
                        # Extract GPS data
                        gps_info = exifdata.get_ifd(0x8825)  # GPS IFD
                        if gps_info:
                            gps_data = self._extract_gps_data(gps_info)
                            metadata.update(gps_data)
            
            except Exception as e:
                logger.warning(f"Error extracting EXIF data: {e}")
            
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error extracting photo metadata: {e}")
            return {}
    
    def _extract_gps_data(self, gps_info: Dict) -> Dict:
        """Extract GPS coordinates from EXIF GPS data"""
        try:
            def convert_to_degrees(value):
                d, m, s = value
                return d + (m / 60.0) + (s / 3600.0)
            
            gps_data = {}
            
            if 2 in gps_info and 4 in gps_info:  # Latitude and Longitude
                lat = convert_to_degrees(gps_info[2])
                lon = convert_to_degrees(gps_info[4])
                
                # Apply direction (N/S for latitude, E/W for longitude)
                if gps_info.get(1) == 'S':
                    lat = -lat
                if gps_info.get(3) == 'W':
                    lon = -lon
                
                gps_data['gps_latitude'] = lat
                gps_data['gps_longitude'] = lon
            
            return gps_data
            
        except Exception as e:
            logger.warning(f"Error extracting GPS data: {e}")
            return {}
    
    def _generate_thumbnails(self, file_data: bytes, file_id: str) -> Tuple[str, str]:
        """Generate thumbnail and preview images"""
        try:
            # Save temp file for PIL processing
            temp_path = f"storage/temp/thumb_temp_{uuid.uuid4().hex}.jpg"
            with open(temp_path, 'wb') as f:
                f.write(file_data)
            
            thumbnail_path = f"storage/photos/thumbnails/{file_id}.jpg"
            preview_path = f"storage/photos/previews/{file_id}.jpg"
            
            with Image.open(temp_path) as img:
                # Convert to RGB if necessary
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                
                # Generate thumbnail
                img_thumb = img.copy()
                img_thumb.thumbnail(self.thumbnail_size, Image.Resampling.LANCZOS)
                img_thumb.save(thumbnail_path, 'JPEG', quality=85)
                
                # Generate preview
                img_preview = img.copy()
                img_preview.thumbnail(self.preview_size, Image.Resampling.LANCZOS)
                img_preview.save(preview_path, 'JPEG', quality=90)
            
            # Clean up temp file
            os.remove(temp_path)
            
            return thumbnail_path, preview_path
            
        except Exception as e:
            logger.error(f"Error generating thumbnails: {e}")
            return None, None
    
    def _get_next_sequence_order(self, job_id: str, photo_type: str) -> int:
        """Get next sequence order for photo type in job"""
        try:
            with self.db_service.get_connection() as conn:
                result = conn.execute("""
                    SELECT MAX(sequence_order) FROM photo_documentation 
                    WHERE job_id = ? AND photo_type = ?
                """, (job_id, photo_type)).fetchone()
                
                return (result[0] or 0) + 1
                
        except Exception as e:
            logger.error(f"Error getting sequence order: {e}")
            return 1
    
    def _calculate_pairing_score(self, before_photo: Dict, after_photo: Dict) -> float:
        """Calculate how well two photos match for before/after pairing"""
        score = 0.0
        
        # Time proximity (within reasonable work period)
        try:
            before_time = datetime.fromisoformat(before_photo['upload_date'])
            after_time = datetime.fromisoformat(after_photo['upload_date'])
            time_diff = abs((after_time - before_time).total_seconds())
            
            # Score based on time proximity (prefer within same day)
            if time_diff < 3600:  # 1 hour
                score += 0.5
            elif time_diff < 86400:  # 1 day
                score += 0.3
            elif time_diff < 604800:  # 1 week
                score += 0.1
        except:
            pass
        
        # GPS proximity
        if (before_photo.get('gps_latitude') and after_photo.get('gps_latitude')):
            distance = self._calculate_gps_distance(
                before_photo['gps_latitude'], before_photo['gps_longitude'],
                after_photo['gps_latitude'], after_photo['gps_longitude']
            )
            
            if distance < 10:  # Very close (same spot)
                score += 0.4
            elif distance < 50:  # Close (same area)
                score += 0.2
        
        # Sequence order proximity
        before_seq = before_photo.get('sequence_order', 0)
        after_seq = after_photo.get('sequence_order', 0)
        seq_diff = abs(before_seq - after_seq)
        
        if seq_diff <= 1:
            score += 0.1
        
        return score
    
    def _calculate_gps_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two GPS coordinates in meters"""
        try:
            import math
            
            # Convert to radians
            lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
            
            # Haversine formula
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
            c = 2 * math.asin(math.sqrt(a))
            
            # Earth radius in meters
            r = 6371000
            
            return c * r
            
        except Exception as e:
            logger.error(f"Error calculating GPS distance: {e}")
            return float('inf')
    
    def _cleanup_photo_files(self, photo_id: str):
        """Clean up thumbnail and preview files"""
        try:
            thumbnail_path = f"storage/photos/thumbnails/{photo_id}.jpg"
            preview_path = f"storage/photos/previews/{photo_id}.jpg"
            
            if os.path.exists(thumbnail_path):
                os.remove(thumbnail_path)
            if os.path.exists(preview_path):
                os.remove(preview_path)
                
        except Exception as e:
            logger.error(f"Error cleaning up photo files: {e}")
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format"""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB"]
        i = 0
        size = float(size_bytes)
        
        while size >= 1024.0 and i < len(size_names) - 1:
            size /= 1024.0
            i += 1
        
        return f"{size:.1f} {size_names[i]}"

# Initialize service
enhanced_photo_management = None

def get_enhanced_photo_management():
    """Get or create enhanced photo management service"""
    global enhanced_photo_management
    if enhanced_photo_management is None:
        from services.duckdb_service import DuckDBService
        from services.enhanced_file_storage_service import get_enhanced_file_storage
        
        db_service = DuckDBService('business_platform.duckdb')
        file_storage = get_enhanced_file_storage()
        enhanced_photo_management = EnhancedPhotoManagementService(db_service, file_storage)
    return enhanced_photo_management