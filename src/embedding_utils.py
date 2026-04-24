"""
Role-aware utilities for loading the embedding model and encoding texts.
"""

import json
import os
import threading

from dotenv import load_dotenv
from huggingface_hub import snapshot_download
from huggingface_hub.utils import enable_progress_bars
from sentence_transformers import SentenceTransformer

load_dotenv()
enable_progress_bars()

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETTINGS_PATH = os.path.join(PROJECT_ROOT, "config", "settings.json")

with open(SETTINGS_PATH, encoding="utf-8") as f:
    SETTINGS = json.load(f)

_model = None
_download_path = None
_MODEL_INIT_LOCK = threading.Lock()
_DOWNLOAD_LOCK = threading.Lock()


def _drop_none_values(values: dict | None) -> dict:
    return {key: value for key, value in (values or {}).items() if value is not None}


def get_embedding_settings() -> dict:
    return SETTINGS["embedding"]


def get_embedding_model_name() -> str:
    return get_embedding_settings()["model"]


def get_embedding_model_revision() -> str | None:
    return get_embedding_settings().get("revision")


def get_role_encode_kwargs(role: str) -> dict:
    role_key = f"{role}_encode_kwargs"
    return _drop_none_values(get_embedding_settings().get(role_key, {}))


def describe_embedding_protocol() -> dict:
    return {
        "model": get_embedding_model_name(),
        "revision": get_embedding_model_revision(),
        "query_encode_kwargs": get_role_encode_kwargs("query"),
        "document_encode_kwargs": get_role_encode_kwargs("document"),
    }


def get_embedding_model() -> SentenceTransformer:
    """Lazy-load SentenceTransformer with optional init kwargs from config."""
    global _model
    if _model is not None:
        return _model

    with _MODEL_INIT_LOCK:
        if _model is None:
            ensure_embedding_model_downloaded()
            embedding_settings = get_embedding_settings()
            init_kwargs = {}

            model_kwargs = _drop_none_values(embedding_settings.get("model_kwargs"))
            tokenizer_kwargs = _drop_none_values(embedding_settings.get("tokenizer_kwargs"))

            if model_kwargs:
                init_kwargs["model_kwargs"] = model_kwargs
            if tokenizer_kwargs:
                init_kwargs["tokenizer_kwargs"] = tokenizer_kwargs

            _model = SentenceTransformer(get_embedding_model_name(), **init_kwargs)

    return _model


def ensure_embedding_model_downloaded() -> str:
    """Ensures the embedding model is present in the local HF cache."""
    global _download_path
    if _download_path is not None:
        return _download_path

    with _DOWNLOAD_LOCK:
        if _download_path is None:
            model_name = get_embedding_model_name()
            revision = get_embedding_model_revision()
            print(f"Проверяю/скачиваю модель из Hugging Face Hub: {model_name}")
            _download_path = snapshot_download(repo_id=model_name, revision=revision)
            print(f"Локальный snapshot модели: {_download_path}")
    return _download_path


def encode_texts(texts: list[str], role: str, **overrides):
    """Encodes texts with role-specific kwargs from config."""
    encode_kwargs = {
        **get_role_encode_kwargs(role),
        **{key: value for key, value in overrides.items() if value is not None},
    }
    return get_embedding_model().encode(texts, **encode_kwargs)


def encode_queries(texts: list[str], **overrides):
    return encode_texts(texts, role="query", **overrides)


def encode_documents(texts: list[str], **overrides):
    return encode_texts(texts, role="document", **overrides)
