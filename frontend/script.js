// Censys Host Summarizer Frontend JavaScript

// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// DOM Elements
let elements = {};

// Application State
const appState = {
    selectedIP: null,
    isLoading: false,
    availableIPs: []
};

// Initialize application when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('Censys Host Summarizer frontend loaded');
    initializeApp();
});

/**
 * Initialize the application
 */
function initializeApp() {
    // Cache DOM elements
    cacheElements();
    
    // Set up event listeners
    setupEventListeners();
    
    // Load initial data
    loadAvailableIPs();
}

/**
 * Cache frequently used DOM elements
 */
function cacheElements() {
    elements = {
        ipDropdown: document.getElementById('ip-dropdown'),
        generateSummaryBtn: document.getElementById('generate-summary-btn'),
        rawDataPlaceholder: document.getElementById('raw-data-placeholder'),
        rawDataDisplay: document.getElementById('raw-data-display'),
        rawDataLoading: document.getElementById('raw-data-loading'),
        summaryPlaceholder: document.getElementById('summary-placeholder'),
        summaryDisplay: document.getElementById('summary-display'),
        summaryLoading: document.getElementById('summary-loading'),
        errorSection: document.getElementById('error-section'),
        errorText: document.getElementById('error-text'),
        errorClose: document.getElementById('error-close'),
        dropdownLoading: document.getElementById('dropdown-loading'),
        btnText: document.querySelector('.btn-text'),
        btnLoading: document.querySelector('.btn-loading')
    };
}

/**
 * Set up event listeners
 */
function setupEventListeners() {
    // IP dropdown change handler
    elements.ipDropdown.addEventListener('change', handleIPSelection);
    
    // Generate summary button click handler
    elements.generateSummaryBtn.addEventListener('click', handleGenerateSummary);
    
    // Error close button handler
    elements.errorClose.addEventListener('click', hideError);
}

/**
 * Load available IP addresses from the backend
 */
async function loadAvailableIPs() {
    try {
        showDropdownLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/hosts`);
        
        if (!response.ok) {
            throw new Error(`Failed to load IP addresses: ${response.status} ${response.statusText}`);
        }
        
        const data = await response.json();
        
        if (!data.ips || !Array.isArray(data.ips)) {
            throw new Error('Invalid response format: expected array of IPs');
        }
        
        appState.availableIPs = data.ips;
        populateIPDropdown(data.ips);
        
    } catch (error) {
        console.error('Error loading IP addresses:', error);
        showError(`Failed to load IP addresses: ${error.message}`);
        
        // Show error state in dropdown
        elements.ipDropdown.innerHTML = '<option value="">Error loading IPs</option>';
        elements.ipDropdown.disabled = true;
        
    } finally {
        showDropdownLoading(false);
    }
}

/**
 * Populate the IP dropdown with available addresses
 * @param {Array} ips - Array of IP addresses
 */
function populateIPDropdown(ips) {
    // Clear existing options
    elements.ipDropdown.innerHTML = '';
    
    // Add default option
    const defaultOption = document.createElement('option');
    defaultOption.value = '';
    defaultOption.textContent = 'Select an IP address...';
    elements.ipDropdown.appendChild(defaultOption);
    
    // Add IP options
    ips.forEach(ip => {
        const option = document.createElement('option');
        option.value = ip;
        option.textContent = ip;
        elements.ipDropdown.appendChild(option);
    });
    
    // Enable dropdown
    elements.ipDropdown.disabled = false;
    
    console.log(`Loaded ${ips.length} IP addresses`);
}

/**
 * Handle IP address selection
 * @param {Event} event - Change event from dropdown
 */
async function handleIPSelection(event) {
    const selectedIP = event.target.value;
    
    // Reset state
    appState.selectedIP = selectedIP;
    hideSummary();
    updateGenerateSummaryButton();
    
    if (!selectedIP) {
        showRawDataPlaceholder();
        return;
    }
    
    try {
        showRawDataLoading(true);
        
        const response = await fetch(`${API_BASE_URL}/host/${encodeURIComponent(selectedIP)}`);
        
        if (!response.ok) {
            if (response.status === 404) {
                throw new Error(`Host data not found for IP: ${selectedIP}`);
            }
            throw new Error(`Failed to load host data: ${response.status} ${response.statusText}`);
        }
        
        const hostData = await response.json();
        displayRawData(hostData);
        
        console.log(`Loaded data for IP: ${selectedIP}`);
        
    } catch (error) {
        console.error('Error loading host data:', error);
        showError(`Failed to load host data: ${error.message}`);
        showRawDataPlaceholder();
        
    } finally {
        showRawDataLoading(false);
    }
}

/**
 * Handle generate summary button click
 */
async function handleGenerateSummary() {
    if (!appState.selectedIP) {
        showError('Please select an IP address first');
        return;
    }
    
    try {
        showSummaryLoading(true);
        updateGenerateSummaryButton(true);
        
        const response = await fetch(`${API_BASE_URL}/summarize/${encodeURIComponent(appState.selectedIP)}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (!response.ok) {
            if (response.status === 404) {
                throw new Error(`Host not found for IP: ${appState.selectedIP}`);
            } else if (response.status === 500) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.message || 'Internal server error - check API key configuration');
            }
            throw new Error(`Failed to generate summary: ${response.status} ${response.statusText}`);
        }
        
        const summaryData = await response.json();
        
        if (!summaryData.summary) {
            throw new Error('Invalid response: missing summary data');
        }
        
        displaySummary(summaryData.summary, summaryData.ip);
        
        console.log(`Generated summary for IP: ${appState.selectedIP}`);
        
    } catch (error) {
        console.error('Error generating summary:', error);
        showError(`Failed to generate summary: ${error.message}`);
        
    } finally {
        showSummaryLoading(false);
        updateGenerateSummaryButton(false);
    }
}

/**
 * Display raw host data
 * @param {Object} hostData - Host data object
 */
function displayRawData(hostData) {
    elements.rawDataPlaceholder.style.display = 'none';
    elements.rawDataDisplay.style.display = 'block';
    elements.rawDataDisplay.textContent = JSON.stringify(hostData, null, 2);
}

/**
 * Display AI-generated summary
 * @param {string} summary - AI summary text
 * @param {string} ip - IP address
 */
function displaySummary(summary, ip) {
    elements.summaryPlaceholder.style.display = 'none';
    elements.summaryDisplay.style.display = 'block';
    
    // Format summary with IP header
    const formattedSummary = `<div class="summary-header">
        <strong>AI Security Analysis for ${ip}</strong>
        <div class="summary-timestamp">Generated: ${new Date().toLocaleString()}</div>
    </div>
    <div class="summary-content">${formatSummaryText(summary)}</div>`;
    
    elements.summaryDisplay.innerHTML = formattedSummary;
}

/**
 * Format summary text for better display
 * @param {string} text - Raw summary text
 * @returns {string} - Formatted HTML
 */
function formatSummaryText(text) {
    // Convert line breaks to HTML
    let formatted = text.replace(/\n/g, '<br>');
    
    // Bold section headers (lines that end with colon)
    formatted = formatted.replace(/^([^<\n]+:)(<br>|$)/gm, '<strong>$1</strong>$2');
    
    // Format numbered lists
    formatted = formatted.replace(/^(\d+\.\s)/gm, '<strong>$1</strong>');
    
    return formatted;
}

/**
 * Show/hide dropdown loading state
 * @param {boolean} show - Whether to show loading state
 */
function showDropdownLoading(show) {
    elements.dropdownLoading.style.display = show ? 'flex' : 'none';
    elements.ipDropdown.style.display = show ? 'none' : 'block';
}

/**
 * Show/hide raw data loading state
 * @param {boolean} show - Whether to show loading state
 */
function showRawDataLoading(show) {
    elements.rawDataLoading.style.display = show ? 'flex' : 'none';
    elements.rawDataPlaceholder.style.display = show ? 'none' : (elements.rawDataDisplay.style.display === 'block' ? 'none' : 'flex');
    elements.rawDataDisplay.style.display = show ? 'none' : elements.rawDataDisplay.style.display;
}

/**
 * Show raw data placeholder
 */
function showRawDataPlaceholder() {
    elements.rawDataPlaceholder.style.display = 'flex';
    elements.rawDataDisplay.style.display = 'none';
}

/**
 * Show/hide summary loading state
 * @param {boolean} show - Whether to show loading state
 */
function showSummaryLoading(show) {
    elements.summaryLoading.style.display = show ? 'flex' : 'none';
    elements.summaryPlaceholder.style.display = show ? 'none' : (elements.summaryDisplay.style.display === 'block' ? 'none' : 'flex');
    elements.summaryDisplay.style.display = show ? 'none' : elements.summaryDisplay.style.display;
}

/**
 * Hide summary display
 */
function hideSummary() {
    elements.summaryPlaceholder.style.display = 'flex';
    elements.summaryDisplay.style.display = 'none';
}

/**
 * Update generate summary button state
 * @param {boolean} isGenerating - Whether summary is being generated
 */
function updateGenerateSummaryButton(isGenerating = false) {
    const hasSelection = !!appState.selectedIP;
    const shouldEnable = hasSelection && !isGenerating;
    
    elements.generateSummaryBtn.disabled = !shouldEnable;
    
    if (isGenerating) {
        elements.btnText.style.display = 'none';
        elements.btnLoading.style.display = 'flex';
    } else {
        elements.btnText.style.display = 'block';
        elements.btnLoading.style.display = 'none';
    }
}

/**
 * Show error message
 * @param {string} message - Error message to display
 */
function showError(message) {
    elements.errorText.textContent = message;
    elements.errorSection.style.display = 'block';
    
    // Auto-hide error after 10 seconds
    setTimeout(() => {
        hideError();
    }, 10000);
}

/**
 * Hide error message
 */
function hideError() {
    elements.errorSection.style.display = 'none';
}