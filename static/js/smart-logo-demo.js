/**
 * Smart Logo Demo and Testing Functions
 * Provides visual feedback and testing capabilities for the smart logo system
 */

class SmartLogoDemo {
    constructor() {
        this.isEnabled = false;
        this.debugPanel = null;
        this.init();
    }
    
    init() {
        // Add demo controls after Smart Logo Manager is initialized
        setTimeout(() => {
            this.createDemoControls();
            this.attachEventListeners();
        }, 1000);
    }
    
    createDemoControls() {
        // Create floating demo panel
        this.debugPanel = document.createElement('div');
        this.debugPanel.id = 'smart-logo-debug';
        this.debugPanel.innerHTML = `
            <div class="debug-header">
                <h4>Smart Logo Demo</h4>
                <button class="btn-close" onclick="smartLogoDemo.toggleDemo()">×</button>
            </div>
            <div class="debug-content">
                <div class="status-info">
                    <div><strong>Current Variant:</strong> <span id="current-variant">-</span></div>
                    <div><strong>Background Brightness:</strong> <span id="bg-brightness">-</span></div>
                    <div><strong>Scroll Position:</strong> <span id="scroll-pos">-</span></div>
                    <div><strong>Over Hero:</strong> <span id="over-hero">-</span></div>
                </div>
                <div class="demo-controls">
                    <button onclick="smartLogoDemo.simulateLight()" class="demo-btn">Test Light BG</button>
                    <button onclick="smartLogoDemo.simulateDark()" class="demo-btn">Test Dark BG</button>
                    <button onclick="smartLogoDemo.simulateHero()" class="demo-btn">Test Hero Mode</button>
                    <button onclick="smartLogoDemo.reset()" class="demo-btn">Reset</button>
                </div>
                <div class="background-samples" id="bg-samples"></div>
            </div>
        `;
        
        // Add styles
        const styles = document.createElement('style');
        styles.textContent = `
            #smart-logo-debug {
                position: fixed;
                top: 100px;
                right: 20px;
                width: 280px;
                background: rgba(0,0,0,0.9);
                color: white;
                border-radius: 10px;
                padding: 0;
                z-index: 9999;
                font-family: 'Courier New', monospace;
                font-size: 12px;
                box-shadow: 0 4px 20px rgba(0,0,0,0.3);
                display: none;
            }
            
            #smart-logo-debug.active {
                display: block;
            }
            
            .debug-header {
                background: #333;
                padding: 10px 15px;
                border-radius: 10px 10px 0 0;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            
            .debug-header h4 {
                margin: 0;
                font-size: 14px;
                color: #ffc107;
            }
            
            .btn-close {
                background: none;
                border: none;
                color: white;
                font-size: 18px;
                cursor: pointer;
                padding: 0;
                width: 20px;
                height: 20px;
            }
            
            .debug-content {
                padding: 15px;
            }
            
            .status-info {
                margin-bottom: 15px;
            }
            
            .status-info div {
                margin-bottom: 5px;
                padding: 3px 0;
                border-bottom: 1px solid #444;
            }
            
            .demo-controls {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 8px;
                margin-bottom: 15px;
            }
            
            .demo-btn {
                background: #007bff;
                color: white;
                border: none;
                padding: 8px 12px;
                border-radius: 4px;
                cursor: pointer;
                font-size: 11px;
                transition: background 0.2s;
            }
            
            .demo-btn:hover {
                background: #0056b3;
            }
            
            .background-samples {
                margin-top: 10px;
            }
            
            .bg-sample {
                display: flex;
                justify-content: space-between;
                padding: 3px 0;
                font-size: 10px;
                border-bottom: 1px solid #555;
            }
            
            .color-preview {
                width: 15px;
                height: 15px;
                border-radius: 2px;
                border: 1px solid #666;
            }
        `;
        
        document.head.appendChild(styles);
        document.body.appendChild(this.debugPanel);
        
        // Create toggle button
        const toggleBtn = document.createElement('button');
        toggleBtn.innerHTML = '🔍';
        toggleBtn.style.cssText = `
            position: fixed;
            top: 120px;
            right: 20px;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            background: #ffc107;
            border: none;
            font-size: 20px;
            cursor: pointer;
            z-index: 10000;
            box-shadow: 0 2px 10px rgba(0,0,0,0.3);
        `;
        toggleBtn.onclick = () => this.toggleDemo();
        document.body.appendChild(toggleBtn);
    }
    
    toggleDemo() {
        this.isEnabled = !this.isEnabled;
        this.debugPanel.classList.toggle('active', this.isEnabled);
        
        if (this.isEnabled) {
            this.startMonitoring();
        } else {
            this.stopMonitoring();
        }
    }
    
    startMonitoring() {
        this.monitorInterval = setInterval(() => {
            this.updateDebugInfo();
        }, 200);
        
        console.log('Smart Logo Demo: Monitoring started');
    }
    
    stopMonitoring() {
        if (this.monitorInterval) {
            clearInterval(this.monitorInterval);
        }
        console.log('Smart Logo Demo: Monitoring stopped');
    }
    
    updateDebugInfo() {
        if (!window.smartLogoManager) return;
        
        const manager = window.smartLogoManager;
        const scrollY = window.scrollY;
        const heroSection = document.querySelector('.hero-section, .hero-section-new');
        const isOverHero = heroSection && this.isElementVisible(heroSection, manager.navbar);
        
        // Sample background color
        const navbarRect = manager.navbar.getBoundingClientRect();
        const elementsBelow = this.getElementsBehindNavbar(navbarRect);
        const colors = this.extractColorsFromElements(elementsBelow);
        const avgColor = this.calculateAverageColor(colors);
        const brightness = this.calculateBrightness(avgColor);
        
        // Update debug panel
        this.updateElement('current-variant', this.getCurrentVariant());
        this.updateElement('bg-brightness', Math.round(brightness));
        this.updateElement('scroll-pos', Math.round(scrollY));
        this.updateElement('over-hero', isOverHero ? 'Yes' : 'No');
        
        // Update background samples
        this.updateBackgroundSamples(colors);
    }
    
    getCurrentVariant() {
        const variants = ['light', 'dark', 'transparent'];
        for (let variant of variants) {
            const logo = document.querySelector(`.logo-${variant}`);
            if (logo && logo.style.display !== 'none' && logo.style.opacity !== '0') {
                return variant;
            }
        }
        return 'unknown';
    }
    
    updateElement(id, value) {
        const element = document.getElementById(id);
        if (element) {
            element.textContent = value;
        }
    }
    
    updateBackgroundSamples(colors) {
        const container = document.getElementById('bg-samples');
        if (!container) return;
        
        container.innerHTML = '<strong>Background Samples:</strong>';
        colors.slice(0, 3).forEach((color, index) => {
            const sample = document.createElement('div');
            sample.className = 'bg-sample';
            sample.innerHTML = `
                <span>Sample ${index + 1}</span>
                <div class="color-preview" style="background: rgb(${color.r}, ${color.g}, ${color.b})"></div>
            `;
            container.appendChild(sample);
        });
    }
    
    // Test functions
    simulateLight() {
        this.applyTestBackground('rgba(255, 255, 255, 0.95)');
        console.log('Smart Logo Demo: Simulating light background');
    }
    
    simulateDark() {
        this.applyTestBackground('rgba(30, 30, 30, 0.95)');
        console.log('Smart Logo Demo: Simulating dark background');
    }
    
    simulateHero() {
        this.applyTestBackground('linear-gradient(135deg, rgba(30, 60, 114, 0.9) 0%, rgba(42, 82, 152, 0.8) 100%)');
        window.scrollTo(0, 0); 0);
        console.log('Smart Logo Demo: Simulating hero section');
    }
    
    applyTestBackground(background) {
        const navbar = document.querySelector('.navbar');
        if (navbar) {
            navbar.style.background = background;
            navbar.style.transition = 'background 0.3s ease';
            
            // Force logo analysis
            if (window.smartLogoManager) {
                setTimeout(() => {
                    window.smartLogoManager.analyzeBackground();
                }, 100);
            }
        }
    }
    
    reset() {
        const navbar = document.querySelector('.navbar');
        if (navbar) {
            navbar.style.background = '';
            navbar.classList.remove('navbar-transparent');
        }
        
        if (window.smartLogoManager) {
            window.smartLogoManager.analyzeBackground();
        }
        
        console.log('Smart Logo Demo: Reset to original state');
    }
    
    attachEventListeners() {
        // Listen for scroll events to update demo
        window.addEventListener('scroll', () => {
            if (this.isEnabled) {
                this.updateDebugInfo();
            }
        });
        
        // Listen for resize events
        window.addEventListener('resize', () => {
            if (this.isEnabled) {
                setTimeout(() => this.updateDebugInfo(), 100);
            }
        });
    }
    
    // Helper functions (copied from SmartLogoManager for consistency)
    isElementVisible(element, navbar) {
        const rect = element.getBoundingClientRect();
        const navbarRect = navbar.getBoundingClientRect();
        return rect.bottom > navbarRect.top && rect.top < navbarRect.bottom;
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
            
            if (bgColor && bgColor !== 'rgba(0, 0, 0, 0)') {
                const parsed = this.parseColor(bgColor);
                if (parsed) colors.push(parsed);
            }
        });
        
        return colors.length > 0 ? colors : [{ r: 255, g: 255, b: 255 }];
    }
    
    parseColor(colorString) {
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
    
    calculateAverageColor(colors) {
        if (colors.length === 0) return { r: 255, g: 255, b: 255 };
        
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
    
    calculateBrightness(color) {
        return (color.r * 0.299 + color.g * 0.587 + color.b * 0.114);
    }
}

// Initialize demo after page load
window.addEventListener('load', () => {
    window.smartLogoDemo = new SmartLogoDemo();
    console.log('Smart Logo Demo initialized - Click the 🔍 button to start testing!');
});