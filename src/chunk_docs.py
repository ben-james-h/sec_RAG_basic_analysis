import os 
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter
from bs4 import BeautifulSoup

input_folder = "/Users/macbook/Projects/sec_rag_analyst/data/raw_filings"
output_folder = "/Users/macbook/Projects/sec_rag_analyst/data/processed_chunks"

os.makedirs(output_folder, exist_ok=True)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

documents = []

for file in os.listdir(input_folder):

    path = os.path.join(input_folder, file)

    with open(path, "r", encoding="utf-8") as f:
        html = f.read()
        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text(separator=" ")
        text = re.sub(r"\s+", " ", text)
        text = text.strip()

    chunks = splitter.split_text(text)

    for i, chunk in enumerate(chunks):

        chunk_file = f"{file}_chunk_{i}.txt"

        with open(os.path.join(output_folder, chunk_file), "w") as out:
            out.write(chunk)

print("Chunking complete")