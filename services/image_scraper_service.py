import os
import requests
import time
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from PIL import Image
import logging

logger = logging.getLogger(__name__)

class ImageScraperService:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.base_url = "https://indoorcomforthsv.com"
        self.images_dir = "static/images/scraped"
        
        # Create images directory if it doesn't exist
        os.makedirs(self.images_dir, exist_ok=True)
        
    def scrape_website_images(self):
        """Scrape images from the IndoorComfortHSV.com website"""
        try:
            logger.info(f"Starting image scraping from {self.base_url}")
            
            # Get the main page
            response = self.session.get(self.base_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all image elements
            img_tags = soup.find_all('img')
            
            scraped_images = []
            
            for img in img_tags:
                # Get image source
                img_src = img.get('src') or img.get('data-src') or img.get('data-lazy-src')
                
                if not img_src:
                    continue
                    
                # Convert relative URLs to absolute
                img_url = urljoin(self.base_url, img_src)
                
                # Get alt text for filename
                alt_text = img.get('alt', '')
                
                # Download and save the image
                saved_path = self.download_image(img_url, alt_text)
                
                if saved_path:
                    scraped_images.append({
                        'original_url': img_url,
                        'local_path': saved_path,
                        'alt_text': alt_text,
                        'filename': os.path.basename(saved_path)
                    })
                    
                # Be respectful - add small delay
                time.sleep(0.5)
                
            logger.info(f"Successfully scraped {len(scraped_images)} images")
            return scraped_images
            
        except Exception as e:
            logger.error(f"Error scraping images: {str(e)}")
            return []
    
    def download_image(self, img_url, alt_text=""):
        """Download and save an individual image"""
        try:
            # Skip data URLs and invalid URLs
            if img_url.startswith('data:') or not img_url.startswith('http'):
                return None
                
            response = self.session.get(img_url, timeout=10, stream=True)
            response.raise_for_status()
            
            # Check if it's actually an image
            content_type = response.headers.get('content-type', '')
            if not content_type.startswith('image/'):
                return None
                
            # Generate filename
            parsed_url = urlparse(img_url)
            original_filename = os.path.basename(parsed_url.path)
            
            # Clean up alt text for filename if original filename is not descriptive
            if alt_text and (not original_filename or len(original_filename) < 5):
                # Clean alt text to make it filename-safe
                clean_alt = "".join(c for c in alt_text if c.isalnum() or c in (' ', '-', '_')).rstrip()
                clean_alt = clean_alt.replace(' ', '_').lower()[:50]  # Limit length
                
                # Get extension from content type
                ext_map = {
                    'image/jpeg': '.jpg',
                    'image/jpg': '.jpg', 
                    'image/png': '.png',
                    'image/gif': '.gif',
                    'image/webp': '.webp',
                    'image/svg+xml': '.svg'
                }
                ext = ext_map.get(content_type, '.jpg')
                filename = f"{clean_alt}{ext}"
            else:
                filename = original_filename if original_filename else 'image.jpg'
                
            # Ensure unique filename
            counter = 1
            base_filename = filename
            while os.path.exists(os.path.join(self.images_dir, filename)):
                name, ext = os.path.splitext(base_filename)
                filename = f"{name}_{counter}{ext}"
                counter += 1
                
            file_path = os.path.join(self.images_dir, filename)
            
            # Save the image
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                    
            # Optimize image if it's too large
            self.optimize_image(file_path)
            
            logger.info(f"Downloaded image: {filename}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error downloading image {img_url}: {str(e)}")
            return None
    
    def optimize_image(self, file_path, max_width=1200, max_height=800, quality=85):
        """Optimize image size and quality"""
        try:
            with Image.open(file_path) as img:
                # Convert to RGB if necessary
                if img.mode in ('RGBA', 'LA', 'P'):
                    img = img.convert('RGB')
                    
                # Resize if too large
                if img.width > max_width or img.height > max_height:
                    img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
                    
                # Save optimized version
                if file_path.lower().endswith(('.jpg', '.jpeg')):
                    img.save(file_path, 'JPEG', quality=quality, optimize=True)
                elif file_path.lower().endswith('.png'):
                    img.save(file_path, 'PNG', optimize=True)
                    
        except Exception as e:
            logger.error(f"Error optimizing image {file_path}: {str(e)}")
    
    def get_hero_images(self):
        """Get specifically hero/banner images from the website"""
        try:
            response = self.session.get(self.base_url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            hero_images = []
            
            # Look for hero sections, banners, or large images
            hero_selectors = [
                'section[class*="hero"]',
                'div[class*="banner"]', 
                'div[class*="hero"]',
                'header[class*="hero"]',
                '.hero',
                '.banner',
                '[class*="jumbotron"]'
            ]
            
            for selector in hero_selectors:
                hero_sections = soup.select(selector)
                for section in hero_sections:
                    imgs = section.find_all('img')
                    for img in imgs:
                        img_src = img.get('src') or img.get('data-src')
                        if img_src:
                            img_url = urljoin(self.base_url, img_src)
                            alt_text = img.get('alt', 'hero_image')
                            saved_path = self.download_image(img_url, f"hero_{alt_text}")
                            if saved_path:
                                hero_images.append({
                                    'original_url': img_url,
                                    'local_path': saved_path,
                                    'alt_text': alt_text,
                                    'type': 'hero'
                                })
                                
            return hero_images
            
        except Exception as e:
            logger.error(f"Error getting hero images: {str(e)}")
            return []
    
    def get_service_images(self):
        """Get service-related images"""
        try:
            service_pages = [
                f"{self.base_url}/services",
                f"{self.base_url}/hvac",
                f"{self.base_url}/air-conditioning", 
                f"{self.base_url}/heating",
                f"{self.base_url}/indoor-air-quality"
            ]
            
            service_images = []
            
            for page_url in service_pages:
                try:
                    response = self.session.get(page_url, timeout=10)
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        imgs = soup.find_all('img')
                        
                        for img in imgs:
                            img_src = img.get('src') or img.get('data-src')
                            if img_src:
                                img_url = urljoin(self.base_url, img_src)
                                alt_text = img.get('alt', 'service_image')
                                saved_path = self.download_image(img_url, f"service_{alt_text}")
                                if saved_path:
                                    service_images.append({
                                        'original_url': img_url,
                                        'local_path': saved_path,
                                        'alt_text': alt_text,
                                        'type': 'service'
                                    })
                except Exception as e:
                    logger.error(f"Error scraping {page_url}: {str(e)}")
                    continue
                    
                time.sleep(1)  # Be respectful
                
            return service_images
            
        except Exception as e:
            logger.error(f"Error getting service images: {str(e)}")
            return []
    
    def get_scraped_images_inventory(self):
        """Get inventory of all scraped images"""
        inventory = []
        
        if os.path.exists(self.images_dir):
            for filename in os.listdir(self.images_dir):
                if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp')):
                    file_path = os.path.join(self.images_dir, filename)
                    file_stats = os.stat(file_path)
                    
                    inventory.append({
                        'filename': filename,
                        'path': file_path,
                        'url_path': f'/static/images/scraped/{filename}',
                        'size_bytes': file_stats.st_size,
                        'size_mb': round(file_stats.st_size / (1024 * 1024), 2),
                        'modified': time.ctime(file_stats.st_mtime)
                    })
                    
        return sorted(inventory, key=lambda x: x['modified'], reverse=True)