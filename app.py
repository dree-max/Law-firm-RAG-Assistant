import os
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from rag_engine import LawRAG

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
    if not user_query:
        return jsonify({"error": "Empty query"}), 400
    answer = rag.answer(user_query)
    return jsonify({"answer": answer})

@app.route("/api/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    filename = secure_filename(file.filename)
    if not filename.endswith(".txt"):
        return jsonify({"error": "Only .txt files are supported"}), 400

    filepath = os.path.join(UPLOAD_DIR, filename)
    if os.path.exists(filepath):
        base, ext = os.path.splitext(filename)
        counter = 1
        while os.path.exists(os.path.join(UPLOAD_DIR, f"{base}_{counter}{ext}")):
            counter += 1
        filename = f"{base}_{counter}{ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)
    file.save(filepath)

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    chunks = rag.ingest_text(filename, content)
    return jsonify({
        "message": f"Uploaded '{filename}' successfully",
        "filename": filename,
        "chunks": chunks
    })

@app.route("/api/summarize", methods=["POST"])
def summarize():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid request"}), 400
    filename = data.get("filename", "").strip()
    if not filename:
        return jsonify({"error": "No filename specified"}), 400

    summary = rag.summarize(filename)
    if summary is None:
        return jsonify({"error": f"Document '{filename}' not found"}), 404
    return jsonify({"summary": summary, "filename": filename})

@app.route("/api/documents", methods=["GET"])
def documents():
    sources = list(set(doc["source"] for doc in rag.documents))
    return jsonify({"documents": sorted(sources), "chunk_count": len(rag.documents)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
