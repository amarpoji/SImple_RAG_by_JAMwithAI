# 📝 Build Your Local RAG System with LLMs

Welcome to the **Local LLM-based Retrieval-Augmented Generation (RAG) System**! This repository provides the full code to build a private, offline RAG system for managing and querying personal documents locally using a combination of OpenSearch, Sentence Transformers, and Large Language Models (LLMs). Perfect for anyone seeking a privacy-friendly solution to manage documents without relying on cloud services.

![Demo Chatbot](images/chatbot.png)

---

## 📑 Table of Contents

- [Key Features](#-key-features)
- [Quick Start](#-quick-start)
- [Project Structure](#-project-structure)
- [Architecture Documentation](#-architecture-documentation)
- [Visual Workflows](#-visual-workflows)
- [Standalone Notebooks](#-standalone-notebooks)
- [LLM Provider Guide](#-llm-provider-guide)
- [Blog Guide](#-blog-guide)

---

## 🌟 Key Features

- **Privacy-Friendly Document Search** — Search through personal documents without uploading them to the cloud.
- **Hybrid Search with OpenSearch** — Combines traditional BM25 keyword matching with semantic vector search for best retrieval quality.
- **Dual LLM Support** — Use either **Ollama** (fully offline) or **DeepSeek API** (cloud, faster & smarter) — switch with a single environment variable.
- **PDF with OCR Fallback** — Automatically extracts text from PDFs; falls back to OCR for scanned documents or images inside PDFs.
- **Streamlit UI** — Clean web interface with two pages: chatbot and document upload.
- **Multi-turn Chat Memory** — Maintains conversation history for contextual follow-up questions.

---

## 🚀 Quick Start

1. Clone the repo:
   ```bash
   git clone https://github.com/JAMwithAI/build_your_local_RAG_system.git
   cd build_your_local_RAG_system
   ```

2. Install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # or .venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```

3. Configure `src/constants.py` for embedding models, OpenSearch settings, and your LLM provider.

4. Start OpenSearch (local instance required).

5. Run the Streamlit app:
   ```bash
   streamlit run Welcome.py
   ```

---

## 📂 Project Structure

```
build_your_local_RAG_system/
├── Welcome.py                           # Streamlit entry point (landing page)
├── pages/
│   ├── 1_🤖_Chatbot.py                  # Chat interface with hybrid search + LLM
│   └── 2_📄_Upload_Documents.py         # PDF upload, OCR, and ingestion UI
├── src/
│   ├── chat.py                          # LLM provider routing (Ollama / DeepSeek)
│   ├── constants.py                     # Central configuration
│   ├── embeddings.py                    # SentenceTransformer embedding generation
│   ├── ingestion.py                     # Document chunking + OpenSearch indexing
│   ├── ocr.py                           # PDF text extraction with OCR fallback
│   ├── opensearch.py                    # Hybrid search (BM25 + k-NN) queries
│   └── index_config.json                # OpenSearch index mapping (dense vector + keyword)
├── notebooks/                           # Standalone Jupyter notebooks (see below)
├── presentation/                        # SVG workflow diagrams (see below)
├── images/                              # Screenshots and logo
├── RAG_ARCHITECTURE.md                  # Deep-dive architecture doc
├── LLM_CHANGE_LOG.md                    # Ollama → DeepSeek migration guide
├── requirements.txt
└── pyproject.toml
```

---

## 🏗️ Architecture Documentation

📄 **[RAG_ARCHITECTURE.md](RAG_ARCHITECTURE.md)** provides a detailed breakdown of the system's two core workflows:

1. **Document Ingestion Flow** — Upload → OCR → Chunk → Embed → Index in OpenSearch
2. **Retrieval & Chat Flow** — Query → Embed → Hybrid Search → Prompt Construction → LLM Generation

Includes Mermaid diagrams for both pipelines.

![Architecture Overview](presentation/architecture.html)

---

## 🎨 Visual Workflows

The `presentation/` directory contains SVG diagrams and HTML explainers that visualize every stage of the pipeline:

| File | Description |
|------|-------------|
| `ingestion_workflow.svg` | OpenSearch index creation, bulk indexing with asymmetric embedding prefix logic |
| `embeddings_workflow.svg` | Embedding pipeline — text chunks → SentenceTransformer → numpy vectors |
| `orc_workflow.svg` | PDF text extraction — loops pages, tries direct text, falls back to OCR |
| `rag_llm_pipeline_workflow.svg` | End-to-end RAG + LLM streaming pipeline with provider routing |
| `hybrid_search_explainer.html` | Interactive visual: BM25 keyword search vs. k-NN vector search side-by-side |
| `opensearch_library_analogy.html` | Visual analogy explaining how OpenSearch stores vectors + text together |
| `architecture.html` | Full-page styled architecture overview |

Open the `.html` files in any browser for a rich, dark-themed interactive experience. The `.svg` files render natively in GitHub and any Markdown viewer.

---

## 📓 Standalone Notebooks

The `notebooks/` directory contains Jupyter notebooks that walk through each component independently — no Streamlit needed:

| Notebook | Description |
|----------|-------------|
| `01_Prerequisites_and_Environment_Setup.ipynb` | Environment setup, dependency installation, OpenSearch connection |
| `02_OpenSearch_Index_and_Ingestion_standalone.ipynb` | Index creation, document chunking, embedding generation, bulk indexing |
| `03_Hybrid_Search_and_Retrieval.ipynb` | BM25 search, k-NN vector search, and combined hybrid scoring |

Each notebook stands alone and includes sample PDFs for testing (`attention is all you need.pdf`, `climate.pdf`, `ethical AI.pdf`).

---

## 🤖 LLM Provider Guide

📄 **[LLM_CHANGE_LOG.md](LLM_CHANGE_LOG.md)** documents the switch from **Ollama** (local) to **DeepSeek API** as the default LLM provider. It covers:

- **Why DeepSeek** — faster responses, much larger model (671B), lower latency
- **How to switch back to Ollama** — set `LLM_PROVIDER=ollama` in your environment
- **API key setup** — get a key from platform.deepseek.com and export `DEEPSEEK_API_KEY`
- **Model options** — `deepseek-chat` (V3, general) and `deepseek-reasoner` (R1, reasoning)

The system supports both providers simultaneously — the `LLM_PROVIDER` environment variable routes requests at runtime.

---

## 📘 Blog Guide

For a detailed walkthrough of the setup and code, check out the companion blog series:

[**Build a Local LLM-based RAG System for Your Personal Documents — Part 1**](https://jamwithai.substack.com/p/build-a-local-llm-based-rag-system)

[**Build a Local LLM-based RAG System for Your Personal Documents — Part 2: The Guide**](https://jamwithai.substack.com/p/build-a-local-llm-based-rag-system-628)

---

Enjoy your journey in building a private, AI-driven document management system! If you find this project useful, consider sharing it with others in the community. 🌟
