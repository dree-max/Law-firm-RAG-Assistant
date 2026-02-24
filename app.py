import os
from flask import Flask, render_template, request, jsonify
from rag_engine import LawRAG

app = Flask(__name__)

rag = LawRAG()
data_path = os.path.join(os.path.dirname(__file__), "data", "legal_docs")
rag.ingest(data_path)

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

@app.route("/api/documents", methods=["GET"])
def documents():
    sources = list(set(doc["source"] for doc in rag.documents))
    return jsonify({"documents": sources, "chunk_count": len(rag.documents)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
