// API Base URL
const API_URL = 'http://localhost:8000';

// DOM Elements
const promptInput = document.getElementById('prompt-input');
const sudoCheckbox = document.getElementById('sudo-checkbox');
const submitBtn = document.getElementById('submit-btn');
const voiceBtn = document.getElementById('voice-btn');
const clearBtn = document.getElementById('clear-btn');
const responseContainer = document.getElementById('response-container');
const logContainer = document.getElementById('log-container');
const historyContainer = document.getElementById('history-container');
const statusDot = document.getElementById('status-dot');
const statusText = document.getElementById('status-text');
const iterationCount = document.getElementById('iteration-count');
const toolsCount = document.getElementById('tools-count');
const refreshHistoryBtn = document.getElementById('refresh-history-btn');

// State
let isProcessing = false;
let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkServerStatus();
    loadHistory();
    loadToolsCount();
    
    // Set up event listeners
    submitBtn.addEventListener('click', handleSubmit);
    clearBtn.addEventListener('click', clearResponse);
    refreshHistoryBtn.addEventListener('click', loadHistory);
    voiceBtn.addEventListener('click', handleVoiceInput);
    
    // Allow Enter to submit (Shift+Enter for new line)
    promptInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSubmit();
        }
    });
    
    // Check status periodically
    setInterval(checkServerStatus, 30000);
});

// Check server status
async function checkServerStatus() {
    try {
        const response = await fetch(`${API_URL}/health`);
        const data = await response.json();
        
        if (data.status === 'healthy') {
            statusDot.className = 'status-dot online';
            statusText.textContent = 'Online';
        } else {
            statusDot.className = 'status-dot';
            statusText.textContent = 'Degraded';
        }
    } catch (error) {
        statusDot.className = 'status-dot offline';
        statusText.textContent = 'Offline';
    }
}

// Load tools count
async function loadToolsCount() {
    try {
        const response = await fetch(`${API_URL}/tools`);
        const data = await response.json();
        toolsCount.textContent = `Tools: ${data.count}`;
    } catch (error) {
        toolsCount.textContent = 'Tools: N/A';
    }
}

// Handle prompt submission
async function handleSubmit() {
    const prompt = promptInput.value.trim();
    
    if (!prompt) {
        alert('Please enter a prompt');
        return;
    }
    
    if (isProcessing) {
        return;
    }
    
    isProcessing = true;
    submitBtn.disabled = true;
    submitBtn.textContent = '⏳ Processing...';
    
    // Clear previous response
    responseContainer.innerHTML = '<div class="loading"><div class="spinner"></div> Processing your request...</div>';
    logContainer.innerHTML = '';
    iterationCount.textContent = '';
    
    try {
        const response = await fetch(`${API_URL}/prompt`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                prompt: prompt,
                allow_sudo: sudoCheckbox.checked,
                use_rag: true,
                disable_file_tools: false
            })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Display response
        displayResponse(data);
        
        // Reload history
        loadHistory();
        
    } catch (error) {
        displayError(error.message);
    } finally {
        isProcessing = false;
        submitBtn.disabled = false;
        submitBtn.textContent = '▶ Execute';
    }
}

// Display response
function displayResponse(data) {
    const responseClass = data.success ? 'response-success' : 'response-error';
    
    responseContainer.innerHTML = `
        <div class="response-content ${responseClass}">
            ${escapeHtml(data.response)}
        </div>
    `;
    
    // Display execution log
    if (data.execution_log && data.execution_log.length > 0) {
        logContainer.innerHTML = data.execution_log.map((entry, index) => `
            <div class="log-entry">
                <div class="log-tool">${index + 1}. ${escapeHtml(entry.tool)}</div>
                <div class="log-args">Arguments: ${escapeHtml(JSON.stringify(entry.arguments))}</div>
                <div class="log-result">${escapeHtml(entry.result)}</div>
            </div>
        `).join('');
    } else {
        logContainer.innerHTML = '<div class="empty-state">No tool calls executed</div>';
    }
    
    // Display iteration count
    if (data.iterations) {
        iterationCount.textContent = `${data.iterations} iteration${data.iterations > 1 ? 's' : ''}`;
    }
}

// Display error
function displayError(message) {
    responseContainer.innerHTML = `
        <div class="response-content response-error">
            ❌ Error: ${escapeHtml(message)}
        </div>
    `;
    logContainer.innerHTML = '';
    iterationCount.textContent = '';
}

// Clear response
function clearResponse() {
    responseContainer.innerHTML = `
        <div class="empty-state">
            <p>👋 Welcome! Enter a command above to get started.</p>
            <p class="examples">
                <strong>Try:</strong><br>
                • "List files in my home directory"<br>
                • "What's my system information?"<br>
                • "Search for Python files in /tmp"<br>
                • "Open Firefox with google.com"
            </p>
        </div>
    `;
    logContainer.innerHTML = '';
    iterationCount.textContent = '';
    promptInput.value = '';
}

// Load task history
async function loadHistory() {
    try {
        const response = await fetch(`${API_URL}/history?limit=10`);
        const tasks = await response.json();
        
        if (tasks.length === 0) {
            historyContainer.innerHTML = '<div class="empty-state">No task history yet</div>';
            return;
        }
        
        historyContainer.innerHTML = tasks.map(task => {
            const statusClass = `status-${task.status}`;
            const promptPreview = task.prompt.length > 80 
                ? task.prompt.substring(0, 80) + '...' 
                : task.prompt;
            
            return `
                <div class="history-item" onclick="loadTask(${task.id})">
                    <div class="history-prompt">${escapeHtml(promptPreview)}</div>
                    <div class="history-meta">
                        <span>${formatDate(task.created_at)}</span>
                        <span class="status-badge ${statusClass}">${task.status}</span>
                    </div>
                </div>
            `;
        }).join('');
        
    } catch (error) {
        historyContainer.innerHTML = '<div class="empty-state">Error loading history</div>';
    }
}

// Load specific task
async function loadTask(taskId) {
    try {
        const response = await fetch(`${API_URL}/task/${taskId}`);
        const task = await response.json();
        
        // Fill prompt input
        promptInput.value = task.prompt;
        
        // Display response if available
        if (task.response) {
            displayResponse({
                success: task.status === 'completed',
                response: task.response,
                execution_log: task.tool_calls || [],
                iterations: task.tool_calls ? task.tool_calls.length : 0
            });
        }
        
        // Scroll to top
        window.scrollTo({ top: 0, behavior: 'smooth' });
        
    } catch (error) {
        alert('Error loading task: ' + error.message);
    }
}

// Utility functions
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now - date;
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    
    const diffHours = Math.floor(diffMins / 60);
    if (diffHours < 24) return `${diffHours}h ago`;
    
    const diffDays = Math.floor(diffHours / 24);
    if (diffDays < 7) return `${diffDays}d ago`;
    
    return date.toLocaleDateString();
}

// Handle voice input - toggle recording
async function handleVoiceInput() {
    if (isProcessing) {
        alert('Please wait for the current task to complete');
        return;
    }
    
    if (!isRecording) {
        // Start recording
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            
            // Create MediaRecorder
            mediaRecorder = new MediaRecorder(stream);
            audioChunks = [];
            
            mediaRecorder.ondataavailable = (event) => {
                if (event.data.size > 0) {
                    audioChunks.push(event.data);
                }
            };
            
            mediaRecorder.onstop = async () => {
                // Create audio blob
                const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
                
                // Send to server
                await sendVoiceToServer(audioBlob);
                
                // Stop all tracks
                stream.getTracks().forEach(track => track.stop());
            };
            
            // Start recording
            mediaRecorder.start();
            isRecording = true;
            
            // Update button
            voiceBtn.textContent = '⏹️ Stop';
            voiceBtn.classList.add('recording');
            voiceBtn.style.background = '#ef4444';
            voiceBtn.style.animation = 'pulse 1.5s infinite';
            
        } catch (error) {
            console.error('Microphone error:', error);
            alert('Could not access microphone. Please check permissions.\n\nError: ' + error.message);
        }
    } else {
        // Stop recording
        if (mediaRecorder && mediaRecorder.state !== 'inactive') {
            mediaRecorder.stop();
        }
        isRecording = false;
        
        // Reset button
        voiceBtn.textContent = '🎤 Voice';
        voiceBtn.classList.remove('recording');
        voiceBtn.style.background = '';
        voiceBtn.style.animation = '';
    }
}

// Send voice audio to server
async function sendVoiceToServer(audioBlob) {
    isProcessing = true;
    submitBtn.disabled = true;
    voiceBtn.disabled = true;
    submitBtn.textContent = '⏳ Processing...';
    
    // Show loading state
    responseContainer.innerHTML = `
        <div class="loading">
            <div class="spinner"></div>
            <p>🎤 Transcribing audio...</p>
        </div>
    `;
    logContainer.innerHTML = '';
    iterationCount.textContent = '';
    
    try {
        // Create form data
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');
        formData.append('allow_sudo', sudoCheckbox.checked);
        
        // Send to server
        const response = await fetch(`${API_URL}/voice`, {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        
        // Show transcribed text in input
        if (data.transcribed_text) {
            promptInput.value = data.transcribed_text;
            
            // Add transcription info to response
            responseContainer.innerHTML = `
                <div style="background: #1e293b; padding: 12px; border-radius: 8px; margin-bottom: 16px;">
                    <strong>🎤 Transcribed:</strong> "${data.transcribed_text}"
                </div>
            ` + responseContainer.innerHTML;
        }
        
        // Display response
        displayResponse(data);
        
        // Reload history
        loadHistory();
        
    } catch (error) {
        console.error('Voice processing error:', error);
        displayError('Voice processing failed: ' + error.message);
    } finally {
        isProcessing = false;
        submitBtn.disabled = false;
        voiceBtn.disabled = false;
        submitBtn.textContent = '▶ Execute';
    }
}
