# Private Local RAG Assistant

A 100% offline Retrieval-Augmented Generation (RAG) web application built with **Streamlit**, **ChromaDB**, and **Ollama**. Upload private PDF documents, index them locally into a vector database, and ask questions in natural language with verifiable page-level citations.

## Problem Solved
Organizations frequently need to query internal handbooks, contracts, or technical manuals using AI, but cannot upload confidential documents to third-party cloud APIs due to privacy and compliance policies. This assistant runs entirely on local hardware with zero external data transmission and zero API costs.

## Tech Stack
* **Language:** Python 3.11+
* **Web UI:** Streamlit
* **Local LLM & Embeddings:** Ollama (`qwen2.5:14b` for generation, `nomic-embed-text` for embeddings)
* **Vector Database:** ChromaDB (in-memory semantic search)
* **PDF Parsing:** PyMuPDF (`fitz`)

## Interface Preview
![Private Local RAG Assistant UI](assets/rag_preview.png)

## Project Structure
```text
local-rag-assistant/
├── assets/
│   └── rag_preview.png
├── sample_docs/
│   └── nexuscorp_handbook.pdf
├── app.py
├── generate_sample_docs.py
├── requirements.txt
└── README.md
```

## Quick Start

1. **Install Ollama and pull the required models:**
   ```bash
   ollama pull qwen2.5:14b
   ollama pull nomic-embed-text
   ```

2. **Clone the repository and install dependencies:**
   ```bash
   git clone [https://github.com/n-dev23/local-rag-assistant.git](https://github.com/n-dev23/local-rag-assistant.git)
   cd local-rag-assistant
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Generate the sample PDF (optional) and launch the web app:**
   ```bash
   python generate_sample_docs.py
   streamlit run app.py
   ```