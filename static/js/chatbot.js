"use strict";

(() => {
    const form = document.getElementById("chat-form");
    const input = document.getElementById("chat-message");
    const sendButton = document.getElementById("chat-send");
    const messages = document.getElementById("chat-messages");
    const context = document.getElementById("medicine-context");
    const csrfToken = document.querySelector('meta[name="csrf-token"]').content;

    function addMessage(text, kind) {
        const bubble = document.createElement("div");
        bubble.className = `chat-bubble ${kind}-bubble`;
        bubble.textContent = text;
        messages.appendChild(bubble);
        messages.scrollTop = messages.scrollHeight;
        return bubble;
    }

    async function sendMessage(message) {
        addMessage(message, "user");
        input.value = "";
        sendButton.disabled = true;
        const waiting = addMessage("Looking up the available record…", "bot");
        const payload = { message };
        if (context) payload.medicine_id = context.dataset.medicineId;
        try {
            const response = await fetch("/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json", "X-CSRFToken": csrfToken },
                body: JSON.stringify(payload)
            });
            const data = await response.json();
            waiting.textContent = data.response || data.error || "The assistant returned no response.";
        } catch (_error) {
            waiting.textContent = "The assistant is unavailable. Check your connection and try again.";
        } finally {
            sendButton.disabled = false;
            input.focus();
        }
    }

    form.addEventListener("submit", (event) => {
        event.preventDefault();
        const message = input.value.trim();
        if (message) sendMessage(message);
    });
    document.querySelectorAll(".suggestion-chip").forEach((chip) => {
        chip.addEventListener("click", () => sendMessage(chip.textContent));
    });
    document.getElementById("clear-chat").addEventListener("click", () => {
        messages.replaceChildren();
        addMessage("Chat cleared. Ask about information in a medicine record.", "bot");
        input.focus();
    });
})();
