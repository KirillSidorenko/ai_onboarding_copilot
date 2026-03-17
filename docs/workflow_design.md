# Workflow Design

## 1. Архитектура системы

```mermaid
flowchart TD
    subgraph Sources["Источники знаний"]
        GDocs["Google Docs<br/>FAQ, гайды, регламенты"]
        Kaiten["Kaiten<br/>чек-листы, карточки, onboard tasks"]
        Wiki["Yandex Wiki<br/>политики, SLA, процедуры"]
    end

    subgraph Ingestion["Offline ingestion pipeline"]
        Loaders["Loaders<br/>Google Docs API<br/>Kaiten API<br/>Yandex Wiki API"]
        Normalize["Нормализация<br/>{text, title, source_url, section}"]
        Chunking["Chunking by sections"]
        Embeddings["Embeddings<br/>sentence-transformers"]
        VectorDB["ChromaDB"]
    end

    subgraph Runtime["Online answer flow"]
        User["Пользователь<br/>новичок или тимлид"]
        UI["Streamlit UI"]
        Retrieval["Retrieval<br/>top-k chunks + scores"]
        Prompt["Prompt assembly<br/>context + guardrails"]
        LLM["DeepSeek V3"]
        Decision["Confidence check<br/>answer vs escalation"]
        Logger["CSV logger<br/>questions, sources, gaps"]
    end

    GDocs --> Loaders
    Kaiten --> Loaders
    Wiki --> Loaders
    Loaders --> Normalize --> Chunking --> Embeddings --> VectorDB

    User --> UI
    UI --> Retrieval
    VectorDB --> Retrieval
    Retrieval --> Prompt --> LLM --> Decision --> UI
    Decision --> Logger
    UI --> User
```

## 2. Поток ответа на вопрос

```mermaid
sequenceDiagram
    autonumber
    participant User as Пользователь
    participant UI as Streamlit UI
    participant R as Retrieval
    participant DB as ChromaDB
    participant C as Copilot Pipeline
    participant LLM as DeepSeek V3
    participant E as Escalation Logic
    participant Log as CSV Logger

    User->>UI: Задаёт вопрос
    UI->>R: query
    R->>DB: similarity search
    DB-->>R: top-k чанков + scores
    R-->>C: контекст и metadata
    C->>LLM: grounded prompt
    LLM-->>C: answer + sources + confidence
    C->>E: confidence check

    alt Контекст достаточный
        E-->>UI: Ответ с источниками
    else Контекст слабый или ответа нет
        E-->>UI: Эскалация к человеку
    end

    E->>Log: log question, answer, confidence, escalation
    UI-->>User: Финальный ответ
```

## 3. Что показывает диаграмма

- `Offline ingestion` отвечает за подготовку знаний и обновляется по расписанию или вручную.
- `Online answer flow` отвечает только за runtime-запрос: retrieval, grounded generation, confidence check и логирование пробелов.
- `Decision` отделяет полезный ответ по источникам от честной эскалации, чтобы не маскировать пробелы в KB.
