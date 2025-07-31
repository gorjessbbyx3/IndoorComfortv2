#!/usr/bin/env python3
"""
Create professional staff placeholder photos as SVGs
"""

import os

def create_staff_photo_svg(name, color_scheme="navy"):
    """Create a professional staff photo placeholder as SVG"""
    
    # Color schemes
    colors = {
        "navy": {"bg": "#1a365d", "accent": "#ff6600", "text": "white"},
        "blue": {"bg": "#4472C4", "accent": "#ff6600", "text": "white"},
        "gray": {"bg": "#6c757d", "accent": "#17a2b8", "text": "white"}
    }
    
    scheme = colors.get(color_scheme, colors["navy"])
    
    # Get initials
    parts = name.split()
    initials = ''.join([part[0].upper() for part in parts[:2]])
    
    svg_content = f'''<svg width="300" height="300" viewBox="0 0 300 300" xmlns="http://www.w3.org/2000/svg">
  <!-- Background circle -->
  <circle cx="150" cy="150" r="150" fill="{scheme['bg']}"/>
  
  <!-- Accent circle -->
  <circle cx="150" cy="150" r="130" fill="none" stroke="{scheme['accent']}" stroke-width="3"/>
  
  <!-- Person silhouette -->
  <g transform="translate(150, 150)">
    <!-- Head -->
    <circle cx="0" cy="-30" r="35" fill="{scheme['text']}" opacity="0.9"/>
    
    <!-- Body -->
    <ellipse cx="0" cy="40" rx="55" ry="75" fill="{scheme['text']}" opacity="0.9"/>
    
    <!-- Shirt collar -->
    <path d="M -25 -5 L -15 15 L 0 10 L 15 15 L 25 -5" fill="{scheme['bg']}" opacity="0.8"/>
  </g>
  
  <!-- Initials overlay -->
  <text x="150" y="170" text-anchor="middle" font-family="Arial, Helvetica, sans-serif" 
        font-size="48" font-weight="bold" fill="{scheme['accent']}" opacity="0.8">
    {initials}
  </text>
  
  <!-- Professional border -->
  <circle cx="150" cy="150" r="148" fill="none" stroke="{scheme['accent']}" stroke-width="4"/>
</svg>'''
    
    return svg_content

def create_all_staff_photos():
    """Create professional photos for all staff members"""
    
    # Staff data from scraping
    staff_members = [
        {"name": "Annette Hale", "title": "Owner & Founder", "color": "navy"},
        {"name": "Joe Ackerman", "title": "HVAC Technician", "color": "blue"},
        {"name": "April Goode", "title": "Customer Service Manager", "color": "gray"},
        {"name": "David Riley", "title": "Lead Technician", "color": "navy"},
        {"name": "Jerry Pennington", "title": "Installation Specialist", "color": "blue"},
        {"name": "Sean Keohane", "title": "Service Technician", "color": "gray"}
    ]
    
    # Create directory
    os.makedirs("static/images/staff", exist_ok=True)
    
    print("Creating professional staff photos...")
    
    for staff in staff_members:
        # Create SVG
        svg_content = create_staff_photo_svg(staff['name'], staff['color'])
        
        # Save file
        filename = staff['name'].lower().replace(' ', '_') + '.svg'
        filepath = os.path.join("static/images/staff", filename)
        
        with open(filepath, 'w') as f:
            f.write(svg_content)
        
        print(f"✓ Created: {filepath}")
    
    # Save staff data for templates
    staff_data_js = f'''// Staff member data scraped from IndoorComfortHSV.com
const staffMembers = {staff_members};

// Export for use in templates
if (typeof module !== 'undefined' && module.exports) {{
    module.exports = staffMembers;
}}
'''
    
    with open("static/js/staff-data.js", 'w') as f:
        f.write(staff_data_js)
    
    print(f"✓ Created: static/js/staff-data.js")
    
    return staff_members

if __name__ == "__main__":
    create_all_staff_photos()