// Modern Navigation Enhancement Script
console.log('Modern Navigation Enhancement loaded');

// Initialize modern navigation when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeModernNavigation();
});

function initializeModernNavigation() {
    const navbar = document.querySelector('.modern-nav');
    const navLinks = document.querySelectorAll('.modern-nav-link');
    const currentPath = window.location.pathname;

    // Enhanced scroll effect for glassmorphism navbar
    if (navbar) {
        window.addEventListener('scroll', function() {
            if (window.scrollY > 50) {
                navbar.classList.add('scrolled');
            } else {
                navbar.classList.remove('scrolled');
            }
        });
    }

    // Set active navigation state with modern styling
    navLinks.forEach(function(link) {
        const href = link.getAttribute('href');
        link.classList.remove('active');
        
        if (href === currentPath || 
            (href === '/' && currentPath === '/') ||
            (href !== '/' && currentPath.startsWith(href))) {
            link.classList.add('active');
        }
    });

    // Enhanced dropdown animations
    const dropdownItems = document.querySelectorAll('.modern-dropdown-item');
    dropdownItems.forEach(function(item) {
        item.addEventListener('mouseenter', function() {
            this.style.transform = 'translateX(8px)';
            const icon = this.querySelector('.dropdown-icon');
            if (icon) {
                icon.style.transform = 'scale(1.1)';
            }
        });
        
        item.addEventListener('mouseleave', function() {
            this.style.transform = 'translateX(0)';
            const icon = this.querySelector('.dropdown-icon');
            if (icon) {
                icon.style.transform = 'scale(1)';
            }
        });
    });

    // Brand logo hover animation
    const brandLogo = document.querySelector('.brand-logo');
    if (brandLogo) {
        brandLogo.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.05) rotate(2deg)';
        });
        
        brandLogo.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1) rotate(0deg)';
        });
    }

    // Modern mobile toggler animation
    const modernToggler = document.querySelector('.modern-toggler');
    if (modernToggler) {
        modernToggler.addEventListener('click', function() {
            const lines = this.querySelectorAll('.toggler-line');
            const navbarCollapse = document.querySelector('#navbarNav');
            
            // Check if menu is currently collapsed (will be expanded after click)
            setTimeout(() => {
                const isExpanded = navbarCollapse.classList.contains('show');
                
                lines.forEach((line, index) => {
                    if (isExpanded) {
                        // Menu is now open - transform to X
                        if (index === 0) {
                            line.style.transform = 'rotate(45deg) translate(6px, 6px)';
                        } else if (index === 1) {
                            line.style.opacity = '0';
                        } else if (index === 2) {
                            line.style.transform = 'rotate(-45deg) translate(6px, -6px)';
                        }
                    } else {
                        // Menu is now closed - return to hamburger
                        line.style.transform = 'none';
                        line.style.opacity = '1';
                    }
                });
            }, 10);
        });
    }

    // Close mobile menu when clicking on navigation links
    navLinks.forEach(function(link) {
        link.addEventListener('click', function() {
            const navbarCollapse = document.querySelector('#navbarNav');
            const modernToggler = document.querySelector('.modern-toggler');
            
            if (navbarCollapse && navbarCollapse.classList.contains('show') && modernToggler) {
                modernToggler.click();
            }
        });
    });

    // Phone number click-to-call enhancement
    const phoneNumber = document.querySelector('.phone-number');
    if (phoneNumber) {
        phoneNumber.style.cursor = 'pointer';
        phoneNumber.addEventListener('click', function() {
            window.location.href = 'tel:' + this.textContent.replace(/\D/g, '');
        });
    }

    // Add ripple effect to modern buttons
    const modernButtons = document.querySelectorAll('.modern-btn-primary');
    modernButtons.forEach(function(button) {
        button.addEventListener('click', function(e) {
            const ripple = document.createElement('span');
            const rect = button.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            ripple.style.cssText = `
                position: absolute;
                width: 100px;
                height: 100px;
                background: rgba(255, 255, 255, 0.3);
                border-radius: 50%;
                transform: translate(-50%, -50%) scale(0);
                animation: ripple 0.6s ease-out;
                left: ${x}px;
                top: ${y}px;
                pointer-events: none;
            `;
            
            button.appendChild(ripple);
            
            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    });

    // Add CSS for ripple animation if not exists
    if (!document.querySelector('#ripple-animation-styles')) {
        const style = document.createElement('style');
        style.id = 'ripple-animation-styles';
        style.textContent = `
            @keyframes ripple {
                from {
                    transform: translate(-50%, -50%) scale(0);
                    opacity: 1;
                }
                to {
                    transform: translate(-50%, -50%) scale(4);
                    opacity: 0;
                }
            }
        `;
        document.head.appendChild(style);
    }

    console.log('Modern Navigation initialized successfully');
}