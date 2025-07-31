#!/usr/bin/env python3
"""
Scrape staff images from IndoorComfortHSV.com meet the team page
"""

import requests
import os
import json
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time

def scrape_indoorcomfort_team():
    """Scrape staff images from IndoorComfortHSV.com"""
    
    # Create directories
    os.makedirs("staff_images", exist_ok=True)
    os.makedirs("staff_data", exist_ok=True)
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    })
    
    # Target URL - IndoorComfortHSV.com meet the team page
    base_url = "https://indoorcomforthsv.com"
    team_urls = [
        "https://indoorcomforthsv.com/about-us",
        "https://indoorcomforthsv.com/team",
        "https://indoorcomforthsv.com/meet-the-team",
        "https://indoorcomforthsv.com/about"
    ]
    
    staff_data = []
    
    print("Scraping IndoorComfortHSV.com for staff images...")
    
    for team_url in team_urls:
        try:
            print(f"Trying URL: {team_url}")
            response = session.get(team_url, timeout=15)
            
            if response.status_code == 200:
                print(f"✓ Successfully accessed: {team_url}")
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for staff/team images using various approaches
                
                # 1. Find images with staff-related alt text
                staff_images = soup.find_all('img', alt=lambda x: x and any(
                    keyword in x.lower() for keyword in ['staff', 'team', 'employee', 'technician', 'manager', 'owner']
                ))
                
                # 2. Find images in team/staff sections
                team_sections = soup.find_all(['div', 'section'], class_=lambda x: x and any(
                    keyword in str(x).lower() for keyword in ['team', 'staff', 'about', 'bio', 'member']
                ))
                
                for section in team_sections:
                    section_images = section.find_all('img')
                    staff_images.extend(section_images)
                
                # 3. Look for profile/headshot images
                profile_images = soup.find_all('img', src=lambda x: x and any(
                    keyword in x.lower() for keyword in ['profile', 'headshot', 'bio', 'staff', 'team']
                ))
                staff_images.extend(profile_images)
                
                # Process found images
                for img in staff_images:
                    img_src = img.get('src')
                    if img_src:
                        # Make URL absolute
                        img_url = urljoin(team_url, img_src)
                        
                        # Skip logos, icons, and decorative images
                        skip_keywords = ['logo', 'icon', 'banner', 'background', 'arrow', 'button']
                        if any(skip in img_url.lower() for skip in skip_keywords):
                            continue
                        
                        # Extract staff information
                        staff_info = extract_staff_info(img, soup)
                        staff_info['image_url'] = img_url
                        staff_info['source_page'] = team_url
                        staff_info['image_alt'] = img.get('alt', '')
                        
                        # Avoid duplicates
                        if not any(existing['image_url'] == img_url for existing in staff_data):
                            staff_data.append(staff_info)
                            print(f"Found staff image: {staff_info['name']} - {img_url}")
                
                if staff_data:
                    break  # Found images, no need to try other URLs
                    
            else:
                print(f"✗ Could not access: {team_url} (Status: {response.status_code})")
                
        except requests.RequestException as e:
            print(f"✗ Error accessing {team_url}: {e}")
            continue
    
    # Download images
    if staff_data:
        print(f"\nDownloading {len(staff_data)} staff images...")
        download_images(staff_data, session)
        
        # Save data
        with open('staff_data/staff_data.json', 'w', encoding='utf-8') as f:
            json.dump(staff_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n✓ Scraping complete!")
        print(f"✓ Found {len(staff_data)} staff images")
        print(f"✓ Images saved in: staff_images/")
        print(f"✓ Data saved in: staff_data/staff_data.json")
        
        # Display results
        for i, staff in enumerate(staff_data, 1):
            print(f"\n{i}. {staff['name']} - {staff['title']}")
            if staff.get('local_file'):
                print(f"   Saved as: {staff['local_file']}")
    else:
        print("No staff images found. The website might not have a standard team page structure.")
    
    return staff_data

def extract_staff_info(img_element, soup):
    """Extract staff name and title from surrounding HTML"""
    staff_info = {'name': 'Unknown', 'title': 'Unknown', 'bio': ''}
    
    # Look in parent elements for name and title
    parent = img_element.parent
    for level in range(4):  # Check up to 4 parent levels
        if parent:
            # Look for headings and text elements
            text_elements = parent.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'span', 'div'])
            
            for element in text_elements:
                text = element.get_text(strip=True)
                if text and len(text) < 100:  # Reasonable length
                    
                    # Check if it looks like a name
                    if staff_info['name'] == 'Unknown' and looks_like_name(text):
                        staff_info['name'] = text
                    
                    # Check if it looks like a title
                    elif staff_info['title'] == 'Unknown' and looks_like_title(text):
                        staff_info['title'] = text
            
            parent = parent.parent
        else:
            break
    
    return staff_info

def looks_like_name(text):
    """Check if text looks like a person's name"""
    words = text.split()
    if len(words) < 2 or len(words) > 4:
        return False
    
    # Check if all words look like name parts
    name_pattern = all(word.replace('.', '').replace(',', '').isalpha() for word in words)
    
    # Exclude common non-name phrases
    exclude_phrases = ['our team', 'meet the', 'about us', 'contact us', 'years experience']
    has_exclude = any(phrase in text.lower() for phrase in exclude_phrases)
    
    return name_pattern and not has_exclude

def looks_like_title(text):
    """Check if text looks like a job title"""
    title_keywords = [
        'manager', 'director', 'ceo', 'president', 'vice', 'senior', 'junior',
        'lead', 'head', 'chief', 'officer', 'specialist', 'coordinator',
        'supervisor', 'administrator', 'technician', 'engineer', 'owner',
        'founder', 'partner', 'hvac', 'service', 'sales', 'installation'
    ]
    return any(keyword in text.lower() for keyword in title_keywords)

def download_images(staff_data, session):
    """Download all staff images"""
    for i, staff in enumerate(staff_data):
        try:
            img_url = staff['image_url']
            print(f"Downloading: {img_url}")
            
            response = session.get(img_url, timeout=15)
            response.raise_for_status()
            
            # Get file extension
            parsed_url = urlparse(img_url)
            ext = os.path.splitext(parsed_url.path)[1] or '.jpg'
            
            # Create filename
            name_part = staff['name'].replace(' ', '_').replace('/', '_').replace('Unknown', f'staff_{i+1}')
            filename = f"{name_part}{ext}"
            filepath = os.path.join("staff_images", filename)
            
            # Save image
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            staff['local_file'] = filepath
            print(f"✓ Saved: {filename}")
            
            # Be respectful with delays
            time.sleep(1)
            
        except Exception as e:
            print(f"✗ Error downloading {staff['image_url']}: {e}")
            staff['local_file'] = None

if __name__ == "__main__":
    scrape_indoorcomfort_team()