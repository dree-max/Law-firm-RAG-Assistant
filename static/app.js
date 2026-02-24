const chat = document.getElementById("chat");
const form = document.getElementById("queryForm");
const input = document.getElementById("queryInput");
const sendBtn = document.getElementById("sendBtn");
const docInfo = document.getElementById("docInfo");
const uploadBtn = document.getElementById("uploadBtn");
const fileInput = document.getElementById("fileInput");
const docsBtn = document.getElementById("docsBtn");
const docsPanel = document.getElementById("docsPanel");
const docsList = document.getElementById("docsList");
const closeDocs = document.getElementById("closeDocs");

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

function refreshDocInfo() {
    fetch("/api/documents")
        .then(function (r) { return r.json(); })
        .then(function (data) {
            docInfo.textContent =
                data.documents.length +
                " document(s) loaded \u00B7 " +
                data.chunk_count +
                " searchable chunks";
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
                btn.addEventListener("click", function () {
                    summarizeDoc(name);
                });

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
        body: JSON.stringify({ filename: filename }),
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
        });
}

uploadBtn.addEventListener("click", function () {
    fileInput.click();
});

fileInput.addEventListener("change", function () {
    var file = fileInput.files[0];
    if (!file) return;

    if (!file.name.endsWith(".txt")) {
        addMessage("Only .txt files are supported. Please upload a text file.", "assistant");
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

refreshDocInfo();
