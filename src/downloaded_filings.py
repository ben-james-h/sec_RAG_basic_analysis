import requests
import os

# Companies (tickers, for mag seven stocks)
tickers = ["NVDA", "MSFT","AAPL","TSLA","META","AMZN","GOOG"]

headers = {
    "User-Agent": "research-project ben-hilton@live.co.uk"
}

# Where files will be saved
save_path = "/Users/macbook/Projects/sec_rag_analyst/data/raw_filings"

os.makedirs(save_path, exist_ok=True)

def get_cik_from_ticker(ticker):

    url = "https://www.sec.gov/files/company_tickers.json"

    data = requests.get(url, headers=headers).json()

    for company in data.values():

        if company["ticker"] == ticker:

            cik = str(company["cik_str"]).zfill(10)

            return cik

    return None


def get_latest_10k_url(cik):

    url = f"https://data.sec.gov/submissions/CIK{cik}.json"

    data = requests.get(url, headers=headers).json()

    filings = data["filings"]["recent"]

    for i, form in enumerate(filings["form"]):

        if form == "10-K":

            accession = filings["accessionNumber"][i].replace("-", "")
            primary_doc = filings["primaryDocument"][i]

            filing_url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession}/{primary_doc}"

            return filing_url

    return None

def download_file(url, filename):

    print(f"Downloading {filename}...")

    response = requests.get(url, headers=headers)

    if response.status_code == 200:

        filepath = os.path.join(save_path, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(response.text)

        print(f"Saved to {filepath}")

    else:
        print(f"Failed to download {filename}")

# Loop through tickers and download filings
for ticker in tickers:

    cik = get_cik_from_ticker(ticker)

    filing_url = get_latest_10k_url(cik)

    if filing_url:

        filename = f"{ticker.lower()}_10k.html"

        download_file(filing_url, filename)

    else:

        print(f"Could not find 10-K for {ticker}")

print("All downloads complete.")