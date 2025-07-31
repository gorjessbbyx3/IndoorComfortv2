#!/usr/bin/env python3
"""
Universal Team Image Scraper - Works with any website
"""

import requests
import os
import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
import sys

class UniversalTeamScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        os.makedirs("staff_images", exist_ok=True)
        os.makedirs("staff_data", exist_ok=True)

    def scrape_website(self, website_url):
        """Scrape team images from any website"""
        print(f"🔍 Analyzing website: {website_url}")
        
        # First, try to access the main page
        try:
            response = self.session.get(website_url, timeout=20)
            if response.status_code != 200:
                print(f"❌ Cannot access website (Status: {response.status_code})")
                return []
        except Exception as e:
            print(f"❌ Error accessing website: {e}")
            return []

        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find potential team page links
        team_links = self.find_team_links(soup, website_url)
        
        staff_data = []
        
        # Try team pages first
        for team_url in team_links:
            print(f"🔍 Checking team page: {team_url}")
            page_staff = self.scrape_page_for_staff(team_url)
            staff_data.extend(page_staff)
            
            if staff_data:
                break  # Found images, stop searching
        
        # If no team page found, try the main page
        if not staff_data:
            print(f"🔍 Checking main page for staff images...")
            staff_data = self.scrape_page_for_staff(website_url)
        
        if staff_data:
            print(f"✅ Found {len(staff_data)} staff images")
            self.download_images(staff_data)
            self.save_data(staff_data)
        else:
            print("❌ No staff images found")
        
        return staff_data

    def find_team_links(self, soup, base_url):
        """Find links that might lead to team pages"""
        team_keywords = [
            'team', 'about', 'staff', 'meet', 'people', 'leadership', 
            'our-team', 'about-us', 'meet-the-team', 'employees'
        ]
        
        team_links = []
        
        # Look for navigation links
        nav_elements = soup.find_all(['nav', 'header', 'menu'])
        all_links = []
        
        for nav in nav_elements:
            all_links.extend(nav.find_all('a', href=True))
        
        # Also check footer and main content links
        all_links.extend(soup.find_all('a', href=True)[:50])  # Limit to first 50 links
        
        for link in all_links:
            href = link.get('href', '').lower()
            text = link.get_text().lower().strip()
            
            # Check if link text or href contains team keywords
            if any(keyword in href or keyword in text for keyword in team_keywords):
                full_url = urljoin(base_url, link.get('href'))
                if full_url not in team_links:
                    team_links.append(full_url)
        
        return team_links[:5]  # Limit to first 5 potential team pages

    def scrape_page_for_staff(self, page_url):
        """Scrape a single page for staff images"""
        try:
            response = self.session.get(page_url, timeout=15)
            if response.status_code != 200:
                return []
        except Exception as e:
            print(f"❌ Error accessing {page_url}: {e}")
            return []

        soup = BeautifulSoup(response.content, 'html.parser')
        staff_data = []
        
        # Multiple strategies to find staff images
        
        # 1. Images with staff-related alt text
        staff_images = soup.find_all('img', alt=lambda x: x and self.is_staff_related(x))
        
        # 2. Images in sections that look like team sections
        team_sections = soup.find_all(['div', 'section', 'article'], 
                                    class_=lambda x: x and self.is_team_section(str(x)))
        
        for section in team_sections:
            staff_images.extend(section.find_all('img'))
        
        # 3. Images with staff-related src paths
        path_images = soup.find_all('img', src=lambda x: x and self.is_staff_related(x))
        staff_images.extend(path_images)
        
        # Process found images
        seen_urls = set()
        
        for img in staff_images:
            img_src = img.get('src')
            if not img_src:
                continue
                
            img_url = urljoin(page_url, img_src)
            
            # Skip duplicates and non-relevant images
            if img_url in seen_urls or self.should_skip_image(img_url):
                continue
                
            seen_urls.add(img_url)
            
            # Extract staff information
            staff_info = self.extract_staff_info(img, soup)
            staff_info.update({
                'image_url': img_url,
                'source_page': page_url,
                'image_alt': img.get('alt', ''),
                'image_title': img.get('title', '')
            })
            
            staff_data.append(staff_info)
            print(f"📸 Found: {staff_info['name']} - {staff_info['title']}")
        
        return staff_data

    def is_staff_related(self, text):
        """Check if text suggests staff/team relation"""
        staff_keywords = [
            'staff', 'team', 'employee', 'member', 'bio', 'profile', 
            'headshot', 'portrait', 'manager', 'director', 'ceo', 
            'technician', 'owner', 'founder', 'lead', 'specialist'
        ]
        return any(keyword in text.lower() for keyword in staff_keywords)

    def is_team_section(self, class_text):
        """Check if HTML class suggests a team section"""
        team_indicators = [
            'team', 'staff', 'about', 'bio', 'member', 'employee', 
            'profile', 'people', 'leadership', 'management'
        ]
        return any(indicator in class_text.lower() for indicator in team_indicators)

    def should_skip_image(self, img_url):
        """Check if image should be skipped"""
        skip_keywords = [
            'logo', 'icon', 'banner', 'background', 'bg', 'header', 
            'footer', 'arrow', 'button', 'social', 'facebook', 'twitter'
        ]
        return any(skip in img_url.lower() for skip in skip_keywords)

    def extract_staff_info(self, img_element, soup):
        """Extract staff name and title from surrounding HTML"""
        staff_info = {'name': 'Unknown', 'title': 'Unknown', 'bio': ''}
        
        # Look in parent elements
        current = img_element
        for level in range(5):  # Check up to 5 levels up
            if current and current.parent:
                parent = current.parent
                
                # Look for text elements
                text_elements = parent.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'span', 'strong', 'b'])
                
                for element in text_elements:
                    text = element.get_text(strip=True)
                    if text and len(text) < 150:  # Reasonable length
                        
                        if staff_info['name'] == 'Unknown' and self.looks_like_name(text):
                            staff_info['name'] = text
                        elif staff_info['title'] == 'Unknown' and self.looks_like_title(text):
                            staff_info['title'] = text
                
                current = parent
            else:
                break
        
        return staff_info

    def looks_like_name(self, text):
        """Check if text looks like a person's name"""
        words = text.split()
        if len(words) < 2 or len(words) > 5:
            return False
        
        # Check for name-like characteristics
        has_caps = any(word[0].isupper() for word in words if word)
        mostly_letters = all(word.replace('.', '').replace(',', '').replace('-', '').isalpha() 
                           for word in words if word)
        
        # Exclude common non-name phrases
        exclude_phrases = [
            'our team', 'meet the', 'about us', 'contact us', 'learn more',
            'years experience', 'get quote', 'call now', 'email us'
        ]
        has_exclude = any(phrase in text.lower() for phrase in exclude_phrases)
        
        return has_caps and mostly_letters and not has_exclude

    def looks_like_title(self, text):
        """Check if text looks like a job title"""
        title_keywords = [
            'manager', 'director', 'ceo', 'president', 'vice', 'senior', 'junior',
            'lead', 'head', 'chief', 'officer', 'specialist', 'coordinator',
            'supervisor', 'administrator', 'technician', 'engineer', 'owner',
            'founder', 'partner', 'hvac', 'service', 'sales', 'installation',
            'foreman', 'supervisor', 'apprentice', 'certified', 'licensed'
        ]
        return any(keyword in text.lower() for keyword in title_keywords)

    def download_images(self, staff_data):
        """Download all staff images"""
        print(f"📥 Downloading {len(staff_data)} images...")
        
        for i, staff in enumerate(staff_data):
            try:
                img_url = staff['image_url']
                response = self.session.get(img_url, timeout=15)
                response.raise_for_status()
                
                # Determine file extension
                content_type = response.headers.get('content-type', '').lower()
                if 'jpeg' in content_type or 'jpg' in content_type:
                    ext = '.jpg'
                elif 'png' in content_type:
                    ext = '.png'
                elif 'webp' in content_type:
                    ext = '.webp'
                else:
                    # Try to get from URL
                    parsed_url = urlparse(img_url)
                    ext = os.path.splitext(parsed_url.path)[1] or '.jpg'
                
                # Create filename
                name_part = staff['name'].replace(' ', '_').replace('/', '_')
                if name_part == 'Unknown':
                    name_part = f'staff_{i+1}'
                
                filename = f"{name_part}{ext}"
                filepath = os.path.join("staff_images", filename)
                
                # Save image
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                staff['local_file'] = filepath
                staff['file_size'] = len(response.content)
                print(f"✅ {filename} ({len(response.content)} bytes)")
                
                time.sleep(0.5)  # Be respectful
                
            except Exception as e:
                print(f"❌ Failed to download {staff['image_url']}: {e}")
                staff['local_file'] = None

    def save_data(self, staff_data):
        """Save staff data to JSON"""
        output_file = 'staff_data/staff_data.json'
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(staff_data, f, indent=2, ensure_ascii=False)
        print(f"💾 Data saved to: {output_file}")


def main():
    """Main function for command line usage"""
    scraper = UniversalTeamScraper()
    
    # Default websites to try if none provided
    default_websites = [
        "https://indoorcomforthsv.com",
        "https://example-hvac-company.com"  # Add your target website here
    ]
    
    if len(sys.argv) > 1:
        website_url = sys.argv[1]
    else:
        print("🌐 No URL provided, using default...")
        website_url = default_websites[0]
    
    print(f"🚀 Starting Universal Team Scraper")
    print(f"🎯 Target: {website_url}")
    print("=" * 50)
    
    staff_data = scraper.scrape_website(website_url)
    
    if staff_data:
        print("\n🎉 Scraping Results:")
        print(f"📸 Images found: {len(staff_data)}")
        print(f"📁 Saved to: staff_images/")
        print(f"📄 Data file: staff_data/staff_data.json")
        
        print("\n👥 Staff Members Found:")
        for i, staff in enumerate(staff_data, 1):
            print(f"{i:2d}. {staff['name']} - {staff['title']}")
            if staff.get('local_file'):
                print(f"     📎 {staff['local_file']}")
    else:
        print("\n😞 No staff images found.")
        print("💡 Try providing a direct URL to the team/about page:")
        print(f"   python3 {sys.argv[0]} https://yourwebsite.com/team")

if __name__ == "__main__":
    main()