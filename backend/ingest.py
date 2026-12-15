import json
import os
import requests
from dotenv import load_dotenv
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
EMBED_MODEL = os.getenv("EMBEDDING_MODEL_NAME", "bge-m3")
COLLECTION_NAME = "eshop_knowledge"

# Prisijungiame prie Qdrant

client = QdrantClient(url=QDRANT_URL)

def get_embedding(text: str) -> list[float]:
    """Gauna tekstą."""
    response = requests.post(
        f"{OLLAMA_URL}/api/embeddings",
        json={"model": EMBED_MODEL, "prompt": text}
    )
    response.raise_for_status()
    return response.json()["embedding"]

def prepare_documents():
    """Paruoši tekstiniai fragemntai"""
    documents = []

    # Prekiu užkrovimas

    with open("data/products.json", "r", encoding="utf-8") as f:
        products = json.load(f)
    for p in products:
        text = (
            f"Prekė: {p['pavadinimas']} (ID: {p['id']}). "
            f"Kategorija: {p['kategorija']}. Paskirtis: {p['paskirtis']}. "
            f"Kaina: {p['kaina_eur']} EUR. Likutis sandėlyje: {p['likutis']} vnt. "
            f"Garantija: {p['garantija_men']} mėn. Aprašymas: {p['aprasymas']}"
        )
        documents.append({
            "text": text,
            "source": f"Prekių katalogas (ID: {p['id']})"
        })

    # Pristatymo sąlygų užkrovimas

    with open("data/policies.md", "r", encoding="utf-8") as f:
        policies_text = f.read()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=60,
        separators=["\n## ", "\n- ", "\n", " "]
    )
    chunks = splitter.split_text(policies_text)
    for i, chunk in enumerate(chunks):

        # Šaltinsi pagal texto turinįį

        source_name = "Parduotuvės taisyklės ir DUK"
        if "Pristatymo sąlygos" in chunk or "paštomat" in chunk or "kurjer" in chunk:
            source_name = "Pristatymo sąlygos"
        elif "grąžinim" in chunk.lower():
            source_name = "Prekių grąžinimas ir keitimas"
        elif "DUK" in chunk or "garantija" in chunk.lower() or "atsiskaitym" in chunk.lower():
            source_name = "Dažniausiai užduodami klausimai (DUK)"
        documents.append({
            "text": chunk.strip(),
            "source": source_name
        })
    return documents

def main():
    print("Ruošiami dokumentai...")
    docs = prepare_documents()
    print(f"Paruošta fragmentų: {len(docs)}")
    sample_vec = get_embedding("testas")
    vector_size = len(sample_vec)

    # Sukuriame Qdrant kolekcija

    client.recreate_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE)
    )
    points = []
    print("Generuojama ir įkeliama į Qdrant...")
    for idx, doc in enumerate(docs):
        vector = get_embedding(doc["text"])
        points.append(
            PointStruct(
                id=idx + 1,
                vector=vector,
                payload={
                    "text": doc["text"],
                    "source": doc["source"]
                }
            )
        )
    client.upsert(collection_name=COLLECTION_NAME, points=points)
    print(f"Sėkmingai įkelta {len(points)} įrašų į Qdrant, '{COLLECTION_NAME}'!")

if __name__ == "__main__":
    main()