// Global app functionality

// Auto-dismiss alerts after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert.classList.contains('show')) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 5000);
    });
});

// Copy to clipboard functionality
function copyToClipboard(text) {
    if (navigator.clipboard && window.isSecureContext) {
        return navigator.clipboard.writeText(text);
    } else {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = text;
        textArea.style.position = 'absolute';
        textArea.style.left = '-999999px';
        document.body.prepend(textArea);
        textArea.select();
        try {
            document.execCommand('copy');
        } catch (error) {
            console.error(error);
        } finally {
            textArea.remove();
        }
    }
}

// Format satoshi amounts
function formatSats(sats) {
    return new Intl.NumberFormat().format(sats) + ' sats';
}

// Show loading state on buttons
function showButtonLoading(button, loadingText = 'Loading...') {
    const originalText = button.innerHTML;
    button.innerHTML = `<div class="spinner-border spinner-border-sm me-2" role="status"></div>${loadingText}`;
    button.disabled = true;
    
    return function() {
        button.innerHTML = originalText;
        button.disabled = false;
    };
}

// Show toast notifications
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container') || createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Remove from DOM after hiding
    toast.addEventListener('hidden.bs.toast', () => {
        toast.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    container.style.zIndex = '9999';
    document.body.appendChild(container);
    return container;
}

// Validate Lightning Network invoice
function validateLightningInvoice(invoice) {
    if (!invoice) return false;
    
    // Basic validation - starts with ln and looks like a Lightning invoice
    const trimmed = invoice.trim().toLowerCase();
    return trimmed.startsWith('ln') && trimmed.length > 50;
}

// Format time ago
function timeAgo(timestamp) {
    const now = new Date();
    const time = new Date(timestamp);
    const diffInSeconds = Math.floor((now - time) / 1000);
    
    if (diffInSeconds < 60) {
        return 'just now';
    } else if (diffInSeconds < 3600) {
        const minutes = Math.floor(diffInSeconds / 60);
        return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
    } else if (diffInSeconds < 86400) {
        const hours = Math.floor(diffInSeconds / 3600);
        return `${hours} hour${hours > 1 ? 's' : ''} ago`;
    } else {
        const days = Math.floor(diffInSeconds / 86400);
        return `${days} day${days > 1 ? 's' : ''} ago`;
    }
}

// Handle form submissions with loading states
document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form[data-loading]');
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                showButtonLoading(submitBtn, 'Processing...');
            }
        });
    });
});

// Auto-refresh functionality for game rooms
class GameRoomPoller {
    constructor(gameId, interval = 3000) {
        this.gameId = gameId;
        this.interval = interval;
        this.pollerId = null;
        this.lastState = null;
    }
    
    start() {
        this.pollerId = setInterval(() => {
            this.checkGameStatus();
        }, this.interval);
    }
    
    stop() {
        if (this.pollerId) {
            clearInterval(this.pollerId);
            this.pollerId = null;
        }
    }
    
    async checkGameStatus() {
        try {
            const response = await fetch(`/api/game/${this.gameId}/status`);
            const data = await response.json();
            
            if (data.state !== this.lastState) {
                this.lastState = data.state;
                this.onStateChange(data);
            }
        } catch (error) {
            console.error('Error checking game status:', error);
        }
    }
    
    onStateChange(gameData) {
        // Override in specific implementations
        console.log('Game state changed:', gameData);
        
        // Default behavior: reload page on state change
        if (this.lastState !== null) {
            location.reload();
        }
    }
}

// Bitcoin/Lightning utilities
const BitcoinUtils = {
    // Convert between different Bitcoin units
    satsToMSats: (sats) => sats * 1000,
    msatsToSats: (msats) => Math.floor(msats / 1000),
    btcToSats: (btc) => Math.floor(btc * 100000000),
    satsToBtc: (sats) => sats / 100000000,
    
    // Format display amounts
    formatSats: (sats) => {
        return new Intl.NumberFormat().format(sats) + ' sats';
    },
    
    formatBtc: (btc) => {
        return btc.toFixed(8) + ' BTC';
    }
};
