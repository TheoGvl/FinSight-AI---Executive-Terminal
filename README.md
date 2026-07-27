# FinSight AI - Executive Terminal

FinSight AI is a Domain-Specific Retrieval-Augmented Generation (RAG) desktop application designed exclusively for financial analysis. Built with Python, Flet, and LangChain, it acts as a secure, localized financial assistant that answers queries strictly based on ingested financial documents (such as quarterly earnings reports, SEC filings, and economic summaries).

## Features
* **Executive Terminal UI:** A professional, Bloomberg-inspired dark mode interface built with Flet.
* **Domain-Specific Guardrails:** The system is engineered to act as a strict financial analyst. It actively rejects non-financial queries and bases its reasoning entirely on the uploaded context.
* **Local Vector Database:** Uses Meta's **FAISS** to store document embeddings locally and securely in-memory.
* **Optimized Ingestion:** Configured with large chunk sizing (5000 characters) to handle dense financial reports efficiently.
* **Google Gemini AI:** Powered by `gemini-2.0-flash` for high-speed reasoning and `gemini-embedding-001` for accurate retrieval.

## Prerequisites
* Python 3.13 or higher
* A Google Gemini API Key (Available for free via [Google AI Studio](https://aistudio.google.com/))

## Installation

1. Clone or download this repository to your local machine.
2. Install the required dependencies via pip:
   ```
   python -m pip install flet langchain langchain-classic langchain-core langchain-text-splitters langchain-google-genai langchain-community faiss-cpu pypdf
   ```
## Usage
Launch the application from your terminal:
```
python main.py
```
## Important Notes & Rate Limits (Error 429)
Because financial documents are typically large, users on the Google Gemini Free Tier may encounter a 429 RESOURCE_EXHAUSTED error.
Embedding Limits: The Free Tier restricts embedding requests to 100 per minute. If you upload a massive document (e.g., 50+ pages), it may trigger this limit. Test with smaller documents (1-5 pages) or enable a Pay-As-You-Go billing account in Google Cloud to lift this restriction.
EU Regional Restrictions: Users running this application from the European Union may face a limit: 0 restriction on the gemini-2.0-flash free tier. To bypass this, either use a VPN connected to a US server when generating your API key/running the app, or attach a billing profile to your Google AI Studio account.
