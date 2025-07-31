
"""
Image Scraper Routes for IndoorComfortHSV
API endpoints for scraping, managing, and viewing scraped images
"""

from flask import Blueprint, request, jsonify, render_template, send_file
from services.image_scraper_service import get_image_scraper_service
import logging
from pathlib import Path

# Create blueprint
scraper_bp = Blueprint('scraper', __name__)
logger = logging.getLogger(__name__)

@scraper_bp.route('/scraper')
def scraper_dashboard():
    """Image scraper dashboard"""
    try:
        scraper_service = get_image_scraper_service()
        summary = scraper_service.get_scraped_images_summary()
        return render_template('admin/scraper_dashboard.html', summary=summary)
    except Exception as e:
        logger.error(f"Error loading scraper dashboard: {e}")
        return render_template('admin/scraper_dashboard.html', 
                             summary={'total_images': 0, 'total_size': 0, 'images': []},
                             error=str(e))

@scraper_bp.route('/api/scraper/scrape-all', methods=['POST'])
def scrape_all_images():
    """Scrape all images from IndoorComfortHSV website"""
    try:
        scraper_service = get_image_scraper_service()
        results = scraper_service.scrape_all_images()
        
        return jsonify({
            'success': results['success'],
            'message': f"Scraping completed. Downloaded: {results['downloaded_images']}, Failed: {results['failed_downloads']}",
            'data': results
        })
        
    except Exception as e:
        logger.error(f"Error in scrape_all_images: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@scraper_bp.route('/api/scraper/scrape-page', methods=['POST'])
def scrape_specific_page():
    """Scrape images from a specific page"""
    try:
        data = request.get_json()
        page_path = data.get('page_path', '/')
        
        scraper_service = get_image_scraper_service()
        results = scraper_service.scrape_specific_page(page_path)
        
        return jsonify({
            'success': results['success'],
            'message': f"Page scraping completed. Downloaded: {results['downloaded_images']} images",
            'data': results
        })
        
    except Exception as e:
        logger.error(f"Error in scrape_specific_page: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@scraper_bp.route('/api/scraper/summary')
def get_scraper_summary():
    """Get summary of scraped images"""
    try:
        scraper_service = get_image_scraper_service()
        summary = scraper_service.get_scraped_images_summary()
        
        return jsonify({
            'success': True,
            'data': summary
        })
        
    except Exception as e:
        logger.error(f"Error getting scraper summary: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@scraper_bp.route('/api/scraper/clear', methods=['POST'])
def clear_scraped_images():
    """Clear all scraped images"""
    try:
        scraper_service = get_image_scraper_service()
        result = scraper_service.clear_scraped_images()
        
        return jsonify({
            'success': result['success'],
            'message': result.get('message', 'Images cleared'),
            'error': result.get('error')
        })
        
    except Exception as e:
        logger.error(f"Error clearing scraped images: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@scraper_bp.route('/scraped-image/<filename>')
def serve_scraped_image(filename):
    """Serve scraped image file"""
    try:
        scraper_service = get_image_scraper_service()
        image_path = scraper_service.storage_path / filename
        
        if image_path.exists() and image_path.is_file():
            return send_file(str(image_path))
        else:
            return "Image not found", 404
            
    except Exception as e:
        logger.error(f"Error serving scraped image {filename}: {e}")
        return "Error serving image", 500

@scraper_bp.route('/api/scraper/download-image', methods=['POST'])
def download_specific_image():
    """Download a specific image by URL"""
    try:
        data = request.get_json()
        image_url = data.get('image_url')
        alt_text = data.get('alt_text', '')
        
        if not image_url:
            return jsonify({
                'success': False,
                'error': 'Image URL is required'
            }), 400
        
        scraper_service = get_image_scraper_service()
        result = scraper_service._download_image(image_url, alt_text)
        
        return jsonify({
            'success': result['success'],
            'message': 'Image downloaded successfully' if result['success'] else 'Failed to download image',
            'data': result
        })
        
    except Exception as e:
        logger.error(f"Error downloading specific image: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500
