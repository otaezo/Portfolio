/**
 * Marla Frontend - Voice and text conversational interface
 *
 * Handles:
 * - Text and voice input from user
 * - Communication with Flask backend API
 * - Voice output using browser TTS
 * - Conversation display and session management
 */

// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';

// Application State
let sessionId = null;
let isRecording = false;
let recognition = null;

// DOM Elements
const conversationEl = document.getElementById('conversation');
const messageInputEl = document.getElementById('messageInput');
const sendButtonEl = document.getElementById('sendButton');
const voiceButtonEl = document.getElementById('voiceButton');
const loadingEl = document.getElementById('loadingIndicator');
const errorBoxEl = document.getElementById('errorBox');
const modelIndicatorEl = document.getElementById('modelIndicator');

/**
 * Initialize the application
 */
async function init() {
    // Start a new session
    await startSession();

    // Set up voice recognition if available
    setupVoiceRecognition();

    // Set up event listeners
    sendButtonEl.addEventListener('click', handleSendMessage);
    voiceButtonEl.addEventListener('click', handleVoiceToggle);

    messageInputEl.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendMessage();
        }
    });

    // Focus input
    messageInputEl.focus();
}

/**
 * Start a new conversation session
 */
async function startSession() {
    try {
        const response = await fetch(`${API_BASE_URL}/session/start`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                user_name: 'User'  // Could be customized with a name input
            })
        });

        if (!response.ok) {
            throw new Error('Failed to start session');
        }

        const data = await response.json();
        sessionId = data.session_id;

        // Update model indicator
        modelIndicatorEl.textContent = `Model: ${data.model}`;

        console.log('Session started:', sessionId, 'Model:', data.model);

    } catch (error) {
        showError('Failed to connect to server. Is the backend running?');
        console.error('Session start error:', error);
    }
}

/**
 * Send a message to the backend
 */
async function sendMessage(message) {
    if (!sessionId) {
        showError('No active session. Please refresh the page.');
        return;
    }

    try {
        // Show user message immediately
        addMessage('user', message);

        // Show loading indicator
        setLoading(true);

        const response = await fetch(`${API_BASE_URL}/session/message`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: sessionId,
                message: message
            })
        });

        if (!response.ok) {
            throw new Error('Failed to get response');
        }

        const data = await response.json();

        // Hide loading indicator
        setLoading(false);

        // Show assistant response
        addMessage('assistant', data.response, data.metadata);

        // Speak response if voice was used for input
        if (isRecording) {
            speakText(data.response);
        }

    } catch (error) {
        setLoading(false);
        showError('Failed to get response from Marla. Please try again.');
        console.error('Send message error:', error);
    }
}

/**
 * Handle send button click
 */
function handleSendMessage() {
    const message = messageInputEl.value.trim();

    if (!message) {
        return;
    }

    // Clear input
    messageInputEl.value = '';

    // Send message
    sendMessage(message);
}

/**
 * Set up Web Speech API for voice recognition
 */
function setupVoiceRecognition() {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
        voiceButtonEl.disabled = true;
        voiceButtonEl.textContent = '🎤 Not Available';
        console.warn('Speech recognition not supported in this browser');
        return;
    }

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();

    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        messageInputEl.value = transcript;

        // Automatically send the message
        handleSendMessage();
    };

    recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        stopRecording();

        if (event.error !== 'no-speech') {
            showError(`Voice recognition error: ${event.error}`);
        }
    };

    recognition.onend = () => {
        stopRecording();
    };
}

/**
 * Handle voice button toggle
 */
function handleVoiceToggle() {
    if (!recognition) {
        showError('Voice recognition not available in this browser');
        return;
    }

    if (isRecording) {
        recognition.stop();
    } else {
        startRecording();
    }
}

/**
 * Start voice recording
 */
function startRecording() {
    isRecording = true;
    voiceButtonEl.classList.add('listening');
    voiceButtonEl.textContent = '⏹️ Stop';

    try {
        recognition.start();
        addMessage('system', 'Listening...');
    } catch (error) {
        console.error('Failed to start recording:', error);
        stopRecording();
    }
}

/**
 * Stop voice recording
 */
function stopRecording() {
    isRecording = false;
    voiceButtonEl.classList.remove('listening');
    voiceButtonEl.textContent = '🎤 Voice';
}

/**
 * Use browser TTS to speak text
 */
function speakText(text) {
    if (!('speechSynthesis' in window)) {
        console.warn('Text-to-speech not supported');
        return;
    }

    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    utterance.volume = 1.0;

    window.speechSynthesis.speak(utterance);
}

/**
 * Add a message to the conversation display
 */
function addMessage(role, content, metadata = null) {
    const messageEl = document.createElement('div');
    messageEl.className = `message ${role}`;

    if (role !== 'system') {
        const roleEl = document.createElement('div');
        roleEl.className = 'role';
        roleEl.textContent = role === 'user' ? 'You' : 'Marla';
        messageEl.appendChild(roleEl);
    }

    const contentEl = document.createElement('div');
    contentEl.className = 'content';
    contentEl.textContent = content;
    messageEl.appendChild(contentEl);

    // Add metadata if available (for assistant messages)
    if (metadata && role === 'assistant') {
        const metaEl = document.createElement('div');
        metaEl.style.fontSize = '11px';
        metaEl.style.opacity = '0.6';
        metaEl.style.marginTop = '8px';
        metaEl.textContent = `${metadata.latency_ms}ms • ${metadata.tokens_out} tokens`;
        messageEl.appendChild(metaEl);
    }

    conversationEl.appendChild(messageEl);

    // Scroll to bottom
    conversationEl.scrollTop = conversationEl.scrollHeight;

    // Remove system messages after a delay
    if (role === 'system') {
        setTimeout(() => {
            messageEl.remove();
        }, 3000);
    }
}

/**
 * Show loading indicator
 */
function setLoading(isLoading) {
    if (isLoading) {
        loadingEl.classList.add('active');
        sendButtonEl.disabled = true;
        messageInputEl.disabled = true;
    } else {
        loadingEl.classList.remove('active');
        sendButtonEl.disabled = false;
        messageInputEl.disabled = false;
        messageInputEl.focus();
    }
}

/**
 * Show error message
 */
function showError(message) {
    errorBoxEl.textContent = message;
    errorBoxEl.classList.add('active');

    setTimeout(() => {
        errorBoxEl.classList.remove('active');
    }, 5000);
}

// Initialize when page loads
window.addEventListener('DOMContentLoaded', init);
