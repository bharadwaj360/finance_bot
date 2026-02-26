document.addEventListener('DOMContentLoaded', () => {
    const chatArea = document.getElementById('chat-area');
    const queryInput = document.getElementById('query-input');
    const sendBtn = document.getElementById('send-btn');
    const clearBtn = document.getElementById('clear-btn');
    const loading = document.getElementById('loading');

    // Format timestamp
    const getTimestamp = () => {
        return new Date().toLocaleString('en-US', {
            hour: 'numeric',
            minute: '2-digit',
            hour12: true
        });
    };

    // Add message to chat area
    const appendMessage = (className, text, isMarkdown = false) => {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${className}`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        contentDiv.innerHTML = isMarkdown ? marked.parse(text) : text;

        // Add copy button
        const copyBtn = document.createElement('button');
        copyBtn.className = 'copy-btn';
        copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
        copyBtn.title = 'Copy Message';
        copyBtn.addEventListener('click', () => {
            navigator.clipboard.writeText(text).then(() => {
                copyBtn.innerHTML = '<i class="fas fa-check"></i>';
                setTimeout(() => {
                    copyBtn.innerHTML = '<i class="fas fa-copy"></i>';
                }, 1000);
            });
        });

        // Add timestamp
        const timestamp = document.createElement('div');
        timestamp.className = 'message-timestamp';
        timestamp.textContent = getTimestamp();

        messageDiv.appendChild(contentDiv);
        messageDiv.appendChild(copyBtn);
        messageDiv.appendChild(timestamp);
        chatArea.appendChild(messageDiv);
        chatArea.scrollTop = chatArea.scrollHeight;
        return messageDiv;
    };

    // Handle send query
    async function sendQuery() {
        const query = queryInput.value.trim();
        if (!query) return;

        // Add user message
        appendMessage('user-message', query);
        queryInput.value = '';
        sendBtn.disabled = true;
        loading.classList.remove('hidden');

        try {
            const response = await fetch('http://localhost:8000/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query })
            });

            if (!response.ok) {
                throw new Error(`HTTP error: ${response.status}`);
            }

            const reader = response.body.getReader();
            let botMessage = '';
            const messageElement = appendMessage('bot-message', 'Thinking...', true);

            const decoder = new TextDecoder();
            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                botMessage += decoder.decode(value);
                messageElement.querySelector('.message-content').innerHTML = marked.parse(botMessage);
                chatArea.scrollTop = chatArea.scrollHeight;
            }

            // Update timestamp after completion
            const timestamp = messageElement.querySelector('.message-timestamp');
            timestamp.textContent = getTimestamp();
        } catch (error) {
            appendMessage('bot-message', `Error: ${error.message}`, true);
        } finally {
            sendBtn.disabled = false;
            loading.classList.add('hidden');
        }
    }

    // Send on button click or Enter key
    sendBtn.addEventListener('click', sendQuery);
    queryInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendQuery();
    });

    // Clear chat
    clearBtn.addEventListener('click', () => {
        chatArea.innerHTML = '<div id="loading" class="loading hidden"><span class="dot">.</span><span class="dot">.</span><span class="dot">.</span></div>';
    });
});