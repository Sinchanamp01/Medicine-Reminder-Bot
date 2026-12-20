(() => {
    document.querySelectorAll('[data-password]').forEach(button => {
        button.addEventListener('click', () => {
            const input = document.getElementById(button.dataset.password);
            if (!input) return;
            const visible = input.type === 'password';
            input.type = visible ? 'text' : 'password';
            button.textContent = visible ? 'Hide' : 'Show';
            button.setAttribute('aria-pressed', String(visible));
            const label = input.labels?.[0]?.textContent.trim() || 'password';
            button.setAttribute('aria-label', (visible ? 'Hide ' : 'Show ') + label.toLowerCase());
        });
    });

    document.querySelectorAll('form[data-confirm]').forEach(form => {
        form.addEventListener('submit', event => {
            if (!window.confirm(form.dataset.confirm)) event.preventDefault();
        });
    });

    const form = document.getElementById('chatForm');
    if (!form) return;
    const input = document.getElementById('chatInput');
    const messages = document.getElementById('chatMessages');
    const button = document.getElementById('chatSend');
    const suggestions = [...document.querySelectorAll('[data-question]')];
    let sending = false;

    function appendMessage(text, role) {
        const item = document.createElement('div');
        item.className = 'chat-bubble ' + role + '-message';
        item.textContent = text;
        messages.appendChild(item);
        messages.scrollTop = messages.scrollHeight;
        return item;
    }

    async function sendMessage(message) {
        message = message.trim();
        if (!message || sending) return;
        sending = true;
        input.value = '';
        button.disabled = true;
        suggestions.forEach(item => item.disabled = true);
        appendMessage(message, 'user');
        const pending = appendMessage('Checking your question…', 'bot');
        pending.classList.add('pending-message');

        try {
            const response = await fetch(form.dataset.endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message })
            });
            if (response.redirected) {
                pending.textContent = 'Your session may have expired. Please sign in again.';
            } else if (!response.ok) {
                pending.textContent = 'Unable to connect to the chatbot. Please try again.';
            } else {
                const data = await response.json();
                pending.textContent = typeof data.response === 'string'
                    ? data.response : 'No response received. Please try again.';
            }
        } catch {
            pending.textContent = 'Unable to connect to the chatbot. Please try again.';
        } finally {
            pending.classList.remove('pending-message');
            sending = false;
            button.disabled = false;
            suggestions.forEach(item => item.disabled = false);
            messages.scrollTop = messages.scrollHeight;
        }
    }

    form.addEventListener('submit', event => {
        event.preventDefault();
        sendMessage(input.value);
    });
    suggestions.forEach(item => {
        item.addEventListener('click', () => sendMessage(item.dataset.question));
    });
})();
