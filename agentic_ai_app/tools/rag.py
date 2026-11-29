from dataclasses import dataclass, field
from pydantic import BaseModel, Field

class SearchDocumentInput(BaseModel):
    query: str = Field(description="Search query for finding relevant documents.")
    top_k: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of document to retrieve."
    )

class SearchDocumentTool:
    def __init__(self, retriever):
        self.retriever = retriever

    def __call__(self, query: str, top_k: int=5):
        documents = self.retriever.search(query=query, top_k=top_k)
        return "\n\n".join([f"[Document {i + 1}]\n{doc.text}" for i, doc in enumerate(documents)])

class RAGRetriever:
    def __init__(self, vector_store, bm25, rrf, reranker):
        self.vector_store = vector_store
        self.bm25 = bm25
        self.rrf = rrf
        self.reranker = reranker

    def search(self, query: str, top_k: int = 5):
        dense_results = self.vector_store.search(query, top_k=20)
        sparse_results = self.bm25.search(query, top_k=20)
        hybrid_search =  self.rrf(dense_results, sparse_results)
        reranked = self.reranker.rank(query, hybrid_search)
        return reranked[:top_k]

class EvidenceEvaluation(BaseModel):
    sufficient: bool
    reason: str
    next_action: str


@dataclass
class AgenticRAGState:
    user_query: str
    plan: list[str] = field(
        default_factory=list
    )
    observations: list[str] = field(
        default_factory=list
    )
    retrieved_documents: list[str] = field(
        default_factory=list
    )
    search_queries: list[str] = field(
        default_factory=list
    )
    iteration: int = 0
    retrieval_count: int = 0
    final_answer: str | None = None

class AgentAction(BaseModel):
    action: str
    query: str | None = None
        