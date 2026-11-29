# rag/bm25.py
# rag/dense.py
# rag/rrf.py
from sentence_transformers import CrossEncoder
from sentence_transformers import SentenceTransformer

import faiss
import numpy as np
from rank_bm25 import BM25Okapi
from dataclasses import dataclass
from typing import Any

import os
from dotenv import load_dotenv

load_dotenv("sbx.env")
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

@dataclass
class Document:
    id: str
    text: str
    metadata: dict[str, Any]


documents = [
    Document(
        id="1",
        text="Customers can request a refund within 30 days of purchase.",
        metadata={
            "category": "refund",
            "source": "policy.pdf",
        },
    ),
    Document(
        id="2",
        text="Refund requests after 30 days are normally not eligible.",
        metadata={
            "category": "refund",
            "source": "policy.pdf",
        },
    ),
    Document(
        id="3",
        text="Premium customers can receive refunds within 60 days.",
        metadata={
            "category": "refund",
            "source": "premium_policy.pdf",
        },
    ),
    Document(
        id="4",
        text="Orders can be cancelled before they are shipped.",
        metadata={
            "category": "orders",
            "source": "orders.pdf",
        },
    ),
    Document(
        id="5",
        text="Shipping usually takes between 3 and 7 business days.",
        metadata={
            "category": "shipping",
            "source": "shipping.pdf",
        },
    ),
]


class BM25Retriever:
    def __init__(self, documents: list[Document]):
        self.documents = documents
        tokenized_documents = [
            document.text.lower().split()
            for document in documents
        ]
        self.bm25 = BM25Okapi(
            tokenized_documents
        )
    def search(
        self,
        query: str,
        top_k: int = 20,
    ) -> list[Document]:
        tokens = query.lower().split()
        scores = self.bm25.get_scores(tokens)
        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True,
        )[:top_k]
        return [
            self.documents[i]
            for i in ranked_indices
        ]

class DenseRetriever:
    def __init__(
        self,
        documents: list[Document],
        embedding_model,
    ):
        self.documents = documents
        self.embedding_model = embedding_model
        embeddings = embedding_model.encode(
            [document.text for document in documents],
            normalize_embeddings=True,
        )
        embeddings = np.asarray(
            embeddings,
            dtype="float32",
        )
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(
            dimension
        )
        self.index.add(embeddings)

    def search(
        self,
        query: str,
        top_k: int = 20,
    ) -> list[Document]:
        query_embedding = (
            self.embedding_model.encode(
                [query],
                normalize_embeddings=True,
            )
        )
        query_embedding = np.asarray(
            query_embedding,
            dtype="float32",
        )
        scores, indices = self.index.search(
            query_embedding,
            min(top_k, len(self.documents)),
        )
        return [
            self.documents[index]
            for index in indices[0]
            if index != -1
        ]


def reciprocal_rank_fusion(
    result_lists: list[list[Document]],
    k: int = 60,
) -> list[Document]:
    scores = {}
    documents = {}
    for results in result_lists:
        for rank, document in enumerate(
            results,
            start=1,
        ):
            doc_id = document.id
            scores[doc_id] = (
                scores.get(doc_id, 0)
                + 1 / (k + rank)
            )
            documents[doc_id] = document
    ranked_ids = sorted(
        scores,
        key=scores.get,
        reverse=True,
    )
    return [
        documents[doc_id]
        for doc_id in ranked_ids
    ]

# rag/reranker.py


class Reranker:
    def __init__(
        self,
        model_name: str,
    ):
        self.model = CrossEncoder(
            model_name
        )
    def rerank(
        self,
        query: str,
        documents: list[Document],
        top_k: int = 5,
    ) -> list[Document]:
        pairs = [
            [query, document.text]
            for document in documents
        ]
        scores = self.model.predict(pairs)
        ranked = sorted(
            zip(documents, scores),
            key=lambda x: x[1],
            reverse=True,
        )
        return [
            document
            for document, _ in ranked[:top_k]
        ]


class RAGRetriever:
    def __init__(
        self,
        dense_retriever: DenseRetriever,
        bm25_retriever: BM25Retriever,
        reranker: Reranker,
    ):
        self.dense_retriever = dense_retriever
        self.bm25_retriever = bm25_retriever
        self.reranker = reranker
    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[Document]:
        dense_results = (
            self.dense_retriever.search(
                query=query,
                top_k=20,
            )
        )
        sparse_results = (
            self.bm25_retriever.search(
                query=query,
                top_k=20,
            )
        )
        fused_results = reciprocal_rank_fusion(
            [
                dense_results,
                sparse_results,
            ]
        )
        reranked_results = self.reranker.rerank(
            query=query,
            documents=fused_results[:20],
            top_k=top_k,
        )
        return reranked_results

def retriever():
    embedding_model = SentenceTransformer(
        "BAAI/bge-small-en-v1.5"
    )
    dense_retriever = DenseRetriever(
        documents=documents,
        embedding_model=embedding_model,
    )
    bm25_retriever = BM25Retriever(
        documents=documents,
    )
    reranker = Reranker(
        model_name="cross-encoder/ms-marco-MiniLM-L-6-v2"
    )
    rag_retriever = RAGRetriever(
        dense_retriever=dense_retriever,
        bm25_retriever=bm25_retriever,
        reranker=reranker,
    )
    return rag_retriever
