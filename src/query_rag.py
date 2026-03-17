import chromadb
from sentence_transformers import SentenceTransformer
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

TICKER_MAP = {
    "nvidia": ["nvda", "nvidia"],
    "microsoft": ["msft", "microsoft"],
    "apple": ["aapl", "apple"],
    "amazon": ["amzn", "amazon"],
    "google": ["googl", "goog", "alphabet", "google"],
    "meta": ["meta", "facebook"],
    "tesla": ["tsla", "tesla"]
}

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Connect to ChromaDB
client = chromadb.PersistentClient(
    path="/Users/macbook/Projects/sec_rag_analyst/vector_store"
)

collection = client.get_collection("filings")

# OpenAI client (used for the final answer generation)
openai_client = OpenAI()

def query_rag(question, company, top_k=10):

    print(f"\nQuestion being queried is: {question}\n")
    print(f"Company filter: {company}\n")

    company_key = company.lower()

    if company_key in TICKER_MAP:
        company_filters = [c.lower() for c in TICKER_MAP[company_key]]
    else:
        company_filters = [company, company.lower(), company.upper()]

    print(f"Expanded company filter: {company_filters}\n")

    q = question.lower()
    if "risk" in q:
        context_hint = "SEC 10-K Item 1A Risk Factors, business risks, uncertainties"
    elif "revenue" in q or "sales" in q:
        context_hint = "SEC 10-K revenue, segments, sales performance, financial results"
    elif "strategy" in q or "plan" in q or "growth" in q:
        context_hint = "SEC 10-K strategy, growth plans, outlook, future investments"
    elif "business" in q or "what does" in q:
        context_hint = "SEC 10-K Item 1 Business, company operations, products and services"
    else:
        context_hint = "SEC 10-K business, financials, risks, strategy"
    # Make embeddings more aligned with SEC filing language
    enhanced_query = f"""
    {context_hint}:
    {question}
    """

    query_embedding = model.encode(enhanced_query, normalize_embeddings=True)

    # Search vector database
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=top_k,
        where={"company": {"$in": company_filters}}
    )

    # Retrieve relevant chunks and IDs
    retrieved_ids = results.get("ids", [[]])[0]
    retrieved_docs = results.get("documents", [[]])[0]

    print("\n--- RETRIEVED DOCUMENTS ---\n")

    if not retrieved_docs:
        print("No documents retrieved! Check ingestion or filters.\n")
        return

    context = ""

    for i, doc in enumerate(retrieved_docs):

        source = retrieved_ids[i]
        print(f"[{i}] {doc[:300]}\n")  # preview chunk
        print("----")

        context += f"Source: {source}\n{doc}\n\n"

    # Construct prompt
    prompt = f"""
You are a hedge fund analyst reviewing SEC filings.

Your task:
- Identify key insights relevant to the question
- Focus on risks, strategy, and forward-looking statements
- Be concise and analytical

Rules:
- Use ONLY the provided context
- If partial information exists, provide the best possible answer
- Cite sources like (Source: X)
- Only say "The filings do not provide enough information" if absolutely nothing relevant exists

Context:
{context}

Question:
{question}

Answer:
"""
    # Send to LLM
    response = openai_client.chat.completions.create(
        model="gpt-4.1",
        messages=[
            {"role": "system", "content": "You are a financial analyst. "
            "Answer questions using ONLY the provided SEC filing context. If the answer is not in the context, "
            "say you do not know."},
            {"role": "user", "content": prompt}])

    answer = response.choices[0].message.content

    print("Answer:\n")
    print(answer)

while True:
    question = input("\n Ask a question about the filings (or type 'exit'): ")
    if question.lower() == 'exit':
        break
    company = input("Enter company (e.g. nvidia/microsoft): ")

    query_rag(question, company)