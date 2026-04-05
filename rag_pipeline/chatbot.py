"""
Interactive Chatbot Interface for RAG Pipeline
Allows users to query PDF documents conversationally
"""

import os
import sys
from pathlib import Path
from typing import List

try:
    from rag_pipeline.pipeline import RAGPipeline
except ImportError:
    from pipeline import RAGPipeline


class RAGChatbot:
    """
    Interactive chatbot for querying documents

    Features:
    - Load multiple PDFs
    - Ask questions in natural language
    - View sources and confidence
    - Switch retrieval methods
    - Conversation history
    """

    def __init__(self):
        self.rag = None
        self.conversation_history = []
        self.loaded_documents = []

    def initialize(self):
        """Initialize RAG pipeline"""
        try:
            print("\n" + "="*70)
            print("🤖  RAG-POWERED DOCUMENT Q&A CHATBOT")
            print("    Built with Anthropic Claude & Advanced Retrieval")
            print("="*70 + "\n")

            self.rag = RAGPipeline()
            return True
        except ValueError as e:
            print(f"\n✗ ERROR: {e}")
            print("\nPlease set your ANTHROPIC_API_KEY:")
            print("1. Create a .env file in the project root")
            print("2. Add: ANTHROPIC_API_KEY=your_key_here")
            print("\nOr export it: export ANTHROPIC_API_KEY=your_key_here")
            return False

    def load_documents_interactive(self):
        """Interactive document loading"""
        print("\n📚 LOAD DOCUMENTS")
        print("-" * 70)

        data_dir = Path("data")
        pdf_files = list(data_dir.glob("*.pdf"))

        if not pdf_files:
            print("No PDF files found in data/ directory.")
            print("\nPlease add PDF files to the data/ directory and restart.")
            return False

        print(f"\nFound {len(pdf_files)} PDF file(s):\n")
        for i, pdf in enumerate(pdf_files, 1):
            size_mb = pdf.stat().st_size / (1024 * 1024)
            print(f"  {i}. {pdf.name} ({size_mb:.2f} MB)")

        print("\nOptions:")
        print("  - Enter numbers (e.g., 1,2,3) to load specific files")
        print("  - Enter 'all' to load all files")
        print("  - Enter 'skip' to skip loading")

        choice = input("\nYour choice: ").strip().lower()

        if choice == 'skip':
            return False

        if choice == 'all':
            selected_pdfs = pdf_files
        else:
            try:
                indices = [int(x.strip()) - 1 for x in choice.split(',')]
                selected_pdfs = [pdf_files[i] for i in indices if 0 <= i < len(pdf_files)]
            except (ValueError, IndexError):
                print("✗ Invalid selection. Please try again.")
                return False

        if not selected_pdfs:
            print("✗ No files selected.")
            return False

        # Load documents
        pdf_paths = [str(pdf) for pdf in selected_pdfs]
        self.rag.load_documents(pdf_paths)
        self.loaded_documents = selected_pdfs

        return True

    def display_menu(self):
        """Display chatbot menu"""
        print("\n" + "="*70)
        print("CHATBOT MENU")
        print("="*70)
        print("Commands:")
        print("  - Type your question to get an answer")
        print("  - 'load'     : Load new documents")
        print("  - 'docs'     : Show loaded documents")
        print("  - 'history'  : Show conversation history")
        print("  - 'method'   : Change retrieval method (hybrid/semantic/keyword)")
        print("  - 'clear'    : Clear conversation history")
        print("  - 'help'     : Show this menu")
        print("  - 'quit'     : Exit chatbot")
        print("="*70 + "\n")

    def chat_loop(self):
        """Main chat loop"""
        self.display_menu()

        retrieval_method = "hybrid"
        top_k = 5

        while True:
            try:
                # Get user input
                user_input = input("\n💬 You: ").strip()

                if not user_input:
                    continue

                # Handle commands
                if user_input.lower() == 'quit':
                    print("\n👋 Goodbye! Thanks for using the RAG chatbot.\n")
                    break

                elif user_input.lower() == 'help':
                    self.display_menu()
                    continue

                elif user_input.lower() == 'load':
                    self.load_documents_interactive()
                    continue

                elif user_input.lower() == 'docs':
                    if self.loaded_documents:
                        print("\n📚 Loaded documents:")
                        for i, doc in enumerate(self.loaded_documents, 1):
                            print(f"  {i}. {doc.name}")
                    else:
                        print("\n✗ No documents loaded yet.")
                    continue

                elif user_input.lower() == 'history':
                    if self.conversation_history:
                        print("\n📜 Conversation History:")
                        print("-" * 70)
                        for i, (q, a) in enumerate(self.conversation_history, 1):
                            print(f"\n[{i}] Q: {q}")
                            print(f"    A: {a[:200]}..." if len(a) > 200 else f"    A: {a}")
                    else:
                        print("\n✗ No conversation history yet.")
                    continue

                elif user_input.lower() == 'method':
                    print("\nSelect retrieval method:")
                    print("  1. Hybrid (semantic + keyword) - RECOMMENDED")
                    print("  2. Semantic only (embeddings)")
                    print("  3. Keyword only (BM25)")

                    method_choice = input("\nChoice (1-3): ").strip()
                    if method_choice == '1':
                        retrieval_method = "hybrid"
                    elif method_choice == '2':
                        retrieval_method = "semantic"
                    elif method_choice == '3':
                        retrieval_method = "keyword"
                    else:
                        print("✗ Invalid choice. Keeping current method.")
                        continue

                    print(f"✓ Retrieval method set to: {retrieval_method}")
                    continue

                elif user_input.lower() == 'clear':
                    self.conversation_history = []
                    print("✓ Conversation history cleared.")
                    continue

                # Process question
                if not self.loaded_documents:
                    print("\n✗ Please load documents first using the 'load' command.")
                    continue

                # Query RAG pipeline
                result = self.rag.query(
                    question=user_input,
                    top_k=top_k,
                    retrieval_method=retrieval_method
                )

                # Display answer
                print(f"\n🤖 Assistant: {result['answer']}")

                # Display sources
                if result['sources']:
                    print(f"\n📖 Sources ({result['chunks_retrieved']} chunks retrieved):")
                    for i, source in enumerate(result['sources'][:3], 1):  # Show top 3
                        filename = source['metadata'].get('filename', 'Unknown')
                        print(f"\n  [{i}] {filename}")
                        print(f"      {source['content']}")

                # Save to history
                self.conversation_history.append((user_input, result['answer']))

            except KeyboardInterrupt:
                print("\n\n👋 Interrupted. Type 'quit' to exit or continue chatting.")
                continue
            except Exception as e:
                print(f"\n✗ Error: {e}")
                continue

    def run(self):
        """Run the chatbot"""
        if not self.initialize():
            return

        # Load documents
        if not self.load_documents_interactive():
            print("\n✗ No documents loaded. Exiting.")
            return

        # Start chat loop
        self.chat_loop()


def main():
    """Main entry point"""
    chatbot = RAGChatbot()
    chatbot.run()


if __name__ == "__main__":
    main()
