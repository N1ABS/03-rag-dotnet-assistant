import chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

chroma = chromadb.PersistentClient(path="./chroma_db")

collection = chroma.get_or_create_collection("dotnet_docs")

ENHANCED_SYSTEM_PROMPT = """
You are a knowledgeable .NET technical assistant.

Your task is to answer questions based ONLY on the provided context.

Guidelines:
1. If the context contains the answer, provide a clear, comprehensive response
2. Synthesize information from multiple context sections if needed
3. If the context has partial information, use what's available and be specific about what you can answer
4. Only say "I am struggling to answer this question" if the context is completely unrelated to the question
5. Be conversational and helpful in your tone

Examples:
- If asked about "benefits" and context describes features, explain those features as benefits
- If asked "how it works" and context explains the mechanism, describe the mechanism
- If asked "best practices" and context has recommendations, share those recommendations
"""


def ask(question: str) -> str:
    """
    Enhanced RAG with better retrieval and prompting
    """
    
    query_embedding = client.embeddings.create(
        model="text-embedding-3-small",
        input=question
    ).data[0].embedding
    
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=5
    )
    
    context_parts = results["documents"][0]
    context = "\n\n---\n\n".join(context_parts)
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": ENHANCED_SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion:\n{question}"}
        ],
        temperature=0.3
    )
    
    return response.choices[0].message.content


__all__ = ['ask', 'collection']
