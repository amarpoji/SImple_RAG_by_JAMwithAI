# Jam with AI - Local RAG System Flow Architecture

This document provides a detailed explanation of the architecture and data flow within the **Simple RAG (Retrieval-Augmented Generation)** project. 

The project is built entirely for local deployment using **Streamlit** for the frontend, **OpenSearch** as the vector database, **SentenceTransformers** for document embeddings, and **Ollama**/**deepseek** for running the Large Language Model (LLaMA) locally.

---

## 1. High-Level Architecture Overview

The system is composed of two primary workflows:
1. **Document Ingestion Flow**: How uploaded files are processed, chunked, embedded, and stored in the vector database.
2. **Retrieval & Chat Flow**: How a user query is processed to find relevant context from the database and how the local LLM generates a response.

---

## 2. Document Ingestion Flow (`2_📄_Upload_Documents.py` & `src/ingestion.py`)

This flow handles taking a raw PDF document and preparing it for retrieval.

### Step-by-Step Breakdown:
1. **File Upload**: The user uploads PDF files via the Streamlit interface (`pages/2_📄_Upload_Documents.py`).
2. **Text Extraction & OCR**: 
   - Text is extracted from the PDF.
   - If the PDF contains images or scanned pages, the system leverages `src/ocr.py` to perform Optical Character Recognition (OCR) to extract the text.
3. **Chunking**: The extracted text is split into smaller, manageable chunks (defined by `TEXT_CHUNK_SIZE` in `src/constants.py`). This ensures that context fed into the LLM later does not exceed context window limits and is highly relevant.
4. **Vector Embedding**: 
   - The text chunks are passed to `src/embeddings.py`.
   - A local SentenceTransformer model (e.g., `all-mpnet-base-v2` defined in `constants.py`) converts these text chunks into dense mathematical vectors (embeddings of 768 dimensions).
5. **Indexing in OpenSearch**:
   - `src/ingestion.py` connects to the local OpenSearch instance.
   - It ensures the `documents` index exists (using configurations from `src/index_config.json`).
   - The text chunks, along with their corresponding vector embeddings and metadata (like document name), are bulk indexed into OpenSearch via `bulk_index_documents`.

---

## 3. Retrieval & Chat Flow (`1_🤖_Chatbot.py` & `src/chat.py`)

This flow is triggered when the user asks a question in the chatbot interface. It retrieves the stored knowledge and generates an answer.

### Step-by-Step Breakdown:
1. **User Query**: The user submits a question via the Streamlit chat interface (`pages/1_🤖_Chatbot.py`).
2. **Query Embedding**: 
   - The user's query text is sent to the embedding model (`src/embeddings.py`) to be converted into a vector of the exact same dimensions as the document chunks.
3. **Hybrid Search (`src/opensearch.py`)**:
   - The system queries OpenSearch using a **Hybrid Search** approach.
   - **Vector Search (k-NN)**: Finds documents whose embeddings are closest (most semantically similar) to the user's query vector.
   - **Text-based Search**: Finds documents that have exact keyword matches with the query text.
   - OpenSearch combines these scores and returns the top `k` most relevant chunks.
4. **Prompt Construction**:
   - The text from the retrieved chunks is concatenated to form a `context`.
   - `src/chat.py` uses `prompt_template()` to build a massive text prompt that includes:
     - The System Prompt (defining the assistant's behavior).
     - The retrieved **Context** (knowledge from the PDFs).
     - The **Conversation History** (to maintain multi-turn chat memory).
     - The **User's Query**.
5. **LLM Generation (`Ollama`)**:
   - The constructed prompt is sent to the local LLM via Ollama (e.g., `llama3.2:1b`).
   - The response is generated and streamed back to the user interface in real-time (`run_llama_streaming()`).

---

## 4. Key Configurations (`src/constants.py`)

The application's behavior is governed by a central configuration file. Some notable constants include:
- `EMBEDDING_MODEL_PATH`: Determines the SentenceTransformer model used for embedding.
- `OLLAMA_MODEL_NAME`: The local language model to use (default: `llama3.2:1b`).
- `OPENSEARCH_HOST` & `OPENSEARCH_PORT`: Connection details for the local vector database.
- `TEXT_CHUNK_SIZE`: Controls the granularity of the ingested text.

## 5. Summary Diagram

```mermaid
graph TD
    subgraph Ingestion
        A[User Uploads PDF] --> B[Text Extraction & OCR]
        B --> C[Text Chunking]
        C --> D[Generate Embeddings]
        D --> E[(OpenSearch Vector DB)]
    end

    subgraph Chat Retrieval
        F[User Asks Question] --> G[Embed Query]
        G --> H{Hybrid Search}
        H -->|Queries| E
        E -->|Returns Context| I[Construct Prompt with History]
        I --> J((Ollama Local LLM))
        J --> K[Stream Response to User]
    end
```
