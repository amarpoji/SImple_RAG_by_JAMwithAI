import logging
from typing import Dict, Generator, Iterable, List, Optional

import streamlit as st

from src.constants import (
    ASSYMETRIC_EMBEDDING,
    DEEPSEEK_API_BASE,
    DEEPSEEK_API_KEY,
    DEEPSEEK_MODEL_NAME,
    LLM_PROVIDER,
    OLLAMA_API_BASE,
    OLLAMA_MODEL_NAME,
)
from src.embeddings import get_embedding_model
from src.opensearch import hybrid_search
from src.utils import setup_logging

# Initialize logger
setup_logging()
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Provider boilerplate — each provider implements this interface:
#   chat_stream(model: str, messages: list, temperature: float) -> iterable
# ---------------------------------------------------------------------------


def _get_deepseek_client():
    """Lazy-import & return an OpenAI client pointed at DeepSeek's API."""
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError(
            "The `openai` package is required for DeepSeek. "
            "Run: pip install openai"
        )
    if not DEEPSEEK_API_KEY:
        raise ValueError(
            "DEEPSEEK_API_KEY is not set. "
            "Get your key from https://platform.deepseek.com/api_keys "
            "and set it as an environment variable or in constants.py"
        )
    return OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_API_BASE)


def _deepseek_stream(
    model: str, messages: List[Dict[str, str]], temperature: float
) -> Generator[str, None, None]:
    """Stream a response from DeepSeek's API, yielding content tokens."""
    client = _get_deepseek_client()
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        stream=True,
    )
    for chunk in response:
        delta = chunk.choices[0].delta if chunk.choices else None
        if delta and delta.content:
            yield delta.content


def _ollama_stream(
    model: str, messages: List[Dict[str, str]], temperature: float
) -> Generator[str, None, None]:
    """Stream a response from a local Ollama instance, yielding content tokens."""
    try:
        import ollama
    except ImportError:
        raise ImportError(
            "The `ollama` package is required for the Ollama provider. "
            "Run: pip install ollama"
        )

    response = ollama.chat(
        model=model,
        messages=messages,
        stream=True,
        options={"temperature": temperature},
    )
    for chunk in response:
        if isinstance(chunk, dict) and "message" in chunk:
            content = chunk["message"].get("content", "")
            if content:
                yield content


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def run_llm_streaming(
    prompt: str, temperature: float
) -> Optional[Iterable[str]]:
    """
    Route a prompt to the configured LLM provider and return a token
    generator.  Each yielded item is a plain string of response content.

    Args:
        prompt (str): The full prompt to send to the model.
        temperature (float): The response generation temperature.

    Returns:
        Optional[Iterable[str]]: Generator yielding text tokens, or None on error.
    """
    provider = LLM_PROVIDER.lower()

    if provider == "deepseek":
        logger.info(f"Using DeepSeek provider (model: {DEEPSEEK_MODEL_NAME})")
        try:
            return _deepseek_stream(
                model=DEEPSEEK_MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
        except Exception as e:
            logger.error(f"DeepSeek streaming error: {e}")
            return None

    elif provider == "ollama":
        logger.info(f"Using Ollama provider (model: {OLLAMA_MODEL_NAME})")
        try:
            _ensure_ollama_model()
            return _ollama_stream(
                model=OLLAMA_MODEL_NAME,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
            )
        except Exception as e:
            logger.error(f"Ollama streaming error: {e}")
            return None

    else:
        logger.error(f"Unknown LLM_PROVIDER: {LLM_PROVIDER}")
        return None


def prompt_template(query: str, context: str, history: List[Dict[str, str]]) -> str:
    """
    Builds the prompt with context, conversation history, and user query.

    Args:
        query (str): The user's query.
        context (str): Context text gathered from hybrid search.
        history (List[Dict[str, str]]): Conversation history to include in the prompt.

    Returns:
        str: Constructed prompt for LLM model.
    """
    prompt = "You are a knowledgeable chatbot assistant. "
    if context:
        prompt += (
            "Use the following context to answer the question.\nContext:\n"
            + context
            + "\n"
        )
    else:
        prompt += "Answer questions to the best of your knowledge.\n"

    if history:
        prompt += "Conversation History:\n"
        for msg in history:
            role = "User" if msg["role"] == "user" else "Assistant"
            content = msg["content"]
            prompt += f"{role}: {content}\n"
        prompt += "\n"

    prompt += f"User: {query}\nAssistant:"
    logger.info("Prompt constructed with context and conversation history.")
    return prompt


def generate_response_streaming(
    query: str,
    use_hybrid_search: bool,
    num_results: int,
    temperature: float,
    chat_history: Optional[List[Dict[str, str]]] = None,
) -> Optional[Iterable[str]]:
    """
    Generates a chatbot response by performing hybrid search and
    incorporating conversation history.  Routes to the configured LLM
    provider (DeepSeek, Ollama, etc.).

    Args:
        query (str): The user's query.
        use_hybrid_search (bool): Whether to use hybrid search for context.
        num_results (int): The number of search results to include in the context.
        temperature (float): The temperature for the response generation.
        chat_history (Optional[List[Dict[str, str]]]): List of chat history messages.

    Returns:
        Optional[Iterable[str]]: A generator yielding response chunks as strings,
                                 or None if an error occurs.
    """
    chat_history = chat_history or []
    max_history_messages = 10
    history = chat_history[-max_history_messages:]
    context = ""

    # Include hybrid search results if enabled
    if use_hybrid_search:
        logger.info("Performing hybrid search.")
        if ASSYMETRIC_EMBEDDING:
            prefixed_query = f"passage: {query}"
        else:
            prefixed_query = f"{query}"
        embedding_model = get_embedding_model()
        query_embedding = embedding_model.encode(
            prefixed_query
        ).tolist()  # Convert tensor to list of floats
        search_results = hybrid_search(query, query_embedding, top_k=num_results)
        logger.info("Hybrid search completed.")

        # Collect text from search results
        for i, result in enumerate(search_results):
            context += f"Document {i}:\n{result['_source']['text']}\n\n"

    # Generate prompt using the prompt_template function
    prompt = prompt_template(query, context, history)

    return run_llm_streaming(prompt, temperature)


# ---------------------------------------------------------------------------
# Ollama-specific helpers
# ---------------------------------------------------------------------------


def _ensure_ollama_model() -> bool:
    """
    Ensure the Ollama model is pulled locally.  Called automatically when
    the Ollama provider is selected.

    Returns:
        bool: True if the model is available.
    """
    try:
        import ollama

        available = ollama.list()
        if OLLAMA_MODEL_NAME not in available:
            logger.info(f"Model {OLLAMA_MODEL_NAME} not found locally. Pulling...")
            ollama.pull(OLLAMA_MODEL_NAME)
            logger.info(f"Model {OLLAMA_MODEL_NAME} pulled successfully.")
        else:
            logger.info(f"Model {OLLAMA_MODEL_NAME} already available.")
        return True
    except Exception as e:
        logger.error(f"Failed to ensure Ollama model: {e}")
        return False
