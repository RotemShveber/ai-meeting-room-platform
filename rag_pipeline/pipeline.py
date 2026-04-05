"""
Advanced RAG Pipeline with Anthropic Claude
Implements complete RAG workflow: Document Processing -> Retrieval -> Generation
"""

import os
from typing import List, Optional, Dict
from pathlib import Path
from dotenv import load_dotenv

from pypdf import PdfReader
from anthropic import Anthropic
import tiktoken

try:
    from rag_pipeline.retrieval import HybridRetriever, Document
except ImportError:
    from retrieval import HybridRetriever, Document


class DocumentProcessor:
    """
    Processes PDF documents with semantic chunking

    Why semantic chunking?
    - Better context preservation than fixed-size chunks
    - Respects document structure (paragraphs, sections)
    - Improves retrieval accuracy
    """

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        # Use tiktoken for accurate token counting (same as Claude)
        self.tokenizer = tiktoken.get_encoding("cl100k_base")

    def load_pdf(self, pdf_path: str) -> str:
        """
        Extract text from PDF

        Args:
            pdf_path: Path to PDF file

        Returns:
            Extracted text content
        """
        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page_num, page in enumerate(reader.pages, 1):
                page_text = page.extract_text()
                text += f"\n\n--- Page {page_num} ---\n\n{page_text}"

            print(f"✓ Loaded PDF: {pdf_path} ({len(reader.pages)} pages)")
            return text
        except Exception as e:
            print(f"✗ Error loading PDF {pdf_path}: {e}")
            return ""

    def chunk_text(self, text: str, metadata: Dict = None) -> List[Document]:
        """
        Split text into overlapping chunks for better retrieval

        Args:
            text: Full text to chunk
            metadata: Metadata to attach to each chunk

        Returns:
            List of Document objects
        """
        # Split by paragraphs first (semantic boundary)
        paragraphs = text.split('\n\n')

        chunks = []
        current_chunk = ""
        chunk_id = 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            # Check if adding this paragraph exceeds chunk size
            tokens_current = len(self.tokenizer.encode(current_chunk))
            tokens_para = len(self.tokenizer.encode(para))

            if tokens_current + tokens_para > self.chunk_size and current_chunk:
                # Save current chunk
                chunk_metadata = {**(metadata or {}), "chunk_id": chunk_id}
                filename = metadata.get('filename', 'doc') if metadata else 'doc'
                chunks.append(Document(
                    content=current_chunk.strip(),
                    metadata=chunk_metadata,
                    doc_id=f"{filename}_{chunk_id}"
                ))
                chunk_id += 1

                # Start new chunk with overlap
                words = current_chunk.split()
                overlap_words = words[-self.chunk_overlap:] if len(words) > self.chunk_overlap else words
                current_chunk = " ".join(overlap_words) + "\n\n" + para
            else:
                current_chunk += "\n\n" + para if current_chunk else para

        # Add final chunk
        if current_chunk:
            chunk_metadata = {**(metadata or {}), "chunk_id": chunk_id}
            filename = metadata.get('filename', 'doc') if metadata else 'doc'
            chunks.append(Document(
                content=current_chunk.strip(),
                metadata=chunk_metadata,
                doc_id=f"{filename}_{chunk_id}"
            ))

        print(f"✓ Created {len(chunks)} chunks from text")
        return chunks

    def process_pdf(self, pdf_path: str) -> List[Document]:
        """
        Complete PDF processing: load and chunk

        Args:
            pdf_path: Path to PDF file

        Returns:
            List of Document chunks
        """
        text = self.load_pdf(pdf_path)
        if not text:
            return []

        metadata = {
            "source": pdf_path,
            "filename": Path(pdf_path).name
        }

        return self.chunk_text(text, metadata)

    def process_multiple_pdfs(self, pdf_paths: List[str]) -> List[Document]:
        """
        Process multiple PDFs

        Args:
            pdf_paths: List of PDF file paths

        Returns:
            List of all Document chunks
        """
        all_chunks = []
        for pdf_path in pdf_paths:
            chunks = self.process_pdf(pdf_path)
            all_chunks.extend(chunks)

        print(f"✓ Processed {len(pdf_paths)} PDFs into {len(all_chunks)} total chunks")
        return all_chunks


class RAGPipeline:
    """
    Complete RAG pipeline with Anthropic Claude

    Components:
    1. Document Processing: PDF -> Chunks
    2. Retrieval: Hybrid search for relevant chunks
    3. Generation: Claude generates answer from context

    Why Anthropic Claude?
    - 200K context window: Can handle large retrieved contexts
    - Superior reasoning: Better at synthesizing information
    - Accurate citations: Good at grounding answers in source material
    """

    def __init__(self, api_key: str = None, model: str = "claude-3-5-sonnet-20241022"):
        # Load API key
        load_dotenv()
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found. Set it in .env file or pass as argument.")

        self.model = model
        self.client = Anthropic(api_key=self.api_key)

        # Initialize components
        self.processor = DocumentProcessor()
        self.retriever = HybridRetriever()

        print(f"✓ RAG Pipeline initialized with model: {model}")

    def load_documents(self, pdf_paths: List[str]):
        """
        Load and index PDF documents

        Args:
            pdf_paths: List of paths to PDF files
        """
        print(f"\n{'='*60}")
        print(f"LOADING DOCUMENTS")
        print(f"{'='*60}")

        # Process PDFs into chunks
        chunks = self.processor.process_multiple_pdfs(pdf_paths)

        if not chunks:
            print("✗ No documents loaded")
            return

        # Add to retriever
        self.retriever.add_documents(chunks)

        print(f"\n✓ Document loading complete!")
        print(f"  Total chunks: {len(chunks)}")
        print(f"{'='*60}\n")

    def query(
        self,
        question: str,
        top_k: int = 5,
        retrieval_method: str = "hybrid",
        temperature: float = 0.0,
        max_tokens: int = 2000
    ) -> Dict:
        """
        Answer a question using RAG

        Args:
            question: User's question
            top_k: Number of chunks to retrieve
            retrieval_method: "semantic", "keyword", or "hybrid"
            temperature: Claude temperature (0=deterministic, 1=creative)
            max_tokens: Maximum response length

        Returns:
            Dictionary with answer, sources, and metadata
        """
        print(f"\n{'='*60}")
        print(f"PROCESSING QUERY")
        print(f"{'='*60}")
        print(f"Question: {question}\n")

        # 1. RETRIEVAL: Get relevant documents
        print(f"Retrieving relevant chunks (method: {retrieval_method}, top_k: {top_k})...")
        retrieved_docs = self.retriever.retrieve(question, top_k=top_k, method=retrieval_method)

        if not retrieved_docs:
            return {
                "answer": "I couldn't find any relevant information to answer your question.",
                "sources": [],
                "chunks_retrieved": 0
            }

        print(f"✓ Retrieved {len(retrieved_docs)} relevant chunks\n")

        # 2. CONTEXT BUILDING: Combine retrieved chunks
        context = self._build_context(retrieved_docs)

        # 3. GENERATION: Generate answer with Claude
        print(f"Generating answer with {self.model}...")
        answer = self._generate_answer(question, context, temperature, max_tokens)

        print(f"✓ Answer generated\n")
        print(f"{'='*60}\n")

        # 4. PREPARE RESPONSE
        sources = [
            {
                "content": doc.content[:200] + "..." if len(doc.content) > 200 else doc.content,
                "metadata": doc.metadata
            }
            for doc in retrieved_docs
        ]

        return {
            "answer": answer,
            "sources": sources,
            "chunks_retrieved": len(retrieved_docs),
            "retrieval_method": retrieval_method
        }

    def _build_context(self, documents: List[Document]) -> str:
        """
        Build context string from retrieved documents

        Args:
            documents: List of retrieved documents

        Returns:
            Formatted context string
        """
        context_parts = []
        for i, doc in enumerate(documents, 1):
            source = doc.metadata.get('filename', 'Unknown')
            chunk_id = doc.metadata.get('chunk_id', 'Unknown')

            context_parts.append(
                f"[Source {i}: {source}, Chunk {chunk_id}]\n{doc.content}\n"
            )

        return "\n---\n\n".join(context_parts)

    def _generate_answer(
        self,
        question: str,
        context: str,
        temperature: float,
        max_tokens: int
    ) -> str:
        """
        Generate answer using Claude with retrieved context

        Args:
            question: User's question
            context: Retrieved context
            temperature: Sampling temperature
            max_tokens: Maximum response tokens

        Returns:
            Generated answer
        """
        # Craft prompt for Claude
        system_prompt = """You are a helpful AI assistant that answers questions based on provided context.

Your task:
1. Carefully read the provided context from the documents
2. Answer the question using ONLY information from the context
3. If the answer is not in the context, say so clearly
4. Cite sources by referencing [Source X] when making claims
5. Be concise but comprehensive

Remember: Never make up information. Only use what's in the context."""

        user_prompt = f"""Context from documents:

{context}

---

Question: {question}

Please provide a clear, accurate answer based solely on the context above. Cite your sources."""

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )

            return response.content[0].text

        except Exception as e:
            return f"Error generating answer: {str(e)}"

    def clear_documents(self):
        """Clear all loaded documents"""
        self.retriever.clear_collection()
        print("✓ All documents cleared from RAG pipeline")


if __name__ == "__main__":
    # Test RAG pipeline
    print("Testing RAG Pipeline...")

    # Initialize
    rag = RAGPipeline()

    # Test with sample documents (you would use real PDFs)
    print("\nThis is a test module. Use chatbot.py for interactive Q&A.")
