/**
 * Secure Digital Voting System - JavaScript
 * Handles frontend functionality and interactions
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize any global functionality
    console.log('Secure Digital Voting System loaded');
    
    // Add smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });
    
    // Initialize mobile navigation toggle
    initMobileNav();
});

/**
 * Mobile Navigation Toggle
 */
function initMobileNav() {
    const navToggle = document.querySelector('.nav-toggle');
    const navMenu = document.querySelector('.nav-menu');
    
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
        });
    }
}

/**
 * Toggle Password Visibility
 */
function togglePassword() {
    const passwordInput = document.getElementById('password');
    const toggleBtn = document.querySelector('.toggle-password i');
    
    if (passwordInput && toggleBtn) {
        if (passwordInput.type === 'password') {
            passwordInput.type = 'text';
            toggleBtn.classList.remove('fa-eye');
            toggleBtn.classList.add('fa-eye-slash');
        } else {
            passwordInput.type = 'password';
            toggleBtn.classList.remove('fa-eye-slash');
            toggleBtn.classList.add('fa-eye');
        }
    }
}

/**
 * Show Message/Notification
 */
function showMessage(message, type = 'info') {
    // Remove existing messages
    const existingMessages = document.querySelectorAll('.message');
    existingMessages.forEach(msg => msg.remove());
    
    // Create message element
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    messageDiv.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle'}"></i>
        ${message}
    `;
    
    // Insert after the form or at the top of the container
    const container = document.querySelector('.auth-form, .vote-container, .verify-form-card');
    if (container) {
        container.insertBefore(messageDiv, container.firstChild);
    }
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        messageDiv.remove();
    }, 5000);
}

/**
 * Form Validation
 */
function validateForm(formId) {
    const form = document.getElementById(formId);
    if (!form) return true;
    
    const inputs = form.querySelectorAll('input[required]');
    let isValid = true;
    
    inputs.forEach(input => {
        if (!input.value.trim()) {
            input.classList.add('error');
            isValid = false;
        } else {
            input.classList.remove('error');
        }
    });
    
    return isValid;
}

/**
 * Copy to Clipboard
 */
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            showMessage('Copied to clipboard!', 'success');
        }).catch(() => {
            showMessage('Failed to copy', 'error');
        });
    } else {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = text;
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        showMessage('Copied to clipboard!', 'success');
    }
}

/**
 * Format Date
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Animate Progress Bars
 */
function animateProgressBars() {
    const progressBars = document.querySelectorAll('.vote-bar-fill');
    
    progressBars.forEach(bar => {
        const width = bar.style.width;
        bar.style.width = '0';
        setTimeout(() => {
            bar.style.width = width;
        }, 100);
    });
}

/**
 * Blockchain Animation Controller
 */
class BlockchainVisualizer {
    constructor() {
        this.blocks = document.querySelectorAll('.block');
        this.chainLinks = document.querySelectorAll('.chain-link');
    }
    
    startAnimation() {
        this.blocks.forEach((block, index) => {
            block.style.animationDelay = `${index * 0.5}s`;
        });
    }
    
    stopAnimation() {
        this.blocks.forEach(block => {
            block.style.animation = 'none';
        });
    }
}

// Initialize blockchain visualizer if on homepage
document.addEventListener('DOMContentLoaded', () => {
    const visualizer = new BlockchainVisualizer();
    visualizer.startAnimation();
});

/**
 * API Request Helper
 */
async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(url, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers
            }
        });
        
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        return { status: 'error', message: 'Network error occurred' };
    }
}

/**
 * Poll for Election Status
 */
let electionStatusInterval;

function startElectionStatusPolling() {
    electionStatusInterval = setInterval(async () => {
        try {
            const status = await apiRequest('/api/election/status');
            // Update UI based on status
            updateElectionStatusUI(status);
        } catch (error) {
            console.error('Error polling election status:', error);
        }
    }, 10000); // Poll every 10 seconds
}

function stopElectionStatusPolling() {
    if (electionStatusInterval) {
        clearInterval(electionStatusInterval);
    }
}

function updateElectionStatusUI(status) {
    const statusElement = document.querySelector('.election-status');
    if (statusElement) {
        statusElement.textContent = status.status.toUpperCase();
        statusElement.className = `election-status status-${status.status}`;
    }
}

/**
 * Logout Handler
 */
function handleLogout() {
    fetch('/logout', {
        method: 'GET'
    }).then(() => {
        window.location.href = '/';
    }).catch(error => {
        console.error('Logout error:', error);
        window.location.href = '/';
    });
}

/**
 * Keyboard Shortcuts
 */
document.addEventListener('keydown', function(e) {
    // Escape key to close modals
    if (e.key === 'Escape') {
        const modals = document.querySelectorAll('.modal.active');
        modals.forEach(modal => {
            modal.classList.remove('active');
        });
    }
    
    // Ctrl+Enter to submit forms
    if (e.ctrlKey && e.key === 'Enter') {
        const activeForm = document.querySelector('form:focus-within');
        if (activeForm) {
            activeForm.submit();
        }
    }
});

/**
 * Loading Spinner
 */
function showLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
        element.disabled = true;
    }
}

function hideLoading(elementId, originalText) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = originalText;
        element.disabled = false;
    }
}

/**
 * Confirm Action
 */
function confirmAction(message) {
    return confirm(message || 'Are you sure you want to perform this action?');
}

/**
 * Handle WebSocket for real-time updates (future enhancement)
 */
class RealTimeUpdater {
    constructor(url) {
        this.url = url;
        this.socket = null;
    }
    
    connect() {
        // Placeholder for WebSocket connection
        // Can be implemented for real-time vote counting
    }
    
    disconnect() {
        if (this.socket) {
            this.socket.close();
        }
    }
}

// Export functions for global use
window.SecureVoting = {
    togglePassword,
    showMessage,
    validateForm,
    copyToClipboard,
    formatDate,
    animateProgressBars,
    apiRequest,
    confirmAction,
    showLoading,
    hideLoading
};
