document.addEventListener('DOMContentLoaded', () => {
    const chatBox = document.getElementById('chat-box');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const attachBtn = document.getElementById('attach-btn');
    const fileInput = document.getElementById('file-input');
    const attachmentPreview = document.getElementById('attachment-preview');
    const animatedBot = document.getElementById('animated-bot');
    let sessionId = null;

    attachBtn.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            const fileName = fileInput.files[0].name;
            attachmentPreview.innerHTML = `<p>File: ${fileName} <span class="close-btn">&times;</span></p>`;
            attachmentPreview.style.display = 'block';
            attachmentPreview.querySelector('.close-btn').addEventListener('click', () => {
                fileInput.value = '';
                attachmentPreview.style.display = 'none';
            });
        }
    });

    function addMessage(text, sender) {
        const typingIndicator = document.getElementById('typing-indicator');
        if (typingIndicator) typingIndicator.remove();
        animatedBot.classList.remove('thinking');

        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', `${sender}-message`);
        messageDiv.innerHTML = `
            <div class="message-content"><p>${text}</p></div>
            <span class="timestamp">${new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
        `;
        chatBox.appendChild(messageDiv);
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    function showTypingIndicator(show) {
        let indicator = document.getElementById('typing-indicator');
        if (show && !indicator) {
            indicator = document.createElement('div');
            indicator.id = 'typing-indicator';
            indicator.classList.add('message', 'bot-message');
            indicator.innerHTML = `<div class="message-content"><p><span class="dot"></span><span class="dot"></span><span class="dot"></span></p></div>`;
            chatBox.appendChild(indicator);
            chatBox.scrollTop = chatBox.scrollHeight;
            animatedBot.classList.add('thinking');
        } else if (!show && indicator) {
            indicator.remove();
            animatedBot.classList.remove('thinking');
        }
    }

    async function sendMessage() {
        const query = userInput.value.trim();
        const file = fileInput.files[0];
        if (query === '' && !file) return;

        const formData = new FormData();
        formData.append('query', query);
        if (sessionId) formData.append('session_id', sessionId);
        if (file) formData.append('file', file);

        if (query) addMessage(query, 'user');
        if (file) addMessage(`You attached: ${file.name}`, 'user');

        userInput.value = '';
        fileInput.value = '';
        attachmentPreview.style.display = 'none';
        showTypingIndicator(true);

        try {
            const response = await fetch('/chat', { method: 'POST', body: formData });
            if (!response.ok) throw new Error(`HTTP error! Status: ${response.status}`);
            
            const data = await response.json();
            
            setTimeout(() => {
                addMessage(data.response, 'bot');
                sessionId = data.session_id;
            }, 500);

        } catch (error) {
            console.error('Error sending message:', error);
            setTimeout(() => {
                addMessage('Sorry, there was an error connecting. Please try again.', 'bot');
            }, 500);
        }
    }

    sendBtn.addEventListener('click', sendMessage);
    userInput.addEventListener('keypress', (event) => {
        if (event.key === 'Enter') sendMessage();
    });
});