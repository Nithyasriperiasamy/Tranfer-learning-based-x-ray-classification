/**
 * Frontend JavaScript for Chest X-ray Disease Detection
 * Handles UI interactions, API calls, and state management
 */

// ==================== STATE MANAGEMENT ====================

const state = {
    currentImage: null,
    currentImageFile: null,
    currentPrediction: null,
    history: [],
    isDarkMode: localStorage.getItem('darkMode') === 'true'
};

// ==================== DOM ELEMENTS ====================

const uploadBox = document.getElementById('uploadBox');
const imageInput = document.getElementById('imageInput');
const browseBtn = document.getElementById('browseBtn');
const previewSection = document.getElementById('previewSection');
const previewImage = document.getElementById('previewImage');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const changeFileBtn = document.getElementById('changeFileBtn');
const analyzeBtn = document.getElementById('analyzeBtn');
const resultsSection = document.getElementById('resultsSection');
const loadingSpinner = document.getElementById('loadingSpinner');
const resultsContent = document.getElementById('resultsContent');
const errorState = document.getElementById('errorState');
const historyBtn = document.getElementById('historyBtn');
const historyModal = document.getElementById('historyModal');
const historyList = document.getElementById('historyList');
const clearHistoryBtn = document.getElementById('clearHistoryBtn');
const themeToggle = document.getElementById('themeToggle');

// ==================== INITIALIZATION ====================

document.addEventListener('DOMContentLoaded', () => {
    initTheme();
    setupEventListeners();
    loadHistory();
    checkModelHealth();
});

// ==================== THEME MANAGEMENT ====================

function initTheme() {
    if (state.isDarkMode) {
        document.documentElement.classList.add('dark-mode');
        themeToggle.innerHTML = '<i class="fas fa-sun"></i>';
    }
}

themeToggle.addEventListener('click', () => {
    state.isDarkMode = !state.isDarkMode;
    localStorage.setItem('darkMode', state.isDarkMode);
    
    if (state.isDarkMode) {
        document.documentElement.classList.add('dark-mode');
        themeToggle.innerHTML = '<i class="fas fa-sun"></i>';
    } else {
        document.documentElement.classList.remove('dark-mode');
        themeToggle.innerHTML = '<i class="fas fa-moon"></i>';
    }
});

// ==================== EVENT LISTENERS ====================

function setupEventListeners() {
    // File upload
    browseBtn.addEventListener('click', () => imageInput.click());
    imageInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    uploadBox.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadBox.classList.add('dragover');
    });
    
    uploadBox.addEventListener('dragleave', () => {
        uploadBox.classList.remove('dragover');
    });
    
    uploadBox.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadBox.classList.remove('dragover');
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            imageInput.files = files;
            handleFileSelect();
        }
    });
    
    changeFileBtn.addEventListener('click', resetUpload);
    analyzeBtn.addEventListener('click', analyzeImage);
    
    // History
    historyBtn.addEventListener('click', () => {
        historyModal.classList.add('active');
    });
    
    document.getElementById('historyCloseBtn').addEventListener('click', () => {
        historyModal.classList.remove('active');
    });
    
    clearHistoryBtn.addEventListener('click', clearHistory);
    
    // Result buttons
    document.getElementById('newAnalysisBtn').addEventListener('click', resetUpload);
    document.getElementById('downloadReportBtn').addEventListener('click', downloadReport);
    document.getElementById('saveHistoryBtn').addEventListener('click', saveCurrentToHistory);
    document.getElementById('retryBtn').addEventListener('click', resetUpload);
    
    // Close modal on outside click
    historyModal.addEventListener('click', (e) => {
        if (e.target === historyModal) {
            historyModal.classList.remove('active');
        }
    });
}

// ==================== FILE HANDLING ====================

function handleFileSelect() {
    const file = imageInput.files[0];
    
    if (!file) return;
    
    // Validate file
    if (!validateFile(file)) {
        showError('Invalid file. Please upload an image (PNG, JPG, JPEG, GIF, BMP) smaller than 50MB.');
        return;
    }
    
    // Show preview
    const reader = new FileReader();
    reader.onload = (e) => {
        state.currentImage = e.target.result;
        state.currentImageFile = file;
        
        previewImage.src = state.currentImage;
        fileName.textContent = file.name;
        fileSize.textContent = formatFileSize(file.size);
        
        uploadBox.style.display = 'none';
        previewSection.style.display = 'flex';
        resultsSection.style.display = 'none';
    };
    
    reader.readAsDataURL(file);
}

function validateFile(file) {
    const allowedTypes = ['image/png', 'image/jpeg', 'image/gif', 'image/bmp'];
    const maxSize = 50 * 1024 * 1024; // 50MB
    
    return allowedTypes.includes(file.type) && file.size <= maxSize;
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function resetUpload() {
    state.currentImage = null;
    state.currentImageFile = null;
    imageInput.value = '';
    uploadBox.style.display = 'block';
    previewSection.style.display = 'none';
    resultsSection.style.display = 'none';
}

// ==================== ANALYSIS ====================

async function analyzeImage() {
    if (!state.currentImageFile) {
        showError('No image selected');
        return;
    }
    
    try {
        // Show loading state
        resultsSection.style.display = 'block';
        loadingSpinner.style.display = 'flex';
        resultsContent.style.display = 'none';
        errorState.style.display = 'none';
        previewSection.style.display = 'none';
        
        // Prepare form data
        const formData = new FormData();
        formData.append('file', state.currentImageFile);
        
        // Make API call
        const response = await fetch('/api/predict', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            state.currentPrediction = data;
            displayResults(data);
            loadingSpinner.style.display = 'none';
            resultsContent.style.display = 'flex';
        } else {
            throw new Error(data.error || 'Analysis failed');
        }
    } catch (error) {
        console.error('Error:', error);
        showResultError(error.message);
    }
}

function displayResults(data) {
    const prediction = data.top_prediction;
    
    // Update disease name
    document.getElementById('diseaseName').textContent = prediction.disease;
    
    // Update confidence
    const confidenceValue = prediction.confidence;
    document.getElementById('confidenceValue').textContent = confidenceValue + '%';
    const confidenceFill = document.getElementById('confidenceFill');
    confidenceFill.style.width = '0%';
    setTimeout(() => {
        confidenceFill.style.width = confidenceValue + '%';
    }, 100);
    
    // Update severity
    const severityBadge = document.getElementById('severityBadge');
    severityBadge.textContent = prediction.severity;
    severityBadge.className = 'severity-badge ' + prediction.severity;
    
    // Update recommendation
    document.getElementById('recommendationText').textContent = prediction.recommendation;
    
    // Update timestamp
    const now = new Date();
    const timeStr = now.toLocaleTimeString();
    document.getElementById('analysisTime').textContent = 'Analyzed at ' + timeStr;
    
    // Update heatmap
    if (data.heatmap) {
        document.getElementById('heatmapImage').src = 'data:image/png;base64,' + data.heatmap;
    }
    
    // Display all predictions
    displayPredictionsList(data.predictions);
}

function displayPredictionsList(predictions) {
    const predictionsList = document.getElementById('predictionsList');
    predictionsList.innerHTML = '';
    
    document.getElementById('predictionCount').textContent = predictions.length + ' diseases detected';
    
    predictions.forEach((pred, index) => {
        const predictionItem = document.createElement('div');
        predictionItem.className = 'prediction-item';
        predictionItem.innerHTML = `
            <div class="prediction-item-left">
                <div class="prediction-item-disease">${index + 1}. ${pred.disease}</div>
                <div class="prediction-item-confidence">
                    Severity: <strong>${pred.severity}</strong>
                </div>
            </div>
            <div class="prediction-item-right">
                <div class="prediction-confidence-value">${pred.confidence}%</div>
            </div>
        `;
        predictionsList.appendChild(predictionItem);
    });
}

function showResultError(message) {
    loadingSpinner.style.display = 'none';
    resultsContent.style.display = 'none';
    errorState.style.display = 'flex';
    document.getElementById('errorTitle').textContent = 'Analysis Failed';
    document.getElementById('errorMessage').textContent = message;
}

function showError(message) {
    resultsSection.style.display = 'block';
    loadingSpinner.style.display = 'none';
    resultsContent.style.display = 'none';
    errorState.style.display = 'flex';
    document.getElementById('errorTitle').textContent = 'Error';
    document.getElementById('errorMessage').textContent = message;
}

// ==================== HISTORY MANAGEMENT ====================

async function loadHistory() {
    try {
        const response = await fetch('/api/history');
        const data = await response.json();
        
        if (data.success) {
            state.history = data.history;
            updateHistoryBadge();
            displayHistoryList();
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

function updateHistoryBadge() {
    const badge = document.getElementById('historyBadge');
    badge.textContent = state.history.length;
}

function displayHistoryList() {
    if (state.history.length === 0) {
        historyList.innerHTML = '<p>No predictions yet</p>';
        return;
    }
    
    historyList.innerHTML = state.history.map(item => `
        <div class="history-item">
            <div class="history-item-disease"><strong>${item.disease}</strong></div>
            <div class="history-item-confidence">Confidence: ${item.confidence}%</div>
            <div class="history-item-severity">Severity: <strong>${item.severity}</strong></div>
            <div class="history-item-time">${formatDate(item.timestamp)}</div>
        </div>
    `).join('');
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

async function clearHistory() {
    if (confirm('Are you sure you want to clear all history?')) {
        try {
            const response = await fetch('/api/clear-history', {
                method: 'POST'
            });
            const data = await response.json();
            
            if (data.success) {
                state.history = [];
                updateHistoryBadge();
                displayHistoryList();
                alert('History cleared successfully');
            }
        } catch (error) {
            console.error('Error clearing history:', error);
            alert('Error clearing history');
        }
    }
}

function saveCurrentToHistory() {
    if (state.currentPrediction) {
        alert('Prediction has been saved to history!');
        loadHistory();
    } else {
        alert('No prediction to save');
    }
}

// ==================== REPORTING ====================

function downloadReport() {
    if (!state.currentPrediction) {
        alert('No prediction to download');
        return;
    }
    
    const prediction = state.currentPrediction.top_prediction;
    const now = new Date();
    
    // Create report content
    let reportContent = `
CHEST X-RAY DISEASE DETECTION REPORT
=====================================
Generated: ${now.toLocaleString()}

PRIMARY FINDING
===============
Disease: ${prediction.disease}
Confidence: ${prediction.confidence}%
Severity: ${prediction.severity}
Recommendation: ${prediction.recommendation}

DETAILED FINDINGS
=================
`;
    
    state.currentPrediction.predictions.forEach((pred, index) => {
        reportContent += `${index + 1}. ${pred.disease} - ${pred.confidence}% (${pred.severity})\n`;
    });
    
    reportContent += `

DISCLAIMER
==========
This report is generated for informational and research purposes only.
It should not be used as a substitute for professional medical advice.
Always consult with a qualified healthcare provider for medical decisions.

System: XRayAI Diagnostic v1.0
`;
    
    // Create and download file
    const element = document.createElement('a');
    element.setAttribute('href', 'data:text/plain;charset=utf-8,' + encodeURIComponent(reportContent));
    element.setAttribute('download', `xray-report-${now.getTime()}.txt`);
    element.style.display = 'none';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
}

// ==================== HEALTH CHECK ====================

async function checkModelHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        
        console.log('Model Status:', {
            'Status': data.status,
            'Model Loaded': data.model_loaded,
            'Device': data.device
        });
        
        if (!data.model_loaded) {
            console.warn('Warning: Model not loaded. Please train the model.');
        }
    } catch (error) {
        console.error('Health check failed:', error);
    }
}

// ==================== UTILITY FUNCTIONS ====================

function formatSeverityColor(severity) {
    switch(severity) {
        case 'HIGH':
            return '#dc2626';
        case 'MEDIUM':
            return '#f59e0b';
        case 'LOW':
            return '#10b981';
        default:
            return '#6b7280';
    }
}

// ==================== KEYBOARD SHORTCUTS ====================

document.addEventListener('keydown', (e) => {
    // Escape to close modal
    if (e.key === 'Escape') {
        historyModal.classList.remove('active');
    }
    
    // Ctrl+D for dark mode
    if (e.ctrlKey && e.key === 'd') {
        e.preventDefault();
        themeToggle.click();
    }
});

// ==================== RESPONSIVE HANDLING ====================

window.addEventListener('resize', () => {
    // Handle responsive adjustments
});

// ==================== PERFORMANCE OPTIMIZATION ====================

// Lazy load images
if ('IntersectionObserver' in window) {
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                // Handle lazy loading
                observer.unobserve(entry.target);
            }
        });
    });
}

// Log app info
console.log('%cXRayAI Diagnostic v1.0', 'color: #2563eb; font-size: 20px; font-weight: bold;');
console.log('%cPowered by DenseNet121 & Flask', 'color: #10b981; font-size: 14px;');
