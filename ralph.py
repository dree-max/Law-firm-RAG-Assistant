
import sys
import time
import argparse
import subprocess
import os

def main():
    parser = argparse.ArgumentParser(description="Ralph Mode: Iterate until done.")
    parser.add_argument("command", nargs="*", help="Command to run in loop (optional)")
    args = parser.parse_args()

    print("\n[Ralph Mode Activated: Law Firm RAG Edition]")
    
    # Initialize RAG
    from rag_engine import LawRAG
    rag = LawRAG()
    # Ingest data from the default path (relative to this script)
    data_path = os.path.join(os.path.dirname(__file__), "data", "legal_docs")
    rag.ingest(data_path)

    print("I'm ready to answer legal questions! (Press Ctrl+C to stop, type 'exit' to quit)\n")

    try:
        while True:
            # If command arguments were provided, treat them as a one-off query
            if args.command:
                query = " ".join(args.command)
                timestamp = time.strftime("%H:%M:%S")
                print(f"[{timestamp}] Processing query: {query}")
                print(rag.answer(query))
                break # Exit after processing the command line arg
            
            # Interactive mode
            try:
                query = input("\nLegal Query > ")
                if query.lower() in ['exit', 'quit']:
                    print("Ralph signing off.")
                    break
                
                if not query.strip():
                    continue

                print(rag.answer(query))
                
            except EOFError:
                break
            
    except KeyboardInterrupt:
        print("\n\nRalph sleeping now. Bye!")

if __name__ == "__main__":
    main()
