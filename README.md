## SEC Filings RAG Analyst
A small example project that builds a retrieval-augmented generation (RAG) system for analysing SEC filings of the Magnificent Seven stocks.
The system downloads company 10-K filings, breaks them into smaller sections (aka chunks), converts the text into embeddings, and allows users to ask questions about the filings using a language model.
The goal was to better understand how modern document-retrieval pipelines work in practice.

# Project Overview
The pipeline follows four main steps:
1. Download company filings for Mag. 7 stocks from the SEC EDGAR database.
2. Split filings into manageable text chunks.
3. Generate embeddings and store them in a vector database.
4. Retrieve relevant sections and generate answers using an LLM.

# Project Structure
sec_rag_analyst/

downloaded_filings.py
Downloads the latest 10-K filings for selected tickers from the SEC.

chunk_docs.py
Splits the filings into smaller text chunks.

embeddings.py
Creates embeddings using SentenceTransformers and stores them in ChromaDB.

query_rag.py
Embeds the user query, retrieves the most relevant chunks, and generates an answer.

data/
raw_filings/
processed_chunks/

# Technologies Used
Python
SentenceTransformers
ChromaDB
OpenAI API
SEC EDGAR API

# How It Works
When a question is asked:
The question is converted into an embedding.
The vector database searches for the most similar filing chunks.
The retrieved chunks are added to the prompt.
The language model generates an answer based on that context.
This allows the model to respond using the actual filing text rather than relying on its training data.

# Example Query
What risks does Nvidia mention regarding supply chain disruption?
The system retrieves relevant sections from the Nvidia 10-K and generates a response grounded in those excerpts.

# Purpose
This project was built to explore how RAG can be applied to financial documents and company filings.