import os

EMBEDDING_MODEL_PATH = "sentence-transformers/all-mpnet-base-v2"  # OR Path of local eg. "embedding_model/" or the name of SentenceTransformer model eg. "sentence-transformers/all-mpnet-base-v2" from Hugging Face
ASSYMETRIC_EMBEDDING = False  # Flag for asymmetric embedding
EMBEDDING_DIMENSION = 768  # Embedding model settings
TEXT_CHUNK_SIZE = 300  # Maximum number of characters in each text chunk for

# ---------------------------------------------------------------------------
# LLM Configuration
# You can switch between providers by changing LLM_PROVIDER below.
# Supported values: "deepseek", "ollama"
# ---------------------------------------------------------------------------

# Which LLM provider to use: "deepseek" or "ollama"
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "deepseek")

# ---- DeepSeek (via OpenAI-compatible API) ----
# Get your API key from: https://platform.deepseek.com/api_keys
#DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "sk-695b151c591445ba939b8e2222c600d4")
DEEPSEEK_API_BASE = "https://api.deepseek.com"
DEEPSEEK_MODEL_NAME = "deepseek-chat"  # or "deepseek-reasoner" for reasoning

# ---- Ollama (fallback / local) ----
OLLAMA_MODEL_NAME = os.getenv("OLLAMA_MODEL_NAME", "llama3.2:1b")
OLLAMA_API_BASE = "http://localhost:11434"

####################################################################################################
# Dont change the following settings
####################################################################################################

# Logging
LOG_FILE_PATH = "logs/app.log"  # File path for the application log file
# OpenSearch settings
OPENSEARCH_HOST = "localhost"  # Hostname for the OpenSearch instance
OPENSEARCH_PORT = 9200  # Port number for OpenSearch
OPENSEARCH_INDEX = "documents"  # Index name for storing documents in OpenSearch
