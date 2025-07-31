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

// Safe element selector
function safeQuery(selector, parent = document) {
    try {
        if (!parent || typeof parent.querySelector !== 'function') {
            return null;
        }
        return parent.querySelector(selector);
    } catch (error) {
        console.warn('Invalid selector:', selector, error);
        return null;
    }
}

// Safe element selector all
function safeQueryAll(selector, parent = document) {
    try {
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

// Initialize safe utilities
console.log('Safe initialization utilities loaded');