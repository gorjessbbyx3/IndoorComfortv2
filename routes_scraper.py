from flask import Blueprint, render_template, jsonify, request, flash, redirect, url_for
from services.image_scraper_service import ImageScraperService
import logging

logger = logging.getLogger(__name__)

scraper_bp = Blueprint('scraper', __name__)

@scraper_bp.route('/admin/scraper')
def image_scraper_dashboard():
    """Image scraper dashboard for admins"""
    try:
        scraper = ImageScraperService()
        existing_images = scraper.get_scraped_images_inventory()
        
        return render_template('admin/image_scraper.html', 
                             existing_images=existing_images,
                             total_images=len(existing_images))
    except Exception as e:
        logger.error(f"Error loading scraper dashboard: {str(e)}")
        flash('Error loading image scraper dashboard', 'error')
        return redirect(url_for('admin.dashboard'))

@scraper_bp.route('/api/scrape-images', methods=['POST'])
def scrape_images():
    """API endpoint to trigger image scraping"""
    try:
        data = request.get_json() or {}
        scrape_type = data.get('type', 'all')  # 'all', 'hero', 'service'
        
        scraper = ImageScraperService()
        
        scraped_images = []
        
        if scrape_type == 'all':
            scraped_images = scraper.scrape_website_images()
        elif scrape_type == 'hero':
            scraped_images = scraper.get_hero_images()
        elif scrape_type == 'service':
            scraped_images = scraper.get_service_images()
        else:
            return jsonify({
                'success': False,
                'error': 'Invalid scrape type. Use: all, hero, or service'
            }), 400
            
        return jsonify({
            'success': True,
            'scraped_count': len(scraped_images),
            'images': scraped_images,
            'message': f'Successfully scraped {len(scraped_images)} images from IndoorComfortHSV.com'
        })
        
    except Exception as e:
        logger.error(f"Error scraping images: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@scraper_bp.route('/api/scraped-images')
def get_scraped_images():
    """Get list of all scraped images"""
    try:
        scraper = ImageScraperService()
        images = scraper.get_scraped_images_inventory()
        
        return jsonify({
            'success': True,
            'images': images,
            'total': len(images)
        })
        
    except Exception as e:
        logger.error(f"Error getting scraped images: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@scraper_bp.route('/api/scrape-single-image', methods=['POST'])
def scrape_single_image():
    """Scrape a single image from a URL"""
    try:
        data = request.get_json() or {}
        image_url = data.get('url')
        alt_text = data.get('alt_text', '')
        
        if not image_url:
            return jsonify({
                'success': False,
                'error': 'Image URL is required'
            }), 400
            
        scraper = ImageScraperService()
        saved_path = scraper.download_image(image_url, alt_text)
        
        if saved_path:
            return jsonify({
                'success': True,
                'message': 'Image downloaded successfully',
                'local_path': saved_path,
                'url_path': f'/static/images/scraped/{saved_path.split("/")[-1]}'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to download image'
            }), 400
            
    except Exception as e:
        logger.error(f"Error scraping single image: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500