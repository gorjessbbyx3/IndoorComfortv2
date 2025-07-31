
#!/usr/bin/env python3
"""
Database initialization and seeding script for Indoor Comfort HSV
"""

import os
import sys
from datetime import datetime, date
from decimal import Decimal

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.app import app, db
from models.models_db import (
    ServiceCategory, ServiceType, PackageType, ServicePackage, 
    MembershipType, Membership, ServiceBooking, User
)

def create_tables():
    """Create all database tables"""
    print("Creating database tables...")
    with app.app_context():
        db.create_all()
        print("✅ Database tables created successfully")

def seed_service_categories():
    """Seed service categories"""
    print("Seeding service categories...")
    
    categories = [
        {
            'name': 'Air Conditioning',
            'description': 'Complete AC installation, repair, and maintenance services',
            'display_order': 1,
            'icon': 'fas fa-snowflake',
            'color': '#0ea5e9',
            'status': 'active'
        },
        {
            'name': 'Heating Services',
            'description': 'Heating system installation, repair, and maintenance',
            'display_order': 2,
            'icon': 'fas fa-fire',
            'color': '#f59e0b',
            'status': 'active'
        },
        {
            'name': 'Indoor Air Quality',
            'description': 'Air purification, filtration, and ventilation services',
            'display_order': 3,
            'icon': 'fas fa-wind',
            'color': '#10b981',
            'status': 'active'
        },
        {
            'name': 'Commercial HVAC',
            'description': 'Commercial heating, ventilation, and air conditioning',
            'display_order': 4,
            'icon': 'fas fa-building',
            'color': '#6366f1',
            'status': 'active'
        },
        {
            'name': 'Emergency Services',
            'description': '24/7 emergency HVAC repair services',
            'display_order': 5,
            'icon': 'fas fa-exclamation-triangle',
            'color': '#ef4444',
            'status': 'active'
        },
        {
            'name': 'Consultation',
            'description': 'Professional HVAC consultation and assessment',
            'display_order': 6,
            'icon': 'fas fa-user-tie',
            'color': '#8b5cf6',
            'status': 'active'
        }
    ]
    
    with app.app_context():
        for cat_data in categories:
            existing = ServiceCategory.query.filter_by(name=cat_data['name']).first()
            if not existing:
                category = ServiceCategory(**cat_data)
                db.session.add(category)
        
        db.session.commit()
        print(f"✅ Seeded {len(categories)} service categories")

def seed_service_types():
    """Seed service types"""
    print("Seeding service types...")
    
    with app.app_context():
        # Get category IDs
        ac_cat = ServiceCategory.query.filter_by(name='Air Conditioning').first()
        heating_cat = ServiceCategory.query.filter_by(name='Heating Services').first()
        air_quality_cat = ServiceCategory.query.filter_by(name='Indoor Air Quality').first()
        commercial_cat = ServiceCategory.query.filter_by(name='Commercial HVAC').first()
        emergency_cat = ServiceCategory.query.filter_by(name='Emergency Services').first()
        consultation_cat = ServiceCategory.query.filter_by(name='Consultation').first()
        
        services = [
            # Air Conditioning Services
            {
                'service_code': 'AC001',
                'name': 'AC Installation',
                'description': 'Complete central air conditioning system installation',
                'category_id': ac_cat.id,
                'price_min': Decimal('3500.00'),
                'price_max': Decimal('8000.00'),
                'price_type': 'estimate',
                'duration_min': Decimal('6.0'),
                'duration_max': Decimal('12.0'),
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'display_order': 1
            },
            {
                'service_code': 'AC002',
                'name': 'AC Repair',
                'description': 'Air conditioning system diagnosis and repair',
                'category_id': ac_cat.id,
                'price_min': Decimal('150.00'),
                'price_max': Decimal('750.00'),
                'price_type': 'estimate',
                'duration_min': Decimal('1.0'),
                'duration_max': Decimal('4.0'),
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'display_order': 2
            },
            {
                'service_code': 'AC003',
                'name': 'AC Maintenance',
                'description': 'Regular maintenance and tune-up service',
                'category_id': ac_cat.id,
                'price_min': Decimal('120.00'),
                'price_max': Decimal('200.00'),
                'price_type': 'fixed',
                'duration_min': Decimal('1.5'),
                'duration_max': Decimal('2.5'),
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'display_order': 3
            },
            
            # Heating Services
            {
                'service_code': 'HT001',
                'name': 'Furnace Installation',
                'description': 'Complete furnace system installation',
                'category_id': heating_cat.id,
                'price_min': Decimal('2800.00'),
                'price_max': Decimal('6500.00'),
                'price_type': 'estimate',
                'duration_min': Decimal('4.0'),
                'duration_max': Decimal('8.0'),
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'display_order': 1
            },
            {
                'service_code': 'HT002',
                'name': 'Heat Pump Service',
                'description': 'Heat pump installation, repair, and maintenance',
                'category_id': heating_cat.id,
                'price_min': Decimal('200.00'),
                'price_max': Decimal('5000.00'),
                'price_type': 'estimate',
                'duration_min': Decimal('2.0'),
                'duration_max': Decimal('6.0'),
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'display_order': 2
            },
            
            # Indoor Air Quality
            {
                'service_code': 'IAQ001',
                'name': 'Air Purifier Installation',
                'description': 'Whole-home air purification system installation',
                'category_id': air_quality_cat.id,
                'price_min': Decimal('800.00'),
                'price_max': Decimal('2500.00'),
                'price_type': 'estimate',
                'duration_min': Decimal('2.0'),
                'duration_max': Decimal('4.0'),
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'display_order': 1
            },
            {
                'service_code': 'IAQ002',
                'name': 'Duct Cleaning',
                'description': 'Professional air duct cleaning and sanitization',
                'category_id': air_quality_cat.id,
                'price_min': Decimal('300.00'),
                'price_max': Decimal('600.00'),
                'price_type': 'fixed',
                'duration_min': Decimal('3.0'),
                'duration_max': Decimal('5.0'),
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'display_order': 2
            },
            
            # Commercial HVAC
            {
                'service_code': 'COM001',
                'name': 'Commercial AC Installation',
                'description': 'Large-scale commercial air conditioning installation',
                'category_id': commercial_cat.id,
                'price_min': Decimal('10000.00'),
                'price_max': Decimal('50000.00'),
                'price_type': 'estimate',
                'duration_min': Decimal('24.0'),
                'duration_max': Decimal('120.0'),
                'duration_unit': 'hours',
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'display_order': 1
            },
            
            # Emergency Services
            {
                'service_code': 'EM001',
                'name': '24/7 Emergency Repair',
                'description': 'Emergency HVAC repair service - available 24/7',
                'category_id': emergency_cat.id,
                'price_min': Decimal('200.00'),
                'price_max': Decimal('1500.00'),
                'price_type': 'hourly',
                'duration_min': Decimal('1.0'),
                'duration_max': Decimal('8.0'),
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'display_order': 1
            },
            
            # Consultation
            {
                'service_code': 'CONS001',
                'name': 'HVAC System Assessment',
                'description': 'Professional evaluation of your HVAC system needs',
                'category_id': consultation_cat.id,
                'price_min': Decimal('150.00'),
                'price_max': Decimal('300.00'),
                'price_type': 'fixed',
                'duration_min': Decimal('1.0'),
                'duration_max': Decimal('2.0'),
                'user_type': 'client',
                'status': 'active',
                'taxable': True,
                'available_online': True,
                'display_order': 1
            }
        ]
        
        for service_data in services:
            existing = ServiceType.query.filter_by(service_code=service_data['service_code']).first()
            if not existing:
                service = ServiceType(**service_data)
                db.session.add(service)
        
        db.session.commit()
        print(f"✅ Seeded {len(services)} service types")

def seed_package_types():
    """Seed package types"""
    print("Seeding package types...")
    
    package_types = [
        {
            'name': 'Seasonal Packages',
            'description': 'Seasonal maintenance and preparation packages',
            'package_type': 'seasonal',
            'status': 'active'
        },
        {
            'name': 'Bundle Packages',
            'description': 'Multi-service bundled offerings with discounts',
            'package_type': 'bundle',
            'status': 'active'
        },
        {
            'name': 'Promotional Packages',
            'description': 'Limited-time promotional offers',
            'package_type': 'promotional',
            'status': 'active'
        }
    ]
    
    with app.app_context():
        for pkg_type_data in package_types:
            existing = PackageType.query.filter_by(name=pkg_type_data['name']).first()
            if not existing:
                pkg_type = PackageType(**pkg_type_data)
                db.session.add(pkg_type)
        
        db.session.commit()
        print(f"✅ Seeded {len(package_types)} package types")

def seed_membership_types():
    """Seed membership types"""
    print("Seeding membership types...")
    
    membership_types = [
        {
            'name': 'Basic Comfort Plan',
            'description': 'Essential maintenance and priority service',
            'membership_level': 'basic',
            'billing_cycle': 'monthly',
            'monthly_price': Decimal('29.99'),
            'yearly_price': Decimal('299.99'),
            'setup_fee': Decimal('0.00'),
            'discount_percentage': Decimal('5.00'),
            'priority_booking': False,
            'free_consultations': 1,
            'emergency_service': False,
            'status': 'active',
            'display_order': 1
        },
        {
            'name': 'Premium Comfort Plan',
            'description': 'Enhanced service with priority booking and discounts',
            'membership_level': 'premium',
            'billing_cycle': 'monthly',
            'monthly_price': Decimal('59.99'),
            'yearly_price': Decimal('599.99'),
            'setup_fee': Decimal('0.00'),
            'discount_percentage': Decimal('10.00'),
            'priority_booking': True,
            'free_consultations': 2,
            'emergency_service': False,
            'monthly_service_limit': 3,
            'status': 'active',
            'display_order': 2
        },
        {
            'name': 'Elite Comfort Plan',
            'description': 'Premium service with 24/7 emergency support',
            'membership_level': 'enterprise',
            'billing_cycle': 'monthly',
            'monthly_price': Decimal('99.99'),
            'yearly_price': Decimal('999.99'),
            'setup_fee': Decimal('0.00'),
            'discount_percentage': Decimal('15.00'),
            'priority_booking': True,
            'free_consultations': 4,
            'emergency_service': True,
            'status': 'active',
            'display_order': 3
        }
    ]
    
    with app.app_context():
        for membership_data in membership_types:
            existing = MembershipType.query.filter_by(name=membership_data['name']).first()
            if not existing:
                membership = MembershipType(**membership_data)
                db.session.add(membership)
        
        db.session.commit()
        print(f"✅ Seeded {len(membership_types)} membership types")

def seed_admin_user():
    """Create default admin user"""
    print("Creating admin user...")
    
    with app.app_context():
        existing_admin = User.query.filter_by(username='admin').first()
        if not existing_admin:
            from werkzeug.security import generate_password_hash
            admin_user = User(
                username='admin',
                email='admin@indoorcomforthsv.com',
                password_hash=generate_password_hash('admin123')
            )
            db.session.add(admin_user)
            db.session.commit()
            print("✅ Created admin user (username: admin, password: admin123)")
        else:
            print("✅ Admin user already exists")

def main():
    """Main seeding function"""
    print("🚀 Starting database initialization and seeding...")
    print("=" * 50)
    
    try:
        # Create tables
        create_tables()
        
        # Seed data
        seed_service_categories()
        seed_service_types()
        seed_package_types()
        seed_membership_types()
        seed_admin_user()
        
        print("=" * 50)
        print("✅ Database initialization and seeding completed successfully!")
        print("\n📊 Summary:")
        
        with app.app_context():
            categories_count = ServiceCategory.query.count()
            services_count = ServiceType.query.count()
            package_types_count = PackageType.query.count()
            membership_types_count = MembershipType.query.count()
            users_count = User.query.count()
            
            print(f"   • Service Categories: {categories_count}")
            print(f"   • Service Types: {services_count}")
            print(f"   • Package Types: {package_types_count}")
            print(f"   • Membership Types: {membership_types_count}")
            print(f"   • Users: {users_count}")
            
        print("\n🎉 Your Indoor Comfort HSV database is ready!")
        
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
