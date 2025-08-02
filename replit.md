# Clean Business Platform Template

## Overview
This project is a professional Flask-based HVAC services website for "Indoor Comfort Systems", designed to showcase heating, ventilation, and air conditioning services. It features a clean, modern design, organized content, proper navigation, and basic admin functionality. The platform aims to provide a robust online presence for HVAC businesses, offering customer-facing features and tools for internal management. It is branded with navy blue and bright orange accents to match the original IndoorComfortHSV.com.

## User Preferences
Preferred communication style: Simple, everyday language.

## Recent Changes
- **Navigation Positioning Fix (August 2, 2025)**: Updated navigation CSS to position at absolute top of page with aggressive positioning rules, zero margins/padding, and !important declarations to override any conflicts. Navigation now starts at top edge of browser window.
- **Navigation Upgrade (August 1, 2025)**: Completely redesigned navigation menu with modern glassmorphism design, enhanced brand section with logo and tagline, improved dropdown menus with colored icons and descriptions, professional gradient buttons with ripple effects, and animated mobile hamburger menu. Added `static/css/modern-navigation.css` and `static/js/modern-navigation.js` for enhanced functionality.

## System Architecture
The application uses a Flask MVC pattern with Python 3.11, Bootstrap 5 for the frontend, and DuckDB for local data storage. It is configured for Replit deployment with Gunicorn.

**File Structure Highlights:**
- `app.py`: Main Flask application consolidating all routes.
- `/services/`: Contains 26 specialized service modules including AI integration (Groq), database operations, email, notifications, advanced file storage, photo management, PDF generation, financial reporting, job tracking, calendar enhancements, workflow automation, and customer engagement.
- `/templates/`: Features a three-tier structure: `public/` for customer-facing pages, `admin/` for business management, and `portal/` for client/staff access.
- `/static/`: Stores professional frontend assets including custom CSS, JavaScript, and images.
- `/auth/`: Manages basic and enhanced authentication services.
- `/utils/`: Provides utility functions like phone formatting and template helpers.

**Key Technical Implementations & Features:**
- **UI/UX**: Responsive Bootstrap 5 interface with custom CSS and JavaScript. Color theme uses navy blue (`#1a365d`, `#2d5a8a`) and bright orange (`#ff6600`) for a professional aesthetic. Clean white background design with modern glassmorphism navigation featuring blur effects, gradient buttons, and enhanced mobile experience.
- **Data Storage**: Primarily uses DuckDB local file database (`business_platform.duckdb`). Designed for direct DuckDB connections without SQLAlchemy complexity.
- **Authentication**: Simple session-based admin authentication.
- **Service Showcase**: Dynamically loads HVAC services (Air Conditioning, Heating Systems, Indoor Air Quality).
- **Contact System**: Consultation request form with DuckDB storage.
- **Admin Dashboard**: Displays real-time contact statistics and submissions.
- **Template System**: Organized public/admin/portal template hierarchy.
- **Mobile Optimization**: Responsive design with touch-friendly elements.
- **Hawaii-Specific Features**: Includes Hawaii timezone support (Pacific/Honolulu), local business focus, and phone number emphasis.
- **AI Integration**: Uses Groq for AI services, including business intelligence and lead analysis.
- **File Management**: Enhanced file storage with deduplication, metadata tracking, and photo management with GPS extraction.

## External Dependencies

- **Flask 3.1.1**: Web framework.
- **Bootstrap 5.3.0**: Frontend framework.
- **Font Awesome 6.4.0**: Icons.
- **Gunicorn 23.0.0**: WSGI server.
- **DuckDB**: Local file database.
- **Groq**: AI service for business intelligence and insights.
- **Google Fonts**: Poppins font family.
- **psycopg2-binary**: PostgreSQL adapter (available for integration).
- **flask-sqlalchemy**: ORM (available for integration).
- **email-validator**: Form validation.
- **pytz**: Timezone handling.