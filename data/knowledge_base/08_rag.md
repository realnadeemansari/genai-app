# Retrieval-Augmented Generation

Retrieval-Augmented Generation, or RAG, combines information retrieval with a generative language model.

The indexing pipeline is typically:

Documents → text extraction → chunking → embeddings → vector index.

At query time:

User question → query embedding → vector search → Top-K chunks → context construction → prompt → LLM → answer.

Chunking divides large documents into smaller pieces before embedding. Very small chunks can lose context, while very large chunks can contain unrelated information and consume more LLM context.

Chunk overlap repeats some content between adjacent chunks. It can reduce the chance that important information is split at a boundary.

Metadata should be retained for each chunk. A chunk record can contain text, source, page, section, and chunk ID.

Top-K retrieval returns the K highest-ranked chunks. A larger K can provide more evidence but may add irrelevant information and increase prompt size. A smaller K reduces noise but may miss required evidence.

A similarity threshold can be combined with Top-K. Results below a calibrated threshold can be rejected. Similarity thresholds should be evaluated for the selected embedding model and dataset.

RAG quality has at least two major components: retrieval quality and generation quality. Retrieval can be evaluated using metrics such as recall at K and ranking measures. Generation can be evaluated for correctness, relevance, groundedness, and completeness.

A RAG system should handle cases where no sufficiently relevant evidence is retrieved. It is often better to say that the knowledge base does not contain the answer than to invent unsupported information.

Source attribution can be implemented by preserving metadata through retrieval and including source labels in the LLM context.

A basic RAG application does not require LangChain. The components can be implemented directly using Python, an embedding model, FAISS or another vector store, and an LLM.

LangChain provides abstractions for document loaders, text splitters, embeddings, vector stores, prompts, retrievers, and model calls. Learning the underlying components first makes those abstractions easier to understand.

LangGraph is designed for stateful graph-based workflows. It can represent retrieval, generation, tool calls, decisions, retries, loops, and multi-step agent workflows.

A production RAG architecture may add reranking, metadata filtering, access control, prompt management, evaluation, monitoring, caching, guardrails, and CI/CD.
