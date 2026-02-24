const chat = document.getElementById("chat");
const form = document.getElementById("queryForm");
const input = document.getElementById("queryInput");
const sendBtn = document.getElementById("sendBtn");
const docInfo = document.getElementById("docInfo");

function addMessage(text, role) {
    const div = document.createElement("div");
    div.className = "message " + role;

    const content = document.createElement("div");
    content.className = "message-content";
    content.textContent = text;
    div.appendChild(content);

    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

function addTypingIndicator() {
    const div = document.createElement("div");
    div.className = "message assistant";
    div.id = "typing";

    const indicator = document.createElement("div");
    indicator.className = "typing-indicator";
    indicator.innerHTML = "<span></span><span></span><span></span>";
    div.appendChild(indicator);

    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

function removeTypingIndicator() {
    const el = document.getElementById("typing");
    if (el) el.remove();
}

form.addEventListener("submit", async function (e) {
    e.preventDefault();
    const query = input.value.trim();
    if (!query) return;

    addMessage(query, "user");
    input.value = "";
    sendBtn.disabled = true;
    addTypingIndicator();

    try {
        const res = await fetch("/api/query", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: query }),
        });
        const data = await res.json();
        removeTypingIndicator();

        if (data.error) {
            addMessage("Error: " + data.error, "assistant");
        } else {
            addMessage(data.answer, "assistant");
        }
    } catch (err) {
        removeTypingIndicator();
        addMessage("Something went wrong. Please try again.", "assistant");
    }

    sendBtn.disabled = false;
    input.focus();
});

fetch("/api/documents")
    .then((r) => r.json())
    .then((data) => {
        docInfo.textContent =
            data.documents.length +
            " document(s) loaded \u00B7 " +
            data.chunk_count +
            " searchable chunks";
    })
    .catch(() => {});
