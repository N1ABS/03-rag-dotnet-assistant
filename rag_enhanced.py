import chromadb
from openai import OpenAI
from dotenv import load_dotenv
from typing import List, Tuple

load_dotenv()

client = OpenAI()

chroma = chromadb.PersistentClient(path="./chroma_db")

collection = chroma.get_or_create_collection("dotnet_docs")

SYSTEM_PROMPT = """
You are a technical assistant.
Answer ONLY using the provided context.
If the answer is not in the context, say "I am struggling to answer this question".
"""

HYDE_PROMPT = """Generate a detailed technical answer to the following question about .NET or C#.
This answer will be used for semantic search, so include relevant technical terms and concepts.

Question: {question}

Answer:"""


def generate_hypothetical_document(question: str) -> str:
    """
    Generate a hypothetical answer using LLM for better semantic search (HyDE technique)
    """
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": HYDE_PROMPT.format(question=question)}
        ],
        max_tokens=150,
        temperature=0.7
    )
    return response.choices[0].message.content


def expand_query(question: str) -> List[str]:
    """
    Expand the original query with a hypothetical document
    """
    
    hypothetical_doc = generate_hypothetical_document(question)
    
    return [question, hypothetical_doc]


def retrieve_candidates(query_texts: List[str], n_results: int = 7) -> List[Tuple[str, str, float]]:
    """
    Retrieve candidate documents using multiple query embeddings
    
    Returns:
        List of (doc_id, document_text, initial_score) tuples
    """
    all_results = []
    seen_ids = set()
    
    for query_text in query_texts:
        query_embedding = client.embeddings.create(
            model="text-embedding-3-small",
            input=query_text
        ).data[0].embedding
        
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        
        for idx, doc_id in enumerate(results["ids"][0]):
            if doc_id not in seen_ids:
                seen_ids.add(doc_id)
                doc_text = results["documents"][0][idx]
                distance = results["distances"][0][idx] if "distances" in results else 0.0
                all_results.append((doc_id, doc_text, distance))
    
    return all_results


def rerank_documents(question: str, candidates: List[Tuple[str, str, float]], top_k: int = 3) -> List[Tuple[str, str, float]]:
    """
    Rerank candidate documents using LLM-based relevance scoring
    
    Returns:
        Top-k reranked documents with (doc_id, document_text, rerank_score)
    """
    if not candidates:
        return []
    
    if len(candidates) <= top_k:
        return candidates
    
    reranked = []
    
    for doc_id, doc_text, initial_score in candidates:
        relevance_prompt = f"""Rate how relevant this document is to answering the question on a scale of 0-10.
Only respond with a number.

Question: {question}

Document: {doc_text[:500]}...

Relevance Score (0-10):"""
        
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "user", "content": relevance_prompt}
                ],
                max_tokens=5,
                temperature=0
            )
            
            score_text = response.choices[0].message.content.strip()
            relevance_score = float(score_text)
        except:
            relevance_score = 5.0
        
        reranked.append((doc_id, doc_text, relevance_score))
    
    reranked.sort(key=lambda x: x[2], reverse=True)
    
    return reranked[:top_k]


def ask(question: str) -> str:
    """
    Enhanced RAG with query expansion and reranking
    """
    
    expanded_queries = expand_query(question)
    
    candidates = retrieve_candidates(expanded_queries, n_results=7)
    
    top_docs = rerank_documents(question, candidates, top_k=3)
    
    if not top_docs:
        context = ""
    else:
        context = "\n\n---\n\n".join([doc_text for _, doc_text, _ in top_docs])
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion:\n{question}"}
        ]
    )
    
    return response.choices[0].message.content


__all__ = ['ask', 'collection']
