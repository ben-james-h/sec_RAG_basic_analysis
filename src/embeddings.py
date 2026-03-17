import os
from sentence_transformers import SentenceTransformer
import chromadb

model = SentenceTransformer('all-mpnet-base-v2')

chunk_folder = "/Users/macbook/Projects/sec_rag_analyst/data/processed_chunks"

client = chromadb.PersistentClient(
    path="/Users/macbook/Projects/sec_rag_analyst/vector_store"
)

collection = client.get_or_create_collection("filings")

for file in os.listdir(chunk_folder):

    path = os.path.join(chunk_folder, file)

    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    embedding = model.encode(text, normalize_embeddings=True)

    company = file.split("_")[0]

    collection.add(
        documents=[text],
        embeddings=[embedding.tolist()],
        ids=[file],
        metadatas=[{"company": company}]
    )
print("Total documents in collection:", collection.count())

print("Embeddings stored")