# Clean Business Platform Template

## Overview

This project is a professional web platform for "Indoor Comfort Systems," an HVAC services business, built with Flask. Its primary purpose is to provide a clean, modern, and professional online presence focused on heating, ventilation, and air conditioning services.

**Key Capabilities:**
- Customer-facing website with service showcase (Air Conditioning, Heating, Indoor Air Quality, Commercial HVAC).
- Consultation request system with persistent data storage.
- Admin dashboard for managing contacts and business operations.
- Professional design matching the IndoorComfortHSV.com branding, utilizing navy blue and bright orange.
- Ability to generate quotes and invoices, manage team members, and track jobs.
- Educational resources for customers (e.g., HVAC system understanding).

**Business Vision & Market Potential:**
The platform aims to enhance customer engagement, streamline internal operations, and support potential nationwide service expansion while maintaining a strong local focus in Huntsville, Alabama. It integrates authentic branding and visual quality to build trust and professional credibility in the HVAC market.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

The application adopts a Flask MVC pattern.

**UI/UX Decisions:**
- **Color Theme:** Primarily navy blue (#1a365d, #2d5a8a) with bright orange accents (#ff6600) for a professional and trustworthy aesthetic, consistent with original branding.
- **Design Approach:** Bootstrap 5-based responsive web interface with custom CSS for a clean, modern, and mobile-first experience.
- **Templates:** Organized into a three-tier structure: `public/` for customer-facing pages, `admin/` for business management, and `portal/` for client/staff access.
- **Visuals:** Integration of authentic images and professional SVG staff photos to match brand identity. Clean white backgrounds are used throughout for a minimal appearance. Navigation is streamlined for usability.

**Technical Implementations:**
- **Backend Framework:** Flask with Python 3.11.
- **Frontend Technologies:** Bootstrap 5, custom CSS, and JavaScript. Next.js, React, and TypeScript are available for potential future frontend development but not actively integrated into the current Flask application.
- **Data Storage:** DuckDB for local file-based database (`business_platform.duckdb`). No SQLAlchemy is used, enabling direct DuckDB connections.
- **Authentication:** Simple session-based admin authentication with hardcoded credentials.
- **File Management:** Enhanced file storage service with features like deduplication, metadata tracking, and security auditing. Photo management includes GPS extraction and intelligent organization.
- **AI Integration:** Groq SDK for AI-powered business intelligence, lead analysis, and customer insights.

**Feature Specifications & System Design Choices:**
- **Consolidated Routes:** All Flask routes are consolidated into `app.py` for a simplified architecture.
- **Modular Services:** A comprehensive suite of 26 business service modules (e.g., `ai_service.py`, `duckdb_service.py`, `email_service.py`, `pdf_service.py`, `job_tracking_service.py`, etc.) for managing various business functions.
- **Comprehensive Team Page:** Dynamic "Meet the Team" page with authentic staff data and professional SVG photos.
- **Streamlined Contact:** Focus on phone contact (`Call Now`) instead of online quote forms, with "Learn More" for service cards.
- **Grid Layouts:** Services section uses a 2x2 grid for better visual balance.
- **Navigation Redesign:** Clean, traditional navigation with organized dropdowns, including "About" and "Meet Our Team" sections.
- **Scalable Deployment:** Configured for Replit with Gunicorn WSGI server.
- **Environment Configuration:** Debug mode enabled for development, Gunicorn for production, and automatic DuckDB file creation.
- **HVAC-Specific Transformation:** Complete transformation from a generic business platform to a specialized HVAC website, including branding, content, and routing.
- **Data Models:** `contacts` and `services` tables in DuckDB.
- **Application Workflow:** `main.py` imports `app.py`, which initializes Flask, registers routes, and starts services.
- **Localization:** Support for Hawaii timezone (Pacific/Honolulu) and local business messaging.

## External Dependencies

**Core Libraries & Frameworks:**
- **Flask 3.1.1:** Python web framework.
- **Bootstrap 5.3.0:** Frontend framework for responsive design.
- **Font Awesome 6.4.0:** Icon library.
- **Gunicorn 23.0.0:** WSGI server for deployment.
- **DuckDB:** Local file-based database.
- **Groq SDK:** For AI functionalities.

**Additional Libraries (Integrated):**
- **email-validator:** For form validation.
- **pytz:** For timezone handling.

**Frontend Assets:**
- **Google Fonts:** Poppins font family.
- **Custom CSS:** For professional styling, gradients, and animations.
- **Authentic Images:** Images and SVG icons sourced directly from the original IndoorComfortHSV.com website for brand authenticity.
- **Video Background:** Used in the hero section.

**Ready for Integration (Available in codebase but not actively used in current Flask app):**
- **psycopg2-binary:** PostgreSQL adapter.
- **flask-sqlalchemy:** ORM.
- **Next.js, React, TypeScript, Tailwind CSS:** Frontend frameworks.