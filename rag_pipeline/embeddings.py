"""
Advanced Embedding Generation for RAG Pipeline
Uses sentence-transformers for high-quality embeddings
"""

import os
from typing import List
import numpy as np
from sentence_transformers import SentenceTransformer


class EmbeddingGenerator:
    """
    Handles embedding generation with caching and optimization

    Why this model?
    - all-MiniLM-L6-v2: Lightweight, fast, and accurate for semantic search
    - 384 dimensions: Good balance between performance and accuracy
    - Trained on massive dataset: 1B+ sentence pairs
    """

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        print(f"Loading embedding model: {model_name}...")
        self.model = SentenceTransformer(model_name)
        print(f"✓ Model loaded. Embedding dimension: {self.model.get_sentence_embedding_dimension()}")

    def encode(self, texts: List[str], batch_size: int = 32, show_progress: bool = False) -> np.ndarray:
        """
        Generate embeddings for a list of texts

        Args:
            texts: List of text strings to embed
            batch_size: Number of texts to process at once
            show_progress: Show progress bar

        Returns:
            Numpy array of embeddings
        """
        if not texts:
            return np.array([])

        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True,
            normalize_embeddings=True  # L2 normalization for cosine similarity
        )

        return embeddings

    def encode_single(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text

        Args:
            text: Text string to embed

        Returns:
            Numpy array embedding
        """
        return self.encode([text])[0]

    def compute_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Compute cosine similarity between two embeddings

        Args:
            embedding1: First embedding vector
            embedding2: Second embedding vector

        Returns:
            Similarity score (0-1)
        """
        # Since embeddings are normalized, dot product = cosine similarity
        return float(np.dot(embedding1, embedding2))

    def compute_similarities(self, query_embedding: np.ndarray, doc_embeddings: np.ndarray) -> np.ndarray:
        """
        Compute similarities between query and multiple documents

        Args:
            query_embedding: Query embedding vector
            doc_embeddings: Array of document embeddings

        Returns:
            Array of similarity scores
        """
        # Matrix multiplication for efficient computation
        return np.dot(doc_embeddings, query_embedding)


if __name__ == "__main__":
    # Test embedding generation
    embedder = EmbeddingGenerator()

    test_texts = [
        "Machine learning is a subset of artificial intelligence.",
        "Deep learning uses neural networks with multiple layers.",
        "I love eating pizza for dinner."
    ]

    print("\nGenerating embeddings...")
    embeddings = embedder.encode(test_texts, show_progress=True)

    print(f"\nGenerated {len(embeddings)} embeddings")
    print(f"Embedding shape: {embeddings[0].shape}")

    # Test similarity
    sim_0_1 = embedder.compute_similarity(embeddings[0], embeddings[1])
    sim_0_2 = embedder.compute_similarity(embeddings[0], embeddings[2])

    print(f"\nSimilarity between text 0 and 1 (related): {sim_0_1:.3f}")
    print(f"Similarity between text 0 and 2 (unrelated): {sim_0_2:.3f}")
