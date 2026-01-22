import os
import glob
import re
from collections import Counter

class LawRAG:
    def __init__(self):
        self.documents = [] # List of dicts: {'content': str, 'source': str}
        print("Initialized LawRAG Engine (Simple Keyword Mode)")

    def ingest(self, directory_path):
        """
        Reads all .txt files from the given directory and stores them.
        """
        print(f"Ingesting documents from: {directory_path}")
        files = glob.glob(os.path.join(directory_path, "*.txt"))
        count = 0
        for fpath in files:
            try:
                with open(fpath, "r", encoding="utf-8") as f:
                    content = f.read()
                    # Simple chunking by paragraph (double newline)
                    chunks = content.split("\n\n")
                    for chunk in chunks:
                        if chunk.strip():
                            self.documents.append({
                                "content": chunk.strip(),
                                "source": os.path.basename(fpath)
                            })
                    count += 1
            except Exception as e:
                print(f"Error reading {fpath}: {e}")
        
        print(f"Ingested {count} files, resulting in {len(self.documents)} searchable chunks.")

    def retrieve(self, query, top_k=3):
        """
        Simple keyword overlap retrieval.
        """
        query_words = set(re.findall(r'\w+', query.lower()))
        scores = []
        
        for doc in self.documents:
            doc_words = set(re.findall(r'\w+', doc['content'].lower()))
            # Jaccard similarity-ish (intersection over query length for relevance focus)
            intersection = query_words.intersection(doc_words)
            score = len(intersection)
            
            if score > 0:
                scores.append((score, doc))
        
        # Sort by score desc
        scores.sort(key=lambda x: x[0], reverse=True)
        
        return [item[1] for item in scores[:top_k]]

    def answer(self, query):
        """
        Retreives context and formulates a response.
        """
        results = self.retrieve(query)
        
        if not results:
            return "I couldn't find any relevant legal documents matching your query."
            
        response = f"Based on the internal legal database, here is what I found regarding '{query}':\n"
        for i, doc in enumerate(results, 1):
            response += f"\n--- Source: {doc['source']} ---\n"
            response += f"{doc['content']}\n"
            
        return response

# Test block
if __name__ == "__main__":
    rag = LawRAG()
    # Assuming relative path for test
    rag.ingest("data/legal_docs")
    print(rag.answer("termination policy"))
