#!/usr/bin/env python3
"""
Staff Image Scraper - Extract staff photos from meet the team pages
"""

import requests
import os
import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from PIL import Image
import trafilatura
import time

class StaffImageScraper:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        # Create directories for storing images and data
        self.images_dir = "staff_images"
        self.data_dir = "staff_data"
        os.makedirs(self.images_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)

    def find_team_page(self):
        """Try to find the team/about page automatically"""
        common_team_paths = [
            '/team', '/about/team', '/meet-the-team', '/our-team', 
            '/staff', '/about-us', '/about', '/people', '/leadership'
        ]
        
        for path in common_team_paths:
            test_url = urljoin(self.base_url, path)
            try:
                response = self.session.get(test_url, timeout=10)
                if response.status_code == 200:
                    # Check if this looks like a team page
                    content = response.text.lower()
                    team_keywords = ['team', 'staff', 'meet', 'about us', 'leadership', 'our people']
                    if any(keyword in content for keyword in team_keywords):
                        print(f"Found potential team page: {test_url}")
                        return test_url
            except requests.RequestException:
                continue
        
        return None

    def scrape_staff_images(self, team_url=None):
        """Scrape staff images from the team page"""
        if not team_url:
            team_url = self.find_team_page()
            if not team_url:
                print("Could not find team page automatically. Please provide the URL.")
                return []

        print(f"Scraping staff images from: {team_url}")
        
        try:
            response = self.session.get(team_url, timeout=15)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"Error fetching page: {e}")
            return []

        soup = BeautifulSoup(response.content, 'html.parser')
        staff_data = []
        
        # Look for staff images using various selectors
        image_selectors = [
            'img[alt*="staff"]', 'img[alt*="team"]', 'img[alt*="employee"]',
            '.staff img', '.team img', '.member img', '.employee img',
            '.bio img', '.profile img', '.person img', '.about img',
            'img[src*="staff"]', 'img[src*="team"]', 'img[src*="employee"]',
            'img[src*="profile"]', 'img[src*="bio"]', 'img[src*="headshot"]'
        ]
        
        found_images = set()
        
        for selector in image_selectors:
            images = soup.select(selector)
            for img in images:
                img_src = img.get('src') or img.get('data-src')
                if img_src and isinstance(img_src, str):
                    # Convert relative URLs to absolute
                    img_url = urljoin(team_url, img_src)
                    
                    # Skip duplicates and non-relevant images
                    if (img_url not in found_images and 
                        not any(skip in img_url.lower() for skip in ['logo', 'icon', 'banner', 'bg', 'background'])):
                        
                        found_images.add(img_url)
                        
                        # Extract staff info
                        staff_info = self.extract_staff_info(img, soup)
                        staff_info['image_url'] = img_url
                        staff_info['image_alt'] = img.get('alt', '')
                        
                        staff_data.append(staff_info)

        # Also look for background images in CSS
        self.find_background_images(soup, team_url, staff_data)
        
        # Download the images
        self.download_staff_images(staff_data)
        
        # Save staff data
        self.save_staff_data(staff_data)
        
        return staff_data

    def extract_staff_info(self, img_element, soup):
        """Extract staff name and title from surrounding HTML"""
        staff_info = {'name': '', 'title': '', 'bio': ''}
        
        # Look for name and title in parent elements
        parent = img_element.parent
        for _ in range(3):  # Check up to 3 parent levels
            if parent:
                # Look for text that might be a name or title
                text_elements = parent.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'span', 'div'])
                for element in text_elements:
                    text = element.get_text(strip=True)
                    if text and len(text) < 100:  # Reasonable length for name/title
                        if not staff_info['name'] and self.looks_like_name(text):
                            staff_info['name'] = text
                        elif not staff_info['title'] and self.looks_like_title(text):
                            staff_info['title'] = text
                
                parent = parent.parent
            else:
                break
                
        return staff_info

    def looks_like_name(self, text):
        """Check if text looks like a person's name"""
        words = text.split()
        return (len(words) >= 2 and len(words) <= 4 and 
                all(word.isalpha() or word.replace('.', '').isalpha() for word in words) and
                not any(common in text.lower() for common in ['team', 'staff', 'about', 'contact', 'services']))

    def looks_like_title(self, text):
        """Check if text looks like a job title"""
        title_keywords = ['manager', 'director', 'ceo', 'president', 'vice', 'senior', 'junior', 
                         'lead', 'head', 'chief', 'officer', 'specialist', 'coordinator', 
                         'supervisor', 'administrator', 'technician', 'engineer', 'developer']
        return any(keyword in text.lower() for keyword in title_keywords)

    def find_background_images(self, soup, base_url, staff_data):
        """Look for staff images used as CSS background images"""
        style_tags = soup.find_all('style')
        for style in style_tags:
            content = style.string or ''
            # Simple regex to find background-image URLs
            import re
            bg_images = re.findall(r'background-image:\s*url\(["\']?([^)]+)["\']?\)', content)
            for img_url in bg_images:
                if any(keyword in img_url.lower() for keyword in ['staff', 'team', 'profile', 'headshot']):
                    full_url = urljoin(base_url, img_url)
                    staff_data.append({
                        'name': 'Unknown',
                        'title': 'Unknown',
                        'bio': '',
                        'image_url': full_url,
                        'image_alt': 'Background image'
                    })

    def download_staff_images(self, staff_data):
        """Download all staff images"""
        for i, staff in enumerate(staff_data):
            try:
                img_url = staff['image_url']
                response = self.session.get(img_url, timeout=10)
                response.raise_for_status()
                
                # Get file extension
                parsed_url = urlparse(img_url)
                ext = os.path.splitext(parsed_url.path)[1] or '.jpg'
                
                # Create filename
                name_part = staff['name'].replace(' ', '_').replace('/', '_') if staff['name'] else f'staff_{i+1}'
                filename = f"{name_part}{ext}"
                filepath = os.path.join(self.images_dir, filename)
                
                # Save image
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                staff['local_file'] = filepath
                print(f"Downloaded: {filename}")
                
                # Small delay to be respectful
                time.sleep(0.5)
                
            except Exception as e:
                print(f"Error downloading {staff['image_url']}: {e}")
                staff['local_file'] = None

    def save_staff_data(self, staff_data):
        """Save staff data to JSON file"""
        output_file = os.path.join(self.data_dir, 'staff_data.json')
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(staff_data, f, indent=2, ensure_ascii=False)
        print(f"Staff data saved to: {output_file}")

    def get_website_info(self, url):
        """Get general website information using trafilatura"""
        try:
            downloaded = trafilatura.fetch_url(url)
            text = trafilatura.extract(downloaded)
            return text
        except Exception as e:
            print(f"Error extracting website info: {e}")
            return None


def main():
    print("Staff Image Scraper")
    print("==================")
    
    # Get URL from user input
    url = input("Enter the website URL (or team page URL): ").strip()
    if not url:
        url = "https://indoorcomforthsv.com"  # Default for testing
    
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    scraper = StaffImageScraper(url)
    
    # Ask if user has specific team page URL
    team_url = input("Enter specific team page URL (or press Enter to auto-detect): ").strip()
    if team_url and not team_url.startswith(('http://', 'https://')):
        team_url = 'https://' + team_url
    
    # Scrape staff images
    staff_data = scraper.scrape_staff_images(team_url if team_url else None)
    
    print(f"\nScraping complete! Found {len(staff_data)} staff images.")
    print(f"Images saved in: {scraper.images_dir}/")
    print(f"Data saved in: {scraper.data_dir}/staff_data.json")
    
    # Display results
    for i, staff in enumerate(staff_data, 1):
        print(f"\n{i}. {staff['name']} - {staff['title']}")
        print(f"   Image: {staff['image_url']}")
        if staff.get('local_file'):
            print(f"   Saved as: {staff['local_file']}")


if __name__ == "__main__":
    main()