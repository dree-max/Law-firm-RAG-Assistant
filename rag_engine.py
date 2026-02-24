import os
import glob
import re
from openai import OpenAI

_base_url = os.environ.get("AI_INTEGRATIONS_OPENAI_BASE_URL")
_api_key = os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY")

if _base_url and _api_key:
    client = OpenAI(base_url=_base_url, api_key=_api_key)
    print("AI integration connected.")
else:
    client = None
    print("Warning: AI credentials not found. Summarization and AI answers will be unavailable.")

class LawRAG:
    def __init__(self):
        self.documents = []
        self.full_documents = {}
        print("Initialized LawRAG Engine")

    def ingest(self, directory_path):
        print(f"Ingesting documents from: {directory_path}")
        files = glob.glob(os.path.join(directory_path, "*.txt"))
        count = 0
        for fpath in files:
            try:
                with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                    filename = os.path.basename(fpath)
                    self.full_documents[filename] = content
                    chunks = content.split("\n\n")
                    for chunk in chunks:
                        if chunk.strip():
                            self.documents.append({
                                "content": chunk.strip(),
                                "source": filename
                            })
                    count += 1
            except Exception as e:
                print(f"Error reading {fpath}: {e}")
        print(f"Ingested {count} files, resulting in {len(self.documents)} searchable chunks.")

    def ingest_text(self, filename, content):
        self.full_documents[filename] = content
        chunks = content.split("\n\n")
        added = 0
        for chunk in chunks:
            if chunk.strip():
                self.documents.append({
                    "content": chunk.strip(),
                    "source": filename
                })
                added += 1
        print(f"Ingested '{filename}': {added} chunks added.")
        return added

    def retrieve(self, query, top_k=5):
        query_words = set(re.findall(r'\w+', query.lower()))
        scores = []
        for doc in self.documents:
            doc_words = set(re.findall(r'\w+', doc['content'].lower()))
            intersection = query_words.intersection(doc_words)
            score = len(intersection)
            if score > 0:
                scores.append((score, doc))
        scores.sort(key=lambda x: x[0], reverse=True)
        return [item[1] for item in scores[:top_k]]

    def answer(self, query, conversation_history=None):
        results = self.retrieve(query)
        if not results:
            return "I couldn't find any relevant legal documents matching your query."

        context = ""
        for doc in results:
            context += f"\n[Source: {doc['source']}]\n{doc['content']}\n"

        if not client:
            fallback = f"Here is what I found regarding '{query}':\n"
            for doc in results:
                fallback += f"\n--- Source: {doc['source']} ---\n{doc['content']}\n"
            return fallback

        messages = [
            {
                "role": "system",
                "content": "You are Ralph, a legal document assistant. Answer the user's question based ONLY on the provided document excerpts. Be precise, cite the source document names, and note if the documents don't fully address the question. Use clear, professional language. You have access to the conversation history to maintain context."
            }
        ]

        if conversation_history:
            recent = conversation_history[-10:]
            for msg in recent:
                messages.append({"role": msg["role"], "content": msg["content"]})

        messages.append({
            "role": "user",
            "content": f"Based on the following legal document excerpts, answer this question: {query}\n\nDocument excerpts:{context}"
        })

        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=messages,
                max_tokens=1024,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"AI error, falling back to keyword results: {e}")
            fallback = f"Here is what I found regarding '{query}':\n"
            for doc in results:
                fallback += f"\n--- Source: {doc['source']} ---\n{doc['content']}\n"
            return fallback

    def summarize(self, filename):
        if filename not in self.full_documents:
            return None

        if not client:
            return "AI summarization is not available. Please check that AI credentials are configured."

        content = self.full_documents[filename]
        if len(content) > 15000:
            content = content[:15000] + "\n...[truncated]"

        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a legal document analyst. Provide a clear, structured summary of the document. Include: 1) Document type and parties involved, 2) Key terms and obligations, 3) Important dates or deadlines, 4) Notable clauses or provisions. Use professional but accessible language."
                    },
                    {
                        "role": "user",
                        "content": f"Please summarize this legal document:\n\n{content}"
                    }
                ],
                max_tokens=1024,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Summarization error: {e}")
            return f"Could not generate summary: {str(e)}"

if __name__ == "__main__":
    rag = LawRAG()
    rag.ingest("data/legal_docs")
    print(rag.answer("termination policy"))
