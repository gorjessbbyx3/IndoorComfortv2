// Indoor Comfort Systems - Main JavaScript
console.log('Indoor Comfort Systems Application Loaded');

// Global variables
let currentPage = 1;
let currentFilters = {
    quick: 'all',
    chips: {}
};
let sortConfig = {
    column: null,
    direction: 'asc'
};
let currentStaff = [];
let currentJobs = [];

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Initialize professional navigation
    initializeProfessionalNavigation();

    // Initialize mobile navigation
    initializeMobileNavigation();

    // Initialize dashboard widgets
    initializeDashboardWidgets();

    // Initialize form handlers
    initializeFormHandlers();

    // Initialize modal handlers
    initializeModalHandlers();

    // Initialize responsive features
    initializeResponsiveFeatures();

    console.log('✅ App initialized successfully');
}

// Professional Navigation
function initializeProfessionalNavigation() {
    const navbar = document.querySelector('.navbar');
    const navLinks = document.querySelectorAll('.navbar-nav .nav-link');
    const currentPath = window.location.pathname;

    // Navbar scroll effect
    if (navbar) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 100) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        });
    }

    // Set active navigation state
    navLinks.forEach(function(link) {
        const href = link.getAttribute('href');
        link.classList.remove('active');
        
        if (href === currentPath || 
            (href === '/' && currentPath === '/') ||
            (href !== '/' && currentPath.startsWith(href))) {
            link.classList.add('active');
        }
    });

    // Smooth dropdown animations
    const dropdownItems = document.querySelectorAll('.dropdown-item');
    dropdownItems.forEach(function(item) {
        item.addEventListener('mouseenter', function() {
            this.style.transform = 'translateX(8px)';
        });
        
        item.addEventListener('mouseleave', function() {
            this.style.transform = 'translateX(0)';
        });
    });

    // Mobile navigation improvements
    const navbarToggler = document.querySelector('.navbar-toggler');
    const navbarCollapse = document.querySelector('.navbar-collapse');
    
    if (navbarToggler && navbarCollapse) {
        navbarToggler.addEventListener('click', function() {
            // Add smooth animation class
            navbarCollapse.style.transition = 'all 0.3s ease';
        });

        // Close mobile menu when clicking on a link
        navLinks.forEach(function(link) {
            link.addEventListener('click', function() {
                if (navbarCollapse.classList.contains('show')) {
                    navbarToggler.click();


// Professional Counter Animation
function animateCounters() {
    const counters = document.querySelectorAll('.stat-number[data-target]');
    
    const observerOptions = {
        threshold: 0.7,
        rootMargin: '0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const counter = entry.target;
                const target = parseInt(counter.getAttribute('data-target'));
                const duration = 2000; // 2 seconds
                const increment = target / (duration / 16); // 60fps
                let current = 0;
                
                const updateCounter = () => {
                    if (current < target) {
                        current += increment;
                        counter.textContent = Math.floor(current);
                        requestAnimationFrame(updateCounter);
                    } else {
                        counter.textContent = target;
                    }
                };
                
                updateCounter();
                observer.unobserve(counter);
            }
        });
    }, observerOptions);
    
    counters.forEach(counter => observer.observe(counter));
}

// Professional Service Card Enhancements
function enhanceServiceCards() {
    const serviceCards = document.querySelectorAll('.service-card');
    
    serviceCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-8px) scale(1.02)';
            
            const icon = this.querySelector('.service-icon');
            if (icon) {
                icon.style.transform = 'scale(1.1) rotate(5deg)';
                icon.style.background = 'linear-gradient(135deg, #ff6600, #ff8c42)';
                icon.style.color = 'white';
            }
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = '';
            
            const icon = this.querySelector('.service-icon');
            if (icon) {
                icon.style.transform = '';
                icon.style.background = '';
                icon.style.color = '';
            }
        });
    });
}

// Initialize professional enhancements
document.addEventListener('DOMContentLoaded', function() {
    animateCounters();
    enhanceServiceCards();
    
    // Add professional loading animation
    document.body.style.opacity = '0';
    document.body.style.transition = 'opacity 0.5s ease';
    
    window.addEventListener('load', function() {
        document.body.style.opacity = '1';
    });
});

                }
            });
        });
    }

    console.log('Professional navigation initialized');
}

// Mobile Navigation
function initializeMobileNavigation() {
    const mobileToggle = document.querySelector('.mobile-nav-toggle');
    const sidebar = document.querySelector('.sidebar');

    if (mobileToggle && sidebar) {
        mobileToggle.addEventListener('click', function() {
            sidebar.classList.toggle('mobile-open');
        });

        // Close sidebar when clicking outside
        document.addEventListener('click', function(e) {
            if (!sidebar.contains(e.target) && !mobileToggle.contains(e.target)) {
                sidebar.classList.remove('mobile-open');
            }
        });
    }
}

// Dashboard Widgets
function initializeDashboardWidgets() {
    // Auto-refresh functionality
    const refreshInterval = 30000; // 30 seconds

    if (window.location.pathname.includes('/admin/')) {
        setInterval(function() {
            updateDashboardMetrics();
        }, refreshInterval);
    }

    // Initialize quick action buttons
    const quickActions = document.querySelectorAll('.quick-action, .quick-action-item');
    quickActions.forEach(function(action) {
        action.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            if (href && href !== '#') {
                // Add visual feedback
                this.style.transform = 'scale(0.95)';
                setTimeout(() => {
                    this.style.transform = '';
                }, 150);

                // Navigate to the page
                window.location.href = href;
            }
        });
    });

    // Logo animation - disabled to prevent flashing
    const logo = document.querySelector('.navbar-brand img');
    if (logo && logo.parentElement) {
        // Ensure logo is always visible and stable
        logo.style.display = 'block';
        logo.style.opacity = '1';
        logo.style.visibility = 'visible';

        // Optional: Add subtle hover effect without transform
        logo.parentElement.addEventListener('mouseenter', () => {
            logo.style.filter = 'brightness(1.1)';
        });

        logo.parentElement.addEventListener('mouseleave', () => {
            logo.style.filter = '';
        });
    }
}

// Dynamic Navbar Transparency
document.addEventListener('DOMContentLoaded', function() {
    const navbar = document.querySelector('.navbar');
    
    if (navbar) {
        window.addEventListener('scroll', function() {
            const scrolled = window.pageYOffset;
            const rate = scrolled * -0.01;
            
            if (scrolled > 50) {
                navbar.classList.add('scrolled');
                // Gradually increase opacity as user scrolls
                const opacity = Math.min(0.4 + (scrolled / 1000), 0.8);
                navbar.style.background = `rgba(26, 95, 63, ${opacity}) !important`;
            } else {
                navbar.classList.remove('scrolled');
                navbar.style.background = 'rgba(26, 95, 63, 0.15) !important';
            }
        });
    }
});

// Form Handlers
function initializeFormHandlers() {
    // Contact form
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            validateContactForm(e);
        });
    }

    // Consultation form
    const consultationForm = document.getElementById('consultationForm');
    if (consultationForm) {
        consultationForm.addEventListener('submit', function(e) {
            validateConsultationForm(e);
        });
    }

    // Quote form
    const quoteForm = document.getElementById('quoteForm');
    if (quoteForm) {
        quoteForm.addEventListener('submit', function(e) {
            validateQuoteForm(e);
        });
    }

    // Hero Quote form (on landing page)
    const heroQuoteForm = document.getElementById('heroQuoteForm');
    if (heroQuoteForm) {
        heroQuoteForm.addEventListener('submit', function(e) {
            validateHeroQuoteForm(e);
        });
    }
}

// Modal Handlers
function initializeModalHandlers() {
    // Bootstrap modal events
    const modals = document.querySelectorAll('.modal');
    modals.forEach(function(modal) {
        modal.addEventListener('shown.bs.modal', function() {
            const firstInput = modal.querySelector('input:not([type="hidden"]), select, textarea');
            if (firstInput) {
                firstInput.focus();
            }
        });
    });
}

// Responsive Features
function initializeResponsiveFeatures() {
    // Handle viewport changes
    let resizeTimer;
    window.addEventListener('resize', function() {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(function() {
            handleViewportChange();
        }, 250);
    });

    // Initial viewport check
    handleViewportChange();
}

function handleViewportChange() {
    const isMobile = window.innerWidth < 768;
    const dashboard = document.querySelector('.dashboard-content');

    if (dashboard) {
        if (isMobile) {
            dashboard.classList.add('mobile-view');
        } else {
            dashboard.classList.remove('mobile-view');
        }
    }
}

// Dashboard Metrics Update
function updateDashboardMetrics() {
    if (typeof fetch === 'undefined') {
        return; // Skip if fetch is not available
    }

    fetch('/api/dashboard/metrics')
        .then(function(response) {
            if (response.ok) {
                return response.json();
            }
            throw new Error('Failed to fetch metrics');
        })
        .then(function(data) {
            updateMetricCards(data);
        })
        .catch(function(error) {
            console.log('Metrics update skipped:', error.message);
        });
}

function updateMetricCards(data) {
    // Update metric values if elements exist
    const elements = {
        totalRequests: document.querySelector('[data-metric="total-requests"]'),
        pendingRequests: document.querySelector('[data-metric="pending-requests"]'),
        totalMessages: document.querySelector('[data-metric="total-messages"]'),
        weekAppointments: document.querySelector('[data-metric="week-appointments"]')
    };

    Object.keys(elements).forEach(function(key) {
        const element = elements[key];
        if (element && data[key] !== undefined) {
            element.textContent = data[key];
        }
    });
}

// Form Validation Functions
function validateContactForm(e) {
    const form = e.target;
    const name = form.querySelector('[name="contact_name"]');
    const email = form.querySelector('[name="contact_email"]');
    const message = form.querySelector('[name="contact_message"]');

    let isValid = true;
    const errors = [];

    if (!name || !name.value.trim()) {
        errors.push('Name is required');
        isValid = false;
    }

    if (!email || !email.value.trim()) {
        errors.push('Email is required');
        isValid = false;
    } else if (!isValidEmail(email.value)) {
        errors.push('Please enter a valid email address');
        isValid = false;
    }

    if (!message || !message.value.trim()) {
        errors.push('Message is required');
        isValid = false;
    }

    if (!isValid) {
        e.preventDefault();
        showValidationErrors(errors);
    }
}

function validateConsultationForm(e) {
    const form = e.target;
    const name = form.querySelector('[name="name"]');
    const email = form.querySelector('[name="email"]');
    const phone = form.querySelector('[name="phone"]');
    const service = form.querySelector('[name="service"]');

    let isValid = true;
    const errors = [];

    if (!name || !name.value.trim()) {
        errors.push('Name is required');
        isValid = false;
    }

    if (!email || !email.value.trim()) {
        errors.push('Email is required');
        isValid = false;
    } else if (!isValidEmail(email.value)) {
        errors.push('Please enter a valid email address');
        isValid = false;
    }

    if (!phone || !phone.value.trim()) {
        errors.push('Phone number is required');
        isValid = false;
    }

    if (!service || !service.value) {
        errors.push('Please select a service');
        isValid = false;
    }

    if (!isValid) {
        e.preventDefault();
        showValidationErrors(errors);
    }
}

function validateQuoteForm(e) {
    const form = e.target;
    const customer = form.querySelector('[name="customer"]');
    const phone = form.querySelector('[name="phone"]');
    const serviceType = form.querySelector('[name="serviceType"]');
    const price = form.querySelector('[name="price"]');

    let isValid = true;
    const errors = [];

    if (!customer || !customer.value.trim()) {
        errors.push('Customer name is required');
        isValid = false;
    }

    if (!phone || !phone.value.trim()) {
        errors.push('Phone number is required');
        isValid = false;
    }

    if (!serviceType || !serviceType.value.trim()) {
        errors.push('Service type is required');
        isValid = false;
    }

    if (!price || !price.value || isNaN(parseFloat(price.value))) {
        errors.push('Valid price is required');
        isValid = false;
    }

    if (!isValid) {
        e.preventDefault();
        showValidationErrors(errors);
    }
}

function validateHeroQuoteForm(e) {
    const form = e.target;
    const name = form.querySelector('[name="name"]');
    const email = form.querySelector('[name="email"]');
    const phone = form.querySelector('[name="phone"]');
    const serviceType = form.querySelector('[name="service_type"]');

    let isValid = true;
    const errors = [];

    if (!name || !name.value.trim()) {
        errors.push('Name is required');
        isValid = false;
    }

    if (!email || !email.value.trim()) {
        errors.push('Email is required');
        isValid = false;
    } else if (!isValidEmail(email.value)) {
        errors.push('Please enter a valid email address');
        isValid = false;
    }

    if (!phone || !phone.value.trim()) {
        errors.push('Phone number is required');
        isValid = false;
    }

    if (!serviceType || !serviceType.value) {
        errors.push('Please select a service type');
        isValid = false;
    }

    if (!isValid) {
        e.preventDefault();
        showValidationErrors(errors);
    } else {
        // Submit the form via AJAX or redirect to quote page
        e.preventDefault();
        submitHeroQuoteForm(form);
    }
}

function submitHeroQuoteForm(form) {
    const formData = new FormData(form);
    const quoteData = Object.fromEntries(formData.entries());
    
    // Show loading state
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn.innerHTML;
    submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
    submitBtn.disabled = true;

    // Submit to backend
    fetch('/contact', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            contact_name: quoteData.name,
            contact_email: quoteData.email,
            contact_phone: quoteData.phone,
            contact_message: `Service Request: ${quoteData.service_type}\n\nDescription: ${quoteData.description || 'No additional details provided'}`,
            service_type: quoteData.service_type
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Show success message
            submitBtn.innerHTML = '<i class="fas fa-check me-2"></i>Quote Submitted!';
            submitBtn.classList.remove('btn-primary');
            submitBtn.classList.add('btn-success');
            
            // Reset form after delay
            setTimeout(() => {
                form.reset();
                submitBtn.innerHTML = originalText;
                submitBtn.disabled = false;
                submitBtn.classList.remove('btn-success');
                submitBtn.classList.add('btn-primary');
            }, 3000);
        } else {
            throw new Error(data.error || 'Submission failed');
        }
    })
    .catch(error => {
        console.error('Error submitting quote:', error);
        submitBtn.innerHTML = originalText;
        submitBtn.disabled = false;
        alert('There was an error submitting your quote. Please try again or call us directly.');
    });
}

// Utility Functions
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

function showValidationErrors(errors) {
    let errorMessage = 'Please correct the following errors:\n\n';
    errors.forEach(function(error) {
        errorMessage += '• ' + error + '\n';
    });
    alert(errorMessage);
}

// API Helper Functions
function makeRequest(url, options) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        }
    };

    const finalOptions = Object.assign({}, defaultOptions, options || {});

    return fetch(url, finalOptions)
        .then(function(response) {
            if (!response.ok) {
                throw new Error('Request failed: ' + response.status);
            }
            return response.json();
        });
}

// Admin-specific functions
function viewBooking(bookingId) {
    if (confirm('View booking details for ID: ' + bookingId + '?')) {
        window.location.href = '/admin/booking/' + bookingId;
    }
}

function updateStatus(bookingId) {
    const newStatus = prompt('Enter new status (pending, confirmed, completed, cancelled):');
    if (newStatus && ['pending', 'confirmed', 'completed', 'cancelled'].includes(newStatus.toLowerCase())) {
        const form = document.createElement('form');
        form.method = 'POST';
        form.action = '/admin/booking/' + bookingId + '/update';

        const statusInput = document.createElement('input');
        statusInput.type = 'hidden';
        statusInput.name = 'status';
        statusInput.value = newStatus.toLowerCase();

        form.appendChild(statusInput);
        document.body.appendChild(form);
        form.submit();
    }
}

function viewMessage(messageId) {
    if (confirm('View message details for ID: ' + messageId + '?')) {
        window.location.href = '/admin/message/' + messageId;
    }
}

function markRead(messageId) {
    if (confirm('Mark message as read?')) {
        window.location.href = '/admin/message/' + messageId + '/read';
    }
}

function markNotificationComplete(notificationId) {
    if (confirm('Mark this notification as complete?')) {
        makeRequest('/admin/notifications/' + notificationId + '/complete', {
            method: 'POST'
        })
        .then(function(data) {
            if (data.success) {
                location.reload();
            } else {
                alert('Error: ' + (data.error || 'Unknown error'));
            }
        })
        .catch(function(error) {
            alert('Error: ' + error.message);
        });
    }
}

// Health check function
function performHealthCheck() {
    makeRequest('/api/health-check')
        .then(function(data) {
            console.log('Health check passed:', data);
        })
        .catch(function(error) {
            console.log('Health check failed:', error.message);
        });
}

// Auto-refresh dashboard functionality
function refreshDashboard() {
    if (window.location.pathname.includes('/admin/dashboard')) {
        location.reload();
    }
}

// Initialize auto-refresh every 60 seconds for admin dashboard
if (window.location.pathname.includes('/admin/dashboard')) {
    setInterval(refreshDashboard, 60000);
}

// Global search functionality
function performGlobalSearch(query) {
    // Implementation would be added here
    console.log('Global search for:', query);
}

// Navigation function for admin sections
function navigateToSection(url) {
    // Remove the onclick event to prevent recursion
    window.location.href = url;
}

// Error handling for undefined functions
window.addEventListener('error', function(e) {
    if (e.message.includes('is not defined')) {
        console.warn('Function not defined:', e.message);
        return true; // Prevent default error handling
    }
});

// Form submission
document.addEventListener('DOMContentLoaded', function() {
    const createJobForm = document.getElementById('createJobForm');
    if (createJobForm) {
        createJobForm.addEventListener('submit', function(e) {
            e.preventDefault();

            const formData = new FormData(this);
            const jobData = Object.fromEntries(formData.entries());

            fetch('/api/admin/jobs', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(jobData)
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    if (typeof bootstrap !== 'undefined') {
                        bootstrap.Modal.getInstance(document.getElementById('createJobModal')).hide();
                    }
                    location.reload();
                } else {
                    alert('Error creating job: ' + result.error);
                }
            })
            .catch(error => {
                console.error('Error creating job:', error);
                alert('Error creating job');
            });
        });
    }

    // Initialize tooltips
    if (typeof bootstrap !== 'undefined') {
        document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
            new bootstrap.Tooltip(el);
        });
    } else {
        // Retry after delay
        setTimeout(function() {
            if (typeof bootstrap !== 'undefined') {
                document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
                    new bootstrap.Tooltip(el);
                });
            }
        }, 1000);
    }
});

// Document ready handler
document.addEventListener('DOMContentLoaded', function() {
    // Only load dashboard data if we're on a dashboard page
    if (document.getElementById('staff-status') || document.getElementById('job-status')) {
        loadDashboardData();
    }

    // Initialize other page-specific functionality
    initializePageFunctions();
});

function initializePageFunctions() {
    // Initialize any page-specific JavaScript functionality
    console.log('Page functions initialized');
}

// Export functions for global access
window.spankksApp = {
    viewBooking: viewBooking,
    updateStatus: updateStatus,
    viewMessage: viewMessage,
    markRead: markRead,
    markNotificationComplete: markNotificationComplete,
    refreshDashboard: refreshDashboard,
    performHealthCheck: performHealthCheck
};

// Main JavaScript functionality for Indoor Comfort Systems
console.log('Indoor Comfort Systems loaded');

// Quick Actions functionality
function createQuote() {
    console.log('Creating new quote...');
    window.location.href = '/admin/sections/quote-builder';
}

function scheduleJob() {
    console.log('Opening calendar for job scheduling...');
    window.location.href = '/admin/sections/calendar';
}

function manageInventory() {
    console.log('Opening inventory management...');
    window.location.href = '/admin/sections/inventory';
}

function viewReports() {
    console.log('Opening analytics reports...');
    window.location.href = '/admin/sections/analytics';
}

// Dashboard functions
function loadDashboardData() {
    console.log('Loading dashboard data...');
    loadStaffData();
    loadJobData();
}

function loadStaffData() {
    fetch('/api/staff/all')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                currentStaff = data.staff;
                updateStaffStatus(data.staff);
            } else {
                console.error('Error loading staff:', data.error);
                updateStaffStatus([]);
            }
        })
        .catch(error => {
            console.error('Error loading staff:', error);
            updateStaffStatus([]);
        });
}

function loadJobData() {
    fetch('/api/jobs')
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                currentJobs = data.jobs;
                updateJobStatus(data.jobs);
            } else {
                console.error('Error loading jobs:', data.error);
                updateJobStatus([]);
            }
        })
        .catch(error => {
            console.error('Error loading jobs:', error);
            updateJobStatus([]);
        });
}

function updateStaffStatus(staff) {
    const staffContainer = document.getElementById('staff-status');
    if (staffContainer) {
        if (staff && staff.length > 0) {
            staffContainer.innerHTML = staff.map(member => 
                `<div class="staff-member">
                    <span class="${member.current_status || 'available'}">${member.name || 'Unknown'}</span>
                </div>`
            ).join('');
        } else {
            staffContainer.innerHTML = '<div class="text-muted">No staff data available</div>';
        }
    }
}

function updateJobStatus(jobs) {
    const jobsContainer = document.getElementById('job-status');
    if (jobsContainer) {
        if (jobs && jobs.length > 0) {
            jobsContainer.innerHTML = jobs.map(job => 
                `<div class="job-item">
                    <span class="job-title">${job.title || job.job_title || 'Untitled Job'}</span>
                    <span class="job-status ${job.status || 'pending'}">${job.status || 'pending'}</span>
                </div>`
            ).join('');
        } else {
            jobsContainer.innerHTML = '<div class="text-muted">No active jobs</div>';
        }
    }
}