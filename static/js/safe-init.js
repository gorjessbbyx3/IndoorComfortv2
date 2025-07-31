/**
 * Safe JavaScript Initialization
 * Prevents null reference errors and ensures clean element access
 */

// Safe DOM ready handler
function safeReady(callback) {
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', callback);
    } else {
        callback();
    }
}

// Safe element selector with enhanced validation
function safeQuery(selector, parent = document) {
    try {
        // Validate selector input
        if (!selector || typeof selector !== 'string' || selector.trim() === '' || 
            selector === '#' || selector === '.' || selector === '#' + '' || selector === '.' + '') {
            console.warn('Invalid selector provided:', selector);
            return null;
        }
        
        if (!parent || typeof parent.querySelector !== 'function') {
            return null;
        }
        return parent.querySelector(selector);
    } catch (error) {
        console.warn('Invalid selector:', selector, error);
        return null;
    }
}

// Safe element selector all with enhanced validation
function safeQueryAll(selector, parent = document) {
    try {
        // Validate selector input
        if (!selector || typeof selector !== 'string' || selector.trim() === '' || 
            selector === '#' || selector === '.' || selector === '#' + '' || selector === '.' + '') {
            console.warn('Invalid selector provided:', selector);
            return [];
        }
        
        if (!parent || typeof parent.querySelectorAll !== 'function') {
            return [];
        }
        return Array.from(parent.querySelectorAll(selector));
    } catch (error) {
        console.warn('Invalid selector:', selector, error);
        return [];
    }
}

// Safe event listener addition
function safeAddEventListener(element, event, handler, options = {}) {
    if (!element || typeof element.addEventListener !== 'function') {
        return false;
    }
    
    try {
        element.addEventListener(event, handler, options);
        return true;
    } catch (error) {
        console.warn('Failed to add event listener:', error);
        return false;
    }
}

// Safe element existence check
function elementExists(selector, parent = document) {
    return safeQuery(selector, parent) !== null;
}

// Safe form data extraction
function safeFormData(form) {
    if (!form || typeof form.querySelector !== 'function') {
        return {};
    }
    
    const data = {};
    const inputs = safeQueryAll('input, select, textarea', form);
    
    inputs.forEach(input => {
        if (input.name && input.value !== undefined) {
            data[input.name] = input.value;
        }
    });
    
    return data;
}

// Export to global scope for use in other scripts
window.safeUtils = {
    ready: safeReady,
    query: safeQuery,
    queryAll: safeQueryAll,
    addEventListener: safeAddEventListener,
    exists: elementExists,
    formData: safeFormData
};

// Global querySelector protection to prevent console errors
(function() {
    const originalQuerySelector = Document.prototype.querySelector;
    const originalQuerySelectorAll = Document.prototype.querySelectorAll;
    
    Document.prototype.querySelector = function(selector) {
        if (!selector || typeof selector !== 'string' || selector.trim() === '' || 
            selector === '#' || selector === '.' || selector === '#' + '' || selector === '.' + '') {
            console.warn('Prevented invalid querySelector call with selector:', selector);
            return null;
        }
        try {
            return originalQuerySelector.call(this, selector);
        } catch (error) {
            console.warn('querySelector error prevented:', error.message, 'Selector:', selector);
            return null;
        }
    };
    
    Document.prototype.querySelectorAll = function(selector) {
        if (!selector || typeof selector !== 'string' || selector.trim() === '' || 
            selector === '#' || selector === '.' || selector === '#' + '' || selector === '.' + '') {
            console.warn('Prevented invalid querySelectorAll call with selector:', selector);
            return document.createDocumentFragment().querySelectorAll('div'); // Return empty NodeList
        }
        try {
            return originalQuerySelectorAll.call(this, selector);
        } catch (error) {
            console.warn('querySelectorAll error prevented:', error.message, 'Selector:', selector);
            return document.createDocumentFragment().querySelectorAll('div'); // Return empty NodeList
        }
    };
})();

// Initialize safe utilities
console.log('Safe initialization utilities loaded');