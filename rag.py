import chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

chroma = chromadb.PersistentClient(path="./chroma_db")

collection = chroma.get_or_create_collection("dotnet_docs")

SYSTEM_PROMPT = """
You are a technical assistant.
Answer ONLY using the provided context.
If the answer is not in the context, say "I am struggling to answer this question".
"""

def ask(question: str) -> str:
    query_embedding = client.embeddings.create(
        model="text-embedding-3-small",
        input=question
    ).data[0].embedding

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=3
    )

    context = "\n\n".join(results["documents"][0])

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Context:\n{context}\n\nQuestion:\n{question}"}
        ]
    )

    return response.choices[0].message.content
