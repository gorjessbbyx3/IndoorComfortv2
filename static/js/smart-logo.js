/**
 * Smart Logo Placement with Contextual Background Detection
 * Automatically adjusts logo appearance based on background contrast
 */

class SmartLogoManager {
    constructor() {
        this.logo = null;
        this.navbar = null;
        this.isInitialized = false;
        this.observer = null;
        this.scrollHandler = null;
        
        // Configuration
        this.config = {
            lightThreshold: 128,
            contrastRatio: 4.5,
            animationDuration: 300,
            scrollThreshold: 100,
            backgroundSampleSize: 20
        };
        
        this.init();
    }
    
    init() {
        if (this.isInitialized) return;
        
        // Wait for DOM to be ready
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.setup());
        } else {
            this.setup();
        }
    }
    
    setup() {
        this.logo = document.querySelector('.navbar-logo');
        this.navbar = document.querySelector('.navbar');
        
        if (!this.logo || !this.navbar) {
            console.warn('Smart Logo: Required elements not found');
            return;
        }
        
        this.createLogoVariants();
        this.setupEventListeners();
        this.startBackgroundMonitoring();
        this.isInitialized = true;
        
        console.log('Smart Logo Manager initialized');
    }
    
    createLogoVariants() {
        // Create different logo variants for different backgrounds
        const logoContainer = this.logo.parentElement;
        
        // Original logo (dark backgrounds)
        this.logo.classList.add('logo-variant', 'logo-light');
        
        // Create inverted logo for light backgrounds
        const invertedLogo = this.logo.cloneNode(true);
        invertedLogo.classList.remove('logo-light');
        invertedLogo.classList.add('logo-dark');
        invertedLogo.style.filter = 'invert(1) brightness(0.8)';
        invertedLogo.style.display = 'none';
        
        // Create transparent background variant
        const transparentLogo = this.logo.cloneNode(true);
        transparentLogo.classList.remove('logo-light');
        transparentLogo.classList.add('logo-transparent');
        transparentLogo.style.filter = 'drop-shadow(0 2px 4px rgba(0,0,0,0.3))';
        transparentLogo.style.display = 'none';
        
        logoContainer.appendChild(invertedLogo);
        logoContainer.appendChild(transparentLogo);
        
        // Store references
        this.logoVariants = {
            light: this.logo,
            dark: invertedLogo,
            transparent: transparentLogo
        };
    }
    
    setupEventListeners() {
        // Scroll detection
        this.scrollHandler = this.debounce(() => {
            this.analyzeBackground();
        }, 100);
        
        window.addEventListener('scroll', this.scrollHandler);
        window.addEventListener('resize', this.scrollHandler);
        
        // Initial analysis
        setTimeout(() => this.analyzeBackground(), 100);
    }
    
    startBackgroundMonitoring() {
        // Use Intersection Observer for efficient background monitoring
        this.observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    this.analyzeBackground();
                }
            });
        }, {
            threshold: [0.1, 0.5, 0.9]
        });
        
        this.observer.observe(this.navbar);
    }
    
    analyzeBackground() {
        const navbarRect = this.navbar.getBoundingClientRect();
        const backgroundData = this.sampleBackgroundColors(navbarRect);
        const analysis = this.analyzeColorContrast(backgroundData);
        
        this.applyOptimalLogoVariant(analysis);
        this.adjustNavbarStyling(analysis);
    }
    
    sampleBackgroundColors(rect) {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        const samples = [];
        
        try {
            // Create a temporary canvas to sample background colors
            canvas.width = rect.width;
            canvas.height = rect.height;
            
            // Sample colors from behind the navbar
            const elementsBelow = this.getElementsBehindNavbar(rect);
            const colors = this.extractColorsFromElements(elementsBelow);
            
            return this.calculateAverageColor(colors);
        } catch (error) {
            console.warn('Smart Logo: Background sampling failed, using fallback');
            return this.getFallbackBackgroundAnalysis();
        }
    }
    
    getElementsBehindNavbar(navbarRect) {
        const elements = [];
        const samplePoints = [
            { x: navbarRect.left + navbarRect.width * 0.2, y: navbarRect.bottom + 10 },
            { x: navbarRect.left + navbarRect.width * 0.5, y: navbarRect.bottom + 10 },
            { x: navbarRect.left + navbarRect.width * 0.8, y: navbarRect.bottom + 10 }
        ];
        
        samplePoints.forEach(point => {
            const element = document.elementFromPoint(point.x, point.y);
            if (element && !elements.includes(element)) {
                elements.push(element);
            }
        });
        
        return elements;
    }
    
    extractColorsFromElements(elements) {
        const colors = [];
        
        elements.forEach(element => {
            const styles = window.getComputedStyle(element);
            const bgColor = styles.backgroundColor;
            const bgImage = styles.backgroundImage;
            
            if (bgColor && bgColor !== 'rgba(0, 0, 0, 0)') {
                colors.push(this.parseColor(bgColor));
            }
            
            // Check for gradient or image backgrounds
            if (bgImage && bgImage !== 'none') {
                colors.push(this.analyzeBackgroundImage(bgImage));
            }
        });
        
        return colors.filter(color => color !== null);
    }
    
    parseColor(colorString) {
        // Parse RGB/RGBA color strings
        const match = colorString.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*[\d.]+)?\)/);
        if (match) {
            return {
                r: parseInt(match[1]),
                g: parseInt(match[2]),
                b: parseInt(match[3])
            };
        }
        return null;
    }
    
    analyzeBackgroundImage(backgroundImage) {
        // For gradients and images, estimate average color
        if (backgroundImage.includes('gradient')) {
            return this.analyzeGradient(backgroundImage);
        }
        
        // For images, return a neutral estimation
        return { r: 128, g: 128, b: 128 };
    }
    
    analyzeGradient(gradientString) {
        // Simple gradient analysis - extract first color
        const colorMatch = gradientString.match(/rgba?\(\d+,\s*\d+,\s*\d+(?:,\s*[\d.]+)?\)/);
        if (colorMatch) {
            return this.parseColor(colorMatch[0]);
        }
        return { r: 100, g: 100, b: 100 };
    }
    
    calculateAverageColor(colors) {
        if (colors.length === 0) {
            return { r: 255, g: 255, b: 255 }; // Default to white
        }
        
        const sum = colors.reduce((acc, color) => ({
            r: acc.r + color.r,
            g: acc.g + color.g,
            b: acc.b + color.b
        }), { r: 0, g: 0, b: 0 });
        
        return {
            r: Math.round(sum.r / colors.length),
            g: Math.round(sum.g / colors.length),
            b: Math.round(sum.b / colors.length)
        };
    }
    
    getFallbackBackgroundAnalysis() {
        // Analyze current navbar background as fallback
        const navbarStyles = window.getComputedStyle(this.navbar);
        const bgColor = navbarStyles.backgroundColor;
        
        if (bgColor && bgColor !== 'rgba(0, 0, 0, 0)') {
            return this.parseColor(bgColor) || { r: 255, g: 255, b: 255 };
        }
        
        return { r: 255, g: 255, b: 255 };
    }
    
    analyzeColorContrast(backgroundColor) {
        const brightness = this.calculateBrightness(backgroundColor);
        const isLight = brightness > this.config.lightThreshold;
        
        // Determine scroll position for context
        const scrollY = window.scrollY;
        const isScrolled = scrollY > this.config.scrollThreshold;
        
        // Check if we're over a hero section or special background
        const heroSection = document.querySelector('.hero-section, .hero-section-new');
        const isOverHero = heroSection && this.isElementVisible(heroSection);
        
        return {
            backgroundColor,
            brightness,
            isLight,
            isScrolled,
            isOverHero,
            recommendedVariant: this.determineOptimalVariant(isLight, isScrolled, isOverHero)
        };
    }
    
    calculateBrightness(color) {
        // Calculate perceived brightness using relative luminance
        return (color.r * 0.299 + color.g * 0.587 + color.b * 0.114);
    }
    
    isElementVisible(element) {
        const rect = element.getBoundingClientRect();
        const navbarRect = this.navbar.getBoundingClientRect();
        
        return rect.bottom > navbarRect.top && rect.top < navbarRect.bottom;
    }
    
    determineOptimalVariant(isLight, isScrolled, isOverHero) {
        if (isOverHero) {
            return 'transparent'; // Over hero sections, use drop shadow
        } else if (isLight) {
            return 'dark'; // Light background, use dark logo
        } else {
            return 'light'; // Dark background, use light logo
        }
    }
    
    applyOptimalLogoVariant(analysis) {
        const { recommendedVariant } = analysis;
        
        // Hide all variants
        Object.values(this.logoVariants).forEach(logo => {
            logo.style.display = 'none';
            logo.style.opacity = '0';
        });
        
        // Show optimal variant with smooth transition
        const optimalLogo = this.logoVariants[recommendedVariant];
        if (optimalLogo) {
            optimalLogo.style.display = 'block';
            
            // Animate in
            setTimeout(() => {
                optimalLogo.style.transition = `opacity ${this.config.animationDuration}ms ease`;
                optimalLogo.style.opacity = '1';
            }, 10);
        }
        
        console.log(`Smart Logo: Applied ${recommendedVariant} variant (brightness: ${Math.round(analysis.brightness)})`);
    }
    
    adjustNavbarStyling(analysis) {
        const { isScrolled, isOverHero, brightness } = analysis;
        
        // Adjust navbar background based on context
        if (isOverHero && !isScrolled) {
            // Transparent navbar over hero
            this.navbar.style.background = 'rgba(255, 255, 255, 0.1)';
            this.navbar.style.backdropFilter = 'blur(10px)';
            this.navbar.classList.add('navbar-transparent');
        } else if (brightness > 200) {
            // Very light background - add subtle shadow
            this.navbar.style.background = 'rgba(255, 255, 255, 0.95)';
            this.navbar.style.boxShadow = '0 2px 10px rgba(0,0,0,0.1)';
            this.navbar.classList.remove('navbar-transparent');
        } else {
            // Standard styling
            this.navbar.style.background = 'rgba(255, 255, 255, 0.95)';
            this.navbar.style.boxShadow = '0 2px 10px rgba(0,0,0,0.1)';
            this.navbar.classList.remove('navbar-transparent');
        }
    }
    
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
    
    destroy() {
        if (this.observer) {
            this.observer.disconnect();
        }
        
        if (this.scrollHandler) {
            window.removeEventListener('scroll', this.scrollHandler);
            window.removeEventListener('resize', this.scrollHandler);
        }
        
        this.isInitialized = false;
    }
}

// Initialize Smart Logo Manager
window.smartLogoManager = new SmartLogoManager();

// Export for potential external use
window.SmartLogoManager = SmartLogoManager;