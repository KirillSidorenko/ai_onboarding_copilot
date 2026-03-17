"""
Ingestion pipeline: загружает данные из всех источников, создаёт embeddings и сохраняет в ChromaDB.
"""

import json
import os
import sys
import uuid
from typing import Callable

import chromadb
from chromadb.errors import NotFoundError

# Добавляем корень проекта в path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from sources.google_docs_loader import load_google_docs
from sources.kaiten_loader import load_kaiten
from sources.yandex_wiki_loader import load_yandex_wiki
from src.embedding_utils import (
    describe_embedding_protocol,
    encode_documents,
    get_embedding_model_name,
)

CHROMA_DB_PATH = os.path.join(PROJECT_ROOT, "chroma_db")
COLLECTION_NAME = "onboarding_kb"
ProgressCallback = Callable[[int, str, str], object]


def _emit_progress(
    progress_callback: ProgressCallback | None,
    percent: int,
    phase: str,
    details: str,
) -> None:
    if progress_callback is not None:
        progress_callback(percent, phase, details)


def load_all_sources(progress_callback: ProgressCallback | None = None) -> list[dict]:
    """Загружает данные из всех включённых источников."""
    all_chunks = []

    _emit_progress(progress_callback, 8, "Подготовка источников", "Проверяю подключенные источники знаний.")

    print("=== Загрузка из Google Docs ===")
    _emit_progress(progress_callback, 12, "Google Docs", "Читаю документы Google Docs и папки Google Drive.")
    google_chunks = load_google_docs()
    all_chunks.extend(google_chunks)
    _emit_progress(progress_callback, 28, "Google Docs", f"Из Google Docs загружено {len(google_chunks)} чанков.")

    print("\n=== Загрузка из Kaiten ===")
    _emit_progress(progress_callback, 32, "Kaiten", "Загружаю карточки из Kaiten.")
    kaiten_chunks = load_kaiten()
    all_chunks.extend(kaiten_chunks)
    _emit_progress(progress_callback, 48, "Kaiten", f"Из Kaiten загружено {len(kaiten_chunks)} чанков.")

    print("\n=== Загрузка из Yandex Wiki ===")
    _emit_progress(progress_callback, 52, "Yandex Wiki", "Собираю статьи и разделы из Yandex Wiki.")
    wiki_chunks = load_yandex_wiki()
    all_chunks.extend(wiki_chunks)
    _emit_progress(
        progress_callback,
        65,
        "Источники загружены",
        f"Собрано {len(all_chunks)} чанков из всех источников.",
    )

    print(f"\n=== Итого: {len(all_chunks)} чанков из всех источников ===")
    return all_chunks


def create_embeddings_and_store(
    chunks: list[dict],
    force_recreate: bool = False,
    progress_callback: ProgressCallback | None = None,
):
    """
    Создаёт embeddings для чанков и сохраняет в ChromaDB.
    """
    if not chunks:
        print("Нет данных для индексирования.")
        _emit_progress(progress_callback, 100, "Готово", "Нет данных для индексирования.")
        return

    # Инициализируем embedding model
    embedding_model = get_embedding_model_name()
    protocol = describe_embedding_protocol()
    print(f"\nЗагружаю embedding model ({embedding_model})...")
    if protocol["document_encode_kwargs"]:
        print(f"Document encode kwargs: {protocol['document_encode_kwargs']}")

    # Инициализируем ChromaDB
    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    collection_metadata = {
        "hnsw:space": "cosine",
        "embedding_model": embedding_model,
        "query_encode_kwargs": json.dumps(protocol["query_encode_kwargs"], ensure_ascii=False),
        "document_encode_kwargs": json.dumps(protocol["document_encode_kwargs"], ensure_ascii=False),
    }
    temp_collection_name = f"{COLLECTION_NAME}__build__{uuid.uuid4().hex[:8]}"
    backup_collection_name = f"{COLLECTION_NAME}__backup__{uuid.uuid4().hex[:8]}"

    try:
        client.delete_collection(temp_collection_name)
    except NotFoundError:
        pass

    collection = client.get_or_create_collection(
        name=temp_collection_name,
        metadata=collection_metadata,
    )

    # Подготавливаем данные
    texts = [chunk["text"] for chunk in chunks]
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    metadatas = [
        {
            "source_platform": chunk["source_platform"],
            "source_url": chunk["source_url"],
            "title": chunk["title"],
            "section": chunk["section"],
        }
        for chunk in chunks
    ]

    # Создаём embeddings
    print(f"Создаю embeddings для {len(texts)} чанков...")
    _emit_progress(
        progress_callback,
        72,
        "Эмбеддинги",
        f"Создаю embeddings для {len(texts)} чанков.",
    )
    embeddings = encode_documents(texts, show_progress_bar=True).tolist()

    # Сохраняем во временную коллекцию ChromaDB
    print("Сохраняю во временную коллекцию ChromaDB...")
    _emit_progress(
        progress_callback,
        86,
        "ChromaDB",
        f"Сохраняю {len(chunks)} чанков во временную коллекцию ChromaDB.",
    )
    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    active_collection = None
    active_exists = False
    try:
        active_collection = client.get_collection(name=COLLECTION_NAME)
        active_exists = True
    except NotFoundError:
        active_collection = None

    try:
        if active_exists and active_collection is not None:
            active_collection.modify(name=backup_collection_name)

        _emit_progress(
            progress_callback,
            96,
            "Переключение active KB",
            "Переключаю новую коллекцию в active и очищаю резервную копию.",
        )
        collection.modify(name=COLLECTION_NAME)

        if active_exists:
            try:
                client.delete_collection(backup_collection_name)
            except NotFoundError:
                pass
    except Exception:
        try:
            collection.modify(name=temp_collection_name)
        except Exception:
            pass

        if active_exists:
            try:
                backup_collection = client.get_collection(name=backup_collection_name)
                backup_collection.modify(name=COLLECTION_NAME)
            except Exception:
                pass
        raise
    finally:
        try:
            client.delete_collection(temp_collection_name)
        except NotFoundError:
            pass

    from src.retrieval import reset_collection_cache

    reset_collection_cache()
    current_collection = client.get_collection(name=COLLECTION_NAME)
    print(f"✓ Сохранено {len(chunks)} чанков в ChromaDB ({CHROMA_DB_PATH})")
    print(f"  Коллекция: {COLLECTION_NAME}")
    print(f"  Размер коллекции: {current_collection.count()}")
    _emit_progress(
        progress_callback,
        100,
        "Готово",
        f"Обновление завершено. В active KB теперь {current_collection.count()} чанков.",
    )


def run_ingest(
    force_recreate: bool = True,
    progress_callback: ProgressCallback | None = None,
):
    """Полный цикл ingestion: загрузка → embeddings → ChromaDB."""
    print("=" * 60)
    print("AI Onboarding Copilot — Ingestion Pipeline")
    print("=" * 60)

    chunks = load_all_sources(progress_callback=progress_callback)
    create_embeddings_and_store(
        chunks,
        force_recreate=force_recreate,
        progress_callback=progress_callback,
    )

    print("\n" + "=" * 60)
    print("Ingestion завершён.")
    print("=" * 60)


if __name__ == "__main__":
    run_ingest(force_recreate=True)
