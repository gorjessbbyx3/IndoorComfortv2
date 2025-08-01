
/**
 * Visual Enhancements - Modern Animation Triggers
 * Handles scroll-triggered animations and visual effects
 */

class VisualEnhancements {
    constructor() {
        this.init();
    }

    init() {
        this.setupScrollAnimations();
        this.setupHoverEffects();
        this.setupParallaxEffects();
        this.setupSmoothScrolling();
        this.addLoadingAnimations();
        this.setupScrollProgress();
        this.setupMagneticEffects();
        this.setupCounterAnimations();
    }

    setupScrollAnimations() {
        // Intersection Observer for scroll animations
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('visible');
                    
                    // Add stagger delay for child elements
                    if (entry.target.classList.contains('stagger-children')) {
                        const children = entry.target.children;
                        Array.from(children).forEach((child, index) => {
                            setTimeout(() => {
                                child.classList.add('animate-fade-in-up');
                            }, index * 100);
                        });
                    }
                }
            });
        }, observerOptions);

        // Observe elements for animation
        document.querySelectorAll('.reveal, .service-card, .feature-box, .stat-item').forEach(el => {
            observer.observe(el);
        });
    }

    setupHoverEffects() {
        // Add ripple effect to buttons
        document.querySelectorAll('.btn').forEach(button => {
            button.classList.add('btn-ripple');
            
            button.addEventListener('mouseenter', function() {
                this.style.transform = 'translateY(-2px)';
            });
            
            button.addEventListener('mouseleave', function() {
                this.style.transform = 'translateY(0)';
            });
        });

        // Add hover lift to cards
        document.querySelectorAll('.service-card, .card').forEach(card => {
            card.classList.add('hover-lift');
        });
    }

    setupParallaxEffects() {
        // Simple parallax for hero section
        const hero = document.querySelector('.hero-section');
        if (hero) {
            window.addEventListener('scroll', () => {
                const scrolled = window.pageYOffset;
                const rate = scrolled * -0.5;
                hero.style.transform = `translateY(${rate}px)`;
            });
        }
    }

    setupSmoothScrolling() {
        // Smooth scrolling for anchor links
        document.querySelectorAll('a[href^="#"]').forEach(anchor => {
            anchor.addEventListener('click', function (e) {
                e.preventDefault();
                const target = document.querySelector(this.getAttribute('href'));
                if (target) {
                    target.scrollIntoView({
                        behavior: 'smooth',
                        block: 'start'
                    });
                }
            });
        });
    }

    addLoadingAnimations() {
        // Add loading animation to page
        document.body.style.opacity = '0';
        document.body.style.transition = 'opacity 0.5s ease';
        
        window.addEventListener('load', () => {
            document.body.style.opacity = '1';
            
            // Add entrance animations to main elements
            setTimeout(() => {
                document.querySelectorAll('.navbar').forEach(nav => {
                    nav.classList.add('animate-fade-in-up');
                });
                
                document.querySelectorAll('.hero-content').forEach(hero => {
                    hero.classList.add('animate-slide-in-bottom');
                });
            }, 200);
        });
    }

    // Counter animation
    animateCounters() {
        const counters = document.querySelectorAll('[data-count]');
        
        counters.forEach(counter => {
            const target = parseInt(counter.getAttribute('data-count'));
            const duration = 2000;
            const increment = target / (duration / 16);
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
        });
    }

    // Add floating animation to icons
    addFloatingAnimation() {
        document.querySelectorAll('.service-icon, .feature-icon').forEach(icon => {
            icon.classList.add('animate-float');
        });
    }

    // Scroll Progress Indicator
    setupScrollProgress() {
        const progressBar = document.querySelector('.scroll-progress');
        if (!progressBar) return;

        window.addEventListener('scroll', () => {
            const winScroll = document.body.scrollTop || document.documentElement.scrollTop;
            const height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
            const scrolled = (winScroll / height) * 100;
            progressBar.style.width = scrolled + '%';
        });
    }

    // Magnetic Effect for Interactive Elements
    setupMagneticEffects() {
        document.querySelectorAll('.magnetic').forEach(element => {
            element.addEventListener('mousemove', (e) => {
                const rect = element.getBoundingClientRect();
                const x = e.clientX - rect.left - rect.width / 2;
                const y = e.clientY - rect.top - rect.height / 2;
                
                element.style.transform = `translate(${x * 0.1}px, ${y * 0.1}px) scale(1.05)`;
            });

            element.addEventListener('mouseleave', () => {
                element.style.transform = 'translate(0px, 0px) scale(1)';
            });
        });
    }

    // Enhanced Counter Animations
    setupCounterAnimations() {
        const counters = document.querySelectorAll('[data-count]');
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    this.animateCounter(entry.target);
                    observer.unobserve(entry.target);
                }
            });
        });

        counters.forEach(counter => observer.observe(counter));
    }

    animateCounter(element) {
        const target = parseInt(element.getAttribute('data-count'));
        const duration = 2000;
        const start = Date.now();
        
        const updateCounter = () => {
            const elapsed = Date.now() - start;
            const progress = Math.min(elapsed / duration, 1);
            const current = Math.floor(target * this.easeOutCubic(progress));
            
            element.textContent = current;
            element.classList.add('counter-animate');
            
            if (progress < 1) {
                requestAnimationFrame(updateCounter);
            } else {
                element.textContent = target;
            }
        };
        
        updateCounter();
    }

    easeOutCubic(t) {
        return 1 - Math.pow(1 - t, 3);
    }

    // Progressive enhancement for modern browsers
    addModernEffects() {
        if ('CSS' in window && CSS.supports('backdrop-filter', 'blur(10px)')) {
            document.body.classList.add('supports-backdrop-filter');
        }
        
        if ('IntersectionObserver' in window) {
            document.body.classList.add('supports-intersection-observer');
        }
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.visualEnhancements = new VisualEnhancements();
});

// Export for module use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = VisualEnhancements;
}
