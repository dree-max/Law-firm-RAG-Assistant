import os
import uuid
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from rag_engine import LawRAG
from text_extractor import extract_text, is_allowed_file
import db

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024

@app.errorhandler(413)
def too_large(e):
    return jsonify({"error": "File too large. Maximum size is 10MB."}), 413

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "data", "legal_docs")
os.makedirs(UPLOAD_DIR, exist_ok=True)

rag = LawRAG()
rag.ingest(UPLOAD_DIR)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/query", methods=["POST"])
def query():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid request"}), 400
    user_query = data.get("query", "").strip()
    conversation_id = data.get("conversation_id")
    if not user_query:
        return jsonify({"error": "Empty query"}), 400

    if not conversation_id:
        conversation_id = db.create_conversation()

    history = db.get_messages(conversation_id)
    history_list = [{"role": m["role"], "content": m["content"]} for m in history]
    history_list.append({"role": "user", "content": user_query})

    db.add_message(conversation_id, "user", user_query)

    answer = rag.answer(user_query, conversation_history=history_list)

    db.add_message(conversation_id, "assistant", answer)

    return jsonify({"answer": answer, "conversation_id": conversation_id})

@app.route("/api/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    original_filename = secure_filename(file.filename)
    if not is_allowed_file(original_filename):
        return jsonify({"error": "Unsupported file type. Please upload .txt, .pdf, or .docx files."}), 400

    ext = os.path.splitext(original_filename)[1]
    temp_name = f"_tmp_{uuid.uuid4().hex}{ext}"
    temp_path = os.path.join(UPLOAD_DIR, temp_name)
    file.save(temp_path)

    try:
        text_content = extract_text(temp_path)
    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return jsonify({"error": f"Could not read file: {str(e)}"}), 400

    base = os.path.splitext(original_filename)[0]
    txt_filename = base + ".txt"

    txt_path = os.path.join(UPLOAD_DIR, txt_filename)
    if os.path.exists(txt_path):
        counter = 1
        while os.path.exists(os.path.join(UPLOAD_DIR, f"{base}_{counter}.txt")):
            counter += 1
        txt_filename = f"{base}_{counter}.txt"
        txt_path = os.path.join(UPLOAD_DIR, txt_filename)

    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(text_content)

    if os.path.exists(temp_path):
        os.remove(temp_path)

    chunks = rag.ingest_text(txt_filename, text_content)
    return jsonify({
        "message": f"Uploaded '{original_filename}' successfully",
        "filename": txt_filename,
        "chunks": chunks
    })

@app.route("/api/summarize", methods=["POST"])
def summarize():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid request"}), 400
    filename = data.get("filename", "").strip()
    conversation_id = data.get("conversation_id")
    if not filename:
        return jsonify({"error": "No filename specified"}), 400

    summary = rag.summarize(filename)
    if summary is None:
        return jsonify({"error": f"Document '{filename}' not found"}), 404

    if conversation_id:
        db.add_message(conversation_id, "user", f"Summarize: {filename}")
        db.add_message(conversation_id, "assistant", summary)

    return jsonify({"summary": summary, "filename": filename})

@app.route("/api/documents", methods=["GET"])
def documents():
    sources = list(set(doc["source"] for doc in rag.documents))
    return jsonify({"documents": sorted(sources), "chunk_count": len(rag.documents)})

@app.route("/api/conversations", methods=["GET"])
def list_conversations():
    convos = db.get_conversations()
    result = []
    for c in convos:
        result.append({
            "id": c["id"],
            "created_at": c["created_at"].isoformat() if c["created_at"] else None,
            "first_message": c["first_message"],
            "message_count": c["message_count"]
        })
    return jsonify({"conversations": result})

@app.route("/api/conversations/<int:conv_id>", methods=["GET"])
def get_conversation(conv_id):
    messages = db.get_messages(conv_id)
    result = []
    for m in messages:
        result.append({
            "role": m["role"],
            "content": m["content"],
            "created_at": m["created_at"].isoformat() if m["created_at"] else None
        })
    return jsonify({"conversation_id": conv_id, "messages": result})

@app.route("/api/conversations/<int:conv_id>", methods=["DELETE"])
def delete_conv(conv_id):
    db.delete_conversation(conv_id)
    return jsonify({"message": "Conversation deleted"})

@app.route("/api/conversations/new", methods=["POST"])
def new_conversation():
    conv_id = db.create_conversation()
    return jsonify({"conversation_id": conv_id})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
