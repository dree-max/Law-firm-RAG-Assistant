var chat = document.getElementById("chat");
var form = document.getElementById("queryForm");
var input = document.getElementById("queryInput");
var sendBtn = document.getElementById("sendBtn");
var docInfo = document.getElementById("docInfo");
var uploadBtn = document.getElementById("uploadBtn");
var fileInput = document.getElementById("fileInput");
var docsBtn = document.getElementById("docsBtn");
var docsPanel = document.getElementById("docsPanel");
var docsList = document.getElementById("docsList");
var closeDocs = document.getElementById("closeDocs");
var newChatBtn = document.getElementById("newChatBtn");
var conversationList = document.getElementById("conversationList");
var menuBtn = document.getElementById("menuBtn");
var sidebar = document.getElementById("sidebar");

var currentConversationId = null;

function addMessage(text, role) {
    var div = document.createElement("div");
    div.className = "message " + role;
    var content = document.createElement("div");
    content.className = "message-content";
    content.textContent = text;
    div.appendChild(content);
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

function addTypingIndicator() {
    var div = document.createElement("div");
    div.className = "message assistant";
    div.id = "typing";
    var indicator = document.createElement("div");
    indicator.className = "typing-indicator";
    indicator.innerHTML = "<span></span><span></span><span></span>";
    div.appendChild(indicator);
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
}

function removeTypingIndicator() {
    var el = document.getElementById("typing");
    if (el) el.remove();
}

function clearChat() {
    chat.innerHTML = "";
    addMessage("Welcome! Upload your legal documents (.txt, .pdf, or .docx) and I can summarize them or answer questions about their contents.", "assistant");
}

function refreshDocInfo() {
    fetch("/api/documents")
        .then(function (r) { return r.json(); })
        .then(function (data) {
            docInfo.textContent = data.documents.length + " document(s) loaded \u00B7 " + data.chunk_count + " searchable chunks";
        })
        .catch(function () {});
}

function loadDocsList() {
    fetch("/api/documents")
        .then(function (r) { return r.json(); })
        .then(function (data) {
            docsList.innerHTML = "";
            if (data.documents.length === 0) {
                docsList.innerHTML = '<div class="doc-item"><span class="doc-name">No documents loaded yet</span></div>';
                return;
            }
            data.documents.forEach(function (name) {
                var item = document.createElement("div");
                item.className = "doc-item";
                var nameSpan = document.createElement("span");
                nameSpan.className = "doc-name";
                nameSpan.textContent = name;
                var btn = document.createElement("button");
                btn.className = "summarize-btn";
                btn.textContent = "Summarize";
                btn.addEventListener("click", function () { summarizeDoc(name); });
                item.appendChild(nameSpan);
                item.appendChild(btn);
                docsList.appendChild(item);
            });
        });
}

function summarizeDoc(filename) {
    docsPanel.style.display = "none";
    addMessage("Summarize: " + filename, "user");
    addTypingIndicator();
    sendBtn.disabled = true;

    fetch("/api/summarize", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ filename: filename, conversation_id: currentConversationId }),
    })
        .then(function (r) { return r.json(); })
        .then(function (data) {
            removeTypingIndicator();
            if (data.error) {
                addMessage("Error: " + data.error, "assistant");
            } else {
                addMessage(data.summary, "assistant");
            }
        })
        .catch(function () {
            removeTypingIndicator();
            addMessage("Something went wrong generating the summary.", "assistant");
        })
        .finally(function () {
            sendBtn.disabled = false;
            loadConversations();
        });
}

function loadConversations() {
    fetch("/api/conversations")
        .then(function (r) { return r.json(); })
        .then(function (data) {
            conversationList.innerHTML = "";
            data.conversations.forEach(function (conv) {
                var item = document.createElement("div");
                item.className = "conv-item" + (conv.id === currentConversationId ? " active" : "");

                var textSpan = document.createElement("span");
                textSpan.className = "conv-item-text";
                var preview = conv.first_message || "New conversation";
                if (preview.length > 40) preview = preview.substring(0, 40) + "...";
                textSpan.textContent = preview;

                var deleteBtn = document.createElement("button");
                deleteBtn.className = "conv-delete";
                deleteBtn.innerHTML = "&#128465;";
                deleteBtn.title = "Delete";
                deleteBtn.addEventListener("click", function (e) {
                    e.stopPropagation();
                    deleteConversation(conv.id);
                });

                item.addEventListener("click", function () {
                    loadConversation(conv.id);
                });

                item.appendChild(textSpan);
                item.appendChild(deleteBtn);
                conversationList.appendChild(item);
            });
        });
}

function loadConversation(convId) {
    currentConversationId = convId;
    chat.innerHTML = "";
    addMessage("Welcome! Upload your legal documents (.txt, .pdf, or .docx) and I can summarize them or answer questions about their contents.", "assistant");

    fetch("/api/conversations/" + convId)
        .then(function (r) { return r.json(); })
        .then(function (data) {
            data.messages.forEach(function (msg) {
                addMessage(msg.content, msg.role);
            });
            loadConversations();
        });

    if (window.innerWidth <= 768) {
        sidebar.classList.remove("visible");
    }
}

function deleteConversation(convId) {
    fetch("/api/conversations/" + convId, { method: "DELETE" })
        .then(function () {
            if (currentConversationId === convId) {
                currentConversationId = null;
                clearChat();
            }
            loadConversations();
        });
}

function startNewChat() {
    currentConversationId = null;
    clearChat();
    loadConversations();
    input.focus();
    if (window.innerWidth <= 768) {
        sidebar.classList.remove("visible");
    }
}

uploadBtn.addEventListener("click", function () {
    fileInput.click();
});

fileInput.addEventListener("change", function () {
    var file = fileInput.files[0];
    if (!file) return;

    var ext = file.name.split(".").pop().toLowerCase();
    if (["txt", "pdf", "docx", "doc"].indexOf(ext) === -1) {
        addMessage("Unsupported file type. Please upload .txt, .pdf, or .docx files.", "assistant");
        fileInput.value = "";
        return;
    }

    var formData = new FormData();
    formData.append("file", file);

    addMessage("Uploading: " + file.name, "user");
    addTypingIndicator();

    fetch("/api/upload", {
        method: "POST",
        body: formData,
    })
        .then(function (r) { return r.json(); })
        .then(function (data) {
            removeTypingIndicator();
            if (data.error) {
                addMessage("Upload failed: " + data.error, "assistant");
            } else {
                addMessage(
                    "Successfully uploaded '" + data.filename + "' (" + data.chunks + " sections indexed). You can now ask questions about it or click Documents to summarize it.",
                    "assistant"
                );
                refreshDocInfo();
            }
        })
        .catch(function () {
            removeTypingIndicator();
            addMessage("Upload failed. Please try again.", "assistant");
        });

    fileInput.value = "";
});

docsBtn.addEventListener("click", function () {
    if (docsPanel.style.display === "none") {
        loadDocsList();
        docsPanel.style.display = "block";
    } else {
        docsPanel.style.display = "none";
    }
});

closeDocs.addEventListener("click", function () {
    docsPanel.style.display = "none";
});

newChatBtn.addEventListener("click", startNewChat);

menuBtn.addEventListener("click", function () {
    if (window.innerWidth <= 768) {
        sidebar.classList.toggle("visible");
    } else {
        sidebar.classList.toggle("hidden");
    }
});

form.addEventListener("submit", async function (e) {
    e.preventDefault();
    var query = input.value.trim();
    if (!query) return;

    addMessage(query, "user");
    input.value = "";
    sendBtn.disabled = true;
    addTypingIndicator();

    try {
        var res = await fetch("/api/query", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: query, conversation_id: currentConversationId }),
        });
        var data = await res.json();
        removeTypingIndicator();

        if (data.conversation_id) {
            currentConversationId = data.conversation_id;
        }

        if (data.error) {
            addMessage("Error: " + data.error, "assistant");
        } else {
            addMessage(data.answer, "assistant");
        }
        loadConversations();
    } catch (err) {
        removeTypingIndicator();
        addMessage("Something went wrong. Please try again.", "assistant");
    }

    sendBtn.disabled = false;
    input.focus();
});

refreshDocInfo();
loadConversations();
