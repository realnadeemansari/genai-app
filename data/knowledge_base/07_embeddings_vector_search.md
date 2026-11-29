# Embeddings and Vector Search

An embedding is a numerical vector representing information such as text. Embedding models are commonly used for semantic search, clustering, recommendation, and retrieval.

A generative LLM produces text, while an embedding model produces vectors. A suitable embedding model should represent semantically similar texts with nearby vectors.

Embedding dimension is the number of numerical values in each vector. The dimension depends on the embedding model.

For semantic retrieval, documents and queries should generally be embedded using the same compatible embedding model and vector space.

Cosine similarity measures the directional similarity between two vectors. Its mathematical range is -1 to 1. For normalized vectors, cosine similarity is equivalent to the dot product.

FAISS is a library for efficient similarity search and clustering of dense vectors. IndexFlatIP performs exact inner-product search. With normalized embeddings, it can serve as an exact cosine-similarity baseline.

IndexFlatL2 performs exact Euclidean-distance search. Approximate nearest-neighbor approaches trade some exactness for improved speed and memory efficiency at scale.

IVF indexes partition vectors into clusters and search selected clusters. HNSW uses a graph-based structure to navigate toward nearby vectors.

A vector search system should preserve metadata alongside vectors. Metadata can identify document name, page, section, chunk ID, timestamp, or tenant.

A similarity score should not automatically be interpreted as a probability. Its meaning depends on the embedding model and similarity metric.
