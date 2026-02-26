// DOM Elements
const fileInput = document.getElementById('fileInput');
const uploadSection = document.getElementById('uploadSection');
const uploadStatus = document.getElementById('uploadStatus');
const chatSection = document.getElementById('chatSection');
const fileInfo = document.getElementById('fileInfo');
const chatMessages = document.getElementById('chatMessages');
const questionInput = document.getElementById('questionInput');
const sendBtn = document.getElementById('sendBtn');
const clearBtn = document.getElementById('clearBtn');

// File Upload Handler
fileInput.addEventListener('change', async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    uploadStatus.textContent = 'Uploading...';
    uploadStatus.className = 'upload-status';

    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            uploadStatus.textContent = data.message;
            uploadStatus.className = 'upload-status success';
            
            // Show chat section after a brief delay
            setTimeout(() => {
                uploadSection.style.display = 'none';
                chatSection.style.display = 'flex';
                fileInfo.textContent = `📄 ${file.name}`;
                questionInput.focus();
            }, 1000);
        } else {
            uploadStatus.textContent = data.error;
            uploadStatus.className = 'upload-status error';
        }
    } catch (error) {
        uploadStatus.textContent = 'Error uploading file';
        uploadStatus.className = 'upload-status error';
    }

    // Reset file input
    fileInput.value = '';
});

// Auto-resize textarea
questionInput.addEventListener('input', () => {
    questionInput.style.height = 'auto';
    questionInput.style.height = questionInput.scrollHeight + 'px';
});

// Send question on Enter (Shift+Enter for new line)
questionInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendQuestion();
    }
});

// Send button click
sendBtn.addEventListener('click', sendQuestion);

// Clear conversation
clearBtn.addEventListener('click', async () => {
    if (!confirm('Clear conversation history?')) return;

    try {
        await fetch('/clear', { method: 'POST' });
        
        // Clear messages except welcome
        chatMessages.innerHTML = `
            <div class="welcome-message">
                <p>👋 Conversation cleared. Ask me anything!</p>
            </div>
        `;
    } catch (error) {
        console.error('Error clearing conversation:', error);
    }
});

// Send Question Function
async function sendQuestion() {
    const question = questionInput.value.trim();
    if (!question) return;

    // Disable input while processing
    questionInput.disabled = true;
    sendBtn.disabled = true;

    // Add user message
    addMessage(question, 'user');

    // Clear input
    questionInput.value = '';
    questionInput.style.height = 'auto';

    // Add loading message
    const loadingMsg = addMessage('', 'assistant', true);

    try {
        const response = await fetch('/ask', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question })
        });

        const data = await response.json();

        // Remove loading message
        loadingMsg.remove();

        if (data.success) {
            addMessage(data.answer, 'assistant');
        } else {
            addMessage(`Error: ${data.error}`, 'assistant');
        }
    } catch (error) {
        loadingMsg.remove();
        addMessage('Error: Could not get response', 'assistant');
    }

    // Re-enable input
    questionInput.disabled = false;
    sendBtn.disabled = false;
    questionInput.focus();
}

// Add Message to Chat
function addMessage(text, sender, isLoading = false) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    if (isLoading) messageDiv.classList.add('loading');

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = sender === 'user' ? '👤' : '🤖';

    const content = document.createElement('div');
    content.className = 'message-content';
    
    if (isLoading) {
        content.innerHTML = `
            <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
            </div>
        `;
    } else {
        content.textContent = text;
    }

    messageDiv.appendChild(avatar);
    messageDiv.appendChild(content);

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return messageDiv;
}
