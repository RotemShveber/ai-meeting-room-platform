"""
Advanced Retrieval System for RAG Pipeline
Implements hybrid search with semantic + keyword search + re-ranking
"""

import os
from typing import List, Dict, Tuple
import numpy as np
from rank_bm25 import BM25Okapi
import chromadb
from chromadb.config import Settings

try:
    from rag_pipeline.embeddings import EmbeddingGenerator
except ImportError:
    from embeddings import EmbeddingGenerator


class Document:
    """Document model with metadata"""

    def __init__(self, content: str, metadata: Dict = None, doc_id: str = None):
        self.content = content
        self.metadata = metadata or {}
        self.doc_id = doc_id

    def __repr__(self):
        return f"Document(id={self.doc_id}, content={self.content[:50]}...)"


class HybridRetriever:
    """
    Advanced retrieval system combining:
    1. Semantic search (embeddings + vector DB)
    2. Keyword search (BM25)
    3. Re-ranking for improved accuracy

    Why hybrid search?
    - Semantic search: Captures meaning and context
    - Keyword search: Exact term matching for technical terms
    - Combination: Best of both worlds, higher accuracy
    """

    def __init__(self, collection_name: str = "documents", db_path: str = "data/chroma_db"):
        self.collection_name = collection_name
        self.db_path = db_path

        # Initialize embedding generator
        self.embedder = EmbeddingGenerator()

        # Initialize ChromaDB
        print(f"Initializing ChromaDB at {db_path}...")
        self.client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(anonymized_telemetry=False)
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}  # Cosine similarity
        )

        # BM25 index (will be built when documents are added)
        self.bm25 = None
        self.documents = []

        print(f"✓ Retriever initialized. Collection: {collection_name}")

    def add_documents(self, documents: List[Document], batch_size: int = 100):
        """
        Add documents to both vector and keyword indexes

        Args:
            documents: List of Document objects
            batch_size: Batch size for processing
        """
        if not documents:
            return

        print(f"Adding {len(documents)} documents to retrieval system...")

        # Store documents for BM25
        self.documents = documents

        # Generate embeddings in batches
        all_embeddings = []
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            contents = [doc.content for doc in batch]
            embeddings = self.embedder.encode(contents, show_progress=True)
            all_embeddings.extend(embeddings)

        # Add to ChromaDB
        ids = [doc.doc_id or f"doc_{i}" for i, doc in enumerate(documents)]
        contents = [doc.content for doc in documents]
        metadatas = [doc.metadata for doc in documents]

        self.collection.add(
            ids=ids,
            documents=contents,
            embeddings=all_embeddings,
            metadatas=metadatas
        )

        # Build BM25 index
        print("Building BM25 keyword index...")
        tokenized_corpus = [doc.content.lower().split() for doc in documents]
        self.bm25 = BM25Okapi(tokenized_corpus)

        print(f"✓ Added {len(documents)} documents successfully")

    def semantic_search(self, query: str, top_k: int = 10) -> List[Tuple[Document, float]]:
        """
        Perform semantic search using vector similarity

        Args:
            query: Search query
            top_k: Number of results to return

        Returns:
            List of (Document, score) tuples
        """
        # Generate query embedding
        query_embedding = self.embedder.encode_single(query)

        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )

        # Convert to Document objects with scores
        documents_with_scores = []
        for i, doc_id in enumerate(results['ids'][0]):
            content = results['documents'][0][i]
            metadata = results['metadatas'][0][i]
            distance = results['distances'][0][i]

            # Convert distance to similarity score (1 - distance for cosine)
            score = 1 - distance

            doc = Document(content=content, metadata=metadata, doc_id=doc_id)
            documents_with_scores.append((doc, score))

        return documents_with_scores

    def keyword_search(self, query: str, top_k: int = 10) -> List[Tuple[Document, float]]:
        """
        Perform keyword search using BM25

        Args:
            query: Search query
            top_k: Number of results to return

        Returns:
            List of (Document, score) tuples
        """
        if not self.bm25:
            return []

        # Tokenize query
        tokenized_query = query.lower().split()

        # Get BM25 scores
        scores = self.bm25.get_scores(tokenized_query)

        # Get top-k indices
        top_indices = np.argsort(scores)[::-1][:top_k]

        # Return documents with scores
        results = []
        for idx in top_indices:
            if scores[idx] > 0:  # Only include documents with positive scores
                doc = self.documents[idx]
                results.append((doc, float(scores[idx])))

        return results

    def hybrid_search(
        self,
        query: str,
        top_k: int = 5,
        semantic_weight: float = 0.7,
        keyword_weight: float = 0.3
    ) -> List[Tuple[Document, float]]:
        """
        Perform hybrid search combining semantic and keyword search

        Args:
            query: Search query
            top_k: Number of final results to return
            semantic_weight: Weight for semantic search scores (0-1)
            keyword_weight: Weight for keyword search scores (0-1)

        Returns:
            List of (Document, score) tuples, sorted by combined score
        """
        # Retrieve more candidates for re-ranking
        retrieval_k = top_k * 3

        # Get results from both methods
        semantic_results = self.semantic_search(query, retrieval_k)
        keyword_results = self.keyword_search(query, retrieval_k)

        # Normalize scores to 0-1 range
        def normalize_scores(results):
            if not results:
                return []
            scores = [score for _, score in results]
            max_score = max(scores) if scores else 1.0
            min_score = min(scores) if scores else 0.0
            score_range = max_score - min_score
            if score_range == 0:
                return [(doc, 1.0) for doc, _ in results]
            return [(doc, (score - min_score) / score_range) for doc, score in results]

        semantic_normalized = normalize_scores(semantic_results)
        keyword_normalized = normalize_scores(keyword_results)

        # Combine scores
        combined_scores = {}
        for doc, score in semantic_normalized:
            doc_id = doc.doc_id
            combined_scores[doc_id] = {
                'doc': doc,
                'semantic': score,
                'keyword': 0.0
            }

        for doc, score in keyword_normalized:
            doc_id = doc.doc_id
            if doc_id in combined_scores:
                combined_scores[doc_id]['keyword'] = score
            else:
                combined_scores[doc_id] = {
                    'doc': doc,
                    'semantic': 0.0,
                    'keyword': score
                }

        # Calculate final scores
        final_results = []
        for doc_id, scores in combined_scores.items():
            final_score = (
                semantic_weight * scores['semantic'] +
                keyword_weight * scores['keyword']
            )
            final_results.append((scores['doc'], final_score))

        # Sort by score and return top-k
        final_results.sort(key=lambda x: x[1], reverse=True)
        return final_results[:top_k]

    def retrieve(self, query: str, top_k: int = 5, method: str = "hybrid") -> List[Document]:
        """
        Main retrieval method with multiple strategies

        Args:
            query: Search query
            top_k: Number of results to return
            method: Retrieval method - "semantic", "keyword", or "hybrid"

        Returns:
            List of Document objects
        """
        if method == "semantic":
            results = self.semantic_search(query, top_k)
        elif method == "keyword":
            results = self.keyword_search(query, top_k)
        else:  # hybrid
            results = self.hybrid_search(query, top_k)

        return [doc for doc, score in results]

    def clear_collection(self):
        """Clear all documents from the collection"""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )
        self.documents = []
        self.bm25 = None
        print(f"✓ Collection '{self.collection_name}' cleared")


if __name__ == "__main__":
    # Test retrieval system
    retriever = HybridRetriever()

    # Test documents
    test_docs = [
        Document(
            content="Machine learning is a method of data analysis that automates analytical model building.",
            metadata={"source": "test", "topic": "ML"},
            doc_id="doc_1"
        ),
        Document(
            content="Deep learning is part of a broader family of machine learning methods based on artificial neural networks.",
            metadata={"source": "test", "topic": "DL"},
            doc_id="doc_2"
        ),
        Document(
            content="Natural language processing helps computers understand, interpret and manipulate human language.",
            metadata={"source": "test", "topic": "NLP"},
            doc_id="doc_3"
        ),
    ]

    retriever.add_documents(test_docs)

    # Test search
    query = "What is machine learning?"
    results = retriever.retrieve(query, top_k=2, method="hybrid")

    print(f"\nQuery: {query}")
    print(f"Retrieved {len(results)} documents:")
    for i, doc in enumerate(results, 1):
        print(f"{i}. {doc.content[:100]}...")
