import os
import re
import chromadb
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()

chroma = chromadb.PersistentClient(path="./chroma_db")

collection = chroma.get_or_create_collection(
    name="dotnet_docs"
)

SECTION_PATTERN = re.compile(r"^##\s+(.*)", re.MULTILINE)

def split_markdown_sections(text):
    matches = list(SECTION_PATTERN.finditer(text))
    sections = []

    for i, match in enumerate(matches):
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)

        title = match.group(1).strip()
        content = text[start:end].strip()

        if content:
            sections.append((title, content))

    return sections


for file in os.listdir("dataset"):
    with open(f"dataset/{file}", encoding="utf-8") as f:
        text = f.read()

    doc_title = text.splitlines()[0].replace("#", "").strip()

    sections = split_markdown_sections(text)

    for idx, (section_title, section_text) in enumerate(sections):
        chunk_text = f"""
Document: {doc_title}
Section: {section_title}

{section_text}
""".strip()

        embedding = client.embeddings.create(
            model="text-embedding-3-small",
            input=chunk_text
        ).data[0].embedding

        collection.add(
            ids=[f"{file}_{idx}"],
            documents=[chunk_text],
            embeddings=[embedding],
            metadatas=[{
                "source": file,
                "section": section_title
            }]
        )

print("Semantic chunking completed")
