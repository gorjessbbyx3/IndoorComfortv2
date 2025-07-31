
"""
Image Scraper Service for IndoorComfortHSV
Scrapes images from https://www.indoorcomforthsv.com with proper handling and storage
"""

import os
import requests
from bs4 import BeautifulSoup
import logging
from urllib.parse import urljoin, urlparse
from pathlib import Path
import hashlib
from datetime import datetime
from typing import Dict, List, Optional
import time

logger = logging.getLogger(__name__)

class ImageScraperService:
    """Service to scrape images from IndoorComfortHSV website"""
    
    def __init__(self):
        self.base_url = "https://www.indoorcomforthsv.com"
        self.storage_path = Path("storage/scraped_images")
        self.allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg'}
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        
        # Create storage directory
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def scrape_all_images(self) -> Dict:
        """Scrape all images from the website"""
        try:
            results = {
                'success': True,
                'total_images': 0,
                'downloaded_images': 0,
                'failed_downloads': 0,
                'images': [],
                'errors': []
            }
            
            # Get main page content
            logger.info(f"Scraping images from {self.base_url}")
            response = self.session.get(self.base_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all images
            image_tags = soup.find_all('img')
            results['total_images'] = len(image_tags)
            
            logger.info(f"Found {len(image_tags)} image tags")
            
            for img_tag in image_tags:
                try:
                    # Get image source
                    img_src = img_tag.get('src') or img_tag.get('data-src')
                    if not img_src:
                        continue
                    
                    # Convert relative URLs to absolute
                    img_url = urljoin(self.base_url, img_src)
                    
                    # Get alt text and other metadata
                    alt_text = img_tag.get('alt', '')
                    title = img_tag.get('title', '')
                    img_class = img_tag.get('class', [])
                    
                    # Download and save image
                    download_result = self._download_image(img_url, alt_text, title, img_class)
                    
                    if download_result['success']:
                        results['downloaded_images'] += 1
                        results['images'].append(download_result)
                    else:
                        results['failed_downloads'] += 1
                        results['errors'].append(f"Failed to download {img_url}: {download_result.get('error', 'Unknown error')}")
                    
                    # Be respectful - small delay between downloads
                    time.sleep(0.5)
                    
                except Exception as e:
                    logger.error(f"Error processing image tag: {e}")
                    results['failed_downloads'] += 1
                    results['errors'].append(f"Error processing image: {str(e)}")
            
            # Also scrape CSS background images
            css_images = self._scrape_css_images(soup)
            results['images'].extend(css_images)
            results['downloaded_images'] += len(css_images)
            
            logger.info(f"Scraping completed. Downloaded: {results['downloaded_images']}, Failed: {results['failed_downloads']}")
            return results
            
        except Exception as e:
            logger.error(f"Error scraping images: {e}")
            return {
                'success': False,
                'error': str(e),
                'total_images': 0,
                'downloaded_images': 0,
                'failed_downloads': 0,
                'images': [],
                'errors': [str(e)]
            }
    
    def scrape_specific_page(self, page_path: str) -> Dict:
        """Scrape images from a specific page"""
        try:
            full_url = urljoin(self.base_url, page_path)
            logger.info(f"Scraping images from {full_url}")
            
            response = self.session.get(full_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            results = {
                'success': True,
                'page_url': full_url,
                'total_images': 0,
                'downloaded_images': 0,
                'images': [],
                'errors': []
            }
            
            # Find all images on this page
            image_tags = soup.find_all('img')
            results['total_images'] = len(image_tags)
            
            for img_tag in image_tags:
                try:
                    img_src = img_tag.get('src') or img_tag.get('data-src')
                    if not img_src:
                        continue
                    
                    img_url = urljoin(full_url, img_src)
                    alt_text = img_tag.get('alt', '')
                    title = img_tag.get('title', '')
                    img_class = img_tag.get('class', [])
                    
                    download_result = self._download_image(img_url, alt_text, title, img_class)
                    
                    if download_result['success']:
                        results['downloaded_images'] += 1
                        results['images'].append(download_result)
                    else:
                        results['errors'].append(f"Failed to download {img_url}: {download_result.get('error', 'Unknown error')}")
                    
                    time.sleep(0.5)
                    
                except Exception as e:
                    results['errors'].append(f"Error processing image: {str(e)}")
            
            return results
            
        except Exception as e:
            logger.error(f"Error scraping page {page_path}: {e}")
            return {
                'success': False,
                'error': str(e),
                'page_url': page_path,
                'images': [],
                'errors': [str(e)]
            }
    
    def _download_image(self, img_url: str, alt_text: str = '', title: str = '', img_class: List = None) -> Dict:
        """Download and save individual image"""
        try:
            # Parse URL to get filename
            parsed_url = urlparse(img_url)
            original_filename = os.path.basename(parsed_url.path)
            
            # Check if it's a valid image extension
            file_ext = Path(original_filename).suffix.lower()
            if file_ext not in self.allowed_extensions:
                return {'success': False, 'error': f'Invalid image extension: {file_ext}'}
            
            # Download image
            response = self.session.get(img_url, timeout=30)
            response.raise_for_status()
            
            # Generate unique filename
            content_hash = hashlib.md5(response.content).hexdigest()[:8]
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Clean filename
            clean_filename = self._clean_filename(original_filename)
            unique_filename = f"{timestamp}_{content_hash}_{clean_filename}"
            
            # Save file
            file_path = self.storage_path / unique_filename
            with open(file_path, 'wb') as f:
                f.write(response.content)
            
            # Create metadata
            metadata = {
                'success': True,
                'original_url': img_url,
                'original_filename': original_filename,
                'saved_filename': unique_filename,
                'file_path': str(file_path),
                'file_size': len(response.content),
                'alt_text': alt_text,
                'title': title,
                'css_classes': img_class or [],
                'content_type': response.headers.get('content-type', ''),
                'download_date': datetime.now().isoformat(),
                'content_hash': content_hash
            }
            
            logger.info(f"Downloaded image: {unique_filename} ({len(response.content)} bytes)")
            return metadata
            
        except Exception as e:
            logger.error(f"Error downloading image {img_url}: {e}")
            return {'success': False, 'error': str(e), 'original_url': img_url}
    
    def _scrape_css_images(self, soup: BeautifulSoup) -> List[Dict]:
        """Scrape background images from CSS"""
        css_images = []
        
        try:
            # Look for inline styles with background-image
            elements_with_bg = soup.find_all(attrs={'style': True})
            
            for element in elements_with_bg:
                style = element.get('style', '')
                if 'background-image' in style:
                    # Extract URL from background-image: url('...')
                    import re
                    url_match = re.search(r'background-image:\s*url\(["\']?([^"\')]+)["\']?\)', style)
                    if url_match:
                        bg_url = url_match.group(1)
                        full_url = urljoin(self.base_url, bg_url)
                        
                        download_result = self._download_image(full_url, 'CSS Background Image', '', ['css-background'])
                        if download_result['success']:
                            css_images.append(download_result)
            
            # Look for CSS files and parse them
            css_links = soup.find_all('link', {'rel': 'stylesheet'})
            for css_link in css_links:
                href = css_link.get('href')
                if href:
                    css_url = urljoin(self.base_url, href)
                    css_bg_images = self._parse_css_file(css_url)
                    css_images.extend(css_bg_images)
            
        except Exception as e:
            logger.error(f"Error scraping CSS images: {e}")
        
        return css_images
    
    def _parse_css_file(self, css_url: str) -> List[Dict]:
        """Parse CSS file for background images"""
        css_images = []
        
        try:
            response = self.session.get(css_url, timeout=30)
            response.raise_for_status()
            
            css_content = response.text
            
            # Find all background-image URLs
            import re
            url_pattern = r'background-image:\s*url\(["\']?([^"\')]+)["\']?\)'
            matches = re.findall(url_pattern, css_content)
            
            for match in matches:
                full_url = urljoin(css_url, match)
                download_result = self._download_image(full_url, 'CSS Background Image', '', ['css-background'])
                if download_result['success']:
                    css_images.append(download_result)
                
                time.sleep(0.2)  # Small delay
                
        except Exception as e:
            logger.error(f"Error parsing CSS file {css_url}: {e}")
        
        return css_images
    
    def _clean_filename(self, filename: str) -> str:
        """Clean filename for safe storage"""
        # Remove unsafe characters
        unsafe_chars = '<>:"/\\|?*'
        for char in unsafe_chars:
            filename = filename.replace(char, '_')
        
        # Limit length
        if len(filename) > 100:
            name, ext = os.path.splitext(filename)
            filename = name[:96] + ext
        
        return filename
    
    def get_scraped_images_summary(self) -> Dict:
        """Get summary of scraped images"""
        try:
            images_path = Path(self.storage_path)
            if not images_path.exists():
                return {'total_images': 0, 'total_size': 0, 'images': []}
            
            images = []
            total_size = 0
            
            for image_file in images_path.iterdir():
                if image_file.is_file():
                    file_stats = image_file.stat()
                    images.append({
                        'filename': image_file.name,
                        'size': file_stats.st_size,
                        'modified': datetime.fromtimestamp(file_stats.st_mtime).isoformat(),
                        'path': str(image_file)
                    })
                    total_size += file_stats.st_size
            
            # Sort by modification date, newest first
            images.sort(key=lambda x: x['modified'], reverse=True)
            
            return {
                'total_images': len(images),
                'total_size': total_size,
                'total_size_formatted': self._format_file_size(total_size),
                'images': images
            }
            
        except Exception as e:
            logger.error(f"Error getting scraped images summary: {e}")
            return {'error': str(e), 'total_images': 0, 'total_size': 0, 'images': []}
    
    def clear_scraped_images(self) -> Dict:
        """Clear all scraped images"""
        try:
            import shutil
            
            if self.storage_path.exists():
                shutil.rmtree(self.storage_path)
                self.storage_path.mkdir(parents=True, exist_ok=True)
            
            return {'success': True, 'message': 'All scraped images cleared'}
            
        except Exception as e:
            logger.error(f"Error clearing scraped images: {e}")
            return {'success': False, 'error': str(e)}
    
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

# Global instance
image_scraper_service = None

def get_image_scraper_service():
    """Get or create image scraper service"""
    global image_scraper_service
    if image_scraper_service is None:
        image_scraper_service = ImageScraperService()
    return image_scraper_service
