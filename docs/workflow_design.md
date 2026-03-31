# Workflow Design

## 1. Архитектура системы

```mermaid
flowchart TD
    subgraph Sources["Источники"]
        GDocs["Google Docs / Drive"]
        Kaiten["Kaiten"]
        Wiki["Yandex Wiki"]
    end

    subgraph Control["Контур управления KB"]
        Admin["Admin UI"]
        Registry["source registry<br/>active + draft"]
        Refresh["refresh service<br/>queue + scheduler"]
        State["kb_refresh.json"]
    end

    subgraph Build["Сборка active KB"]
        Loaders["loaders"]
        Embed["embeddings"]
        Chroma["Chroma active collection"]
    end

    subgraph Runtime["Пользовательский runtime"]
        Chat["Chat UI"]
        Retrieval["retrieval + ranking"]
        Prompt["prompt assembly"]
        LLM["DeepSeek"]
        Decision["confidence + escalation"]
        Log["query_log.csv"]
    end

    Sources --> Loaders --> Embed --> Chroma
    Admin --> Registry
    Admin --> Refresh
    Refresh --> State
    Registry --> Loaders
    Chat --> Retrieval --> Prompt --> LLM --> Decision --> Chat
    Chroma --> Retrieval
    Decision --> Log
```

## 2. Поток ответа на вопрос

```mermaid
sequenceDiagram
    autonumber
    participant User as Пользователь
    participant Chat as Chat UI
    participant Ret as Retrieval
    participant DB as ChromaDB
    participant Copilot as Copilot
    participant LLM as DeepSeek
    participant Esc as Escalation
    participant Log as Query log

    User->>Chat: задаёт вопрос
    Chat->>Ret: query
    Ret->>DB: similarity search
    DB-->>Ret: candidate chunks
    Ret-->>Copilot: ranked context
    Copilot->>LLM: grounded prompt
    LLM-->>Copilot: answer + suggested sources
    Copilot->>Esc: confidence check

    alt есть уверенный grounded answer
        Esc-->>Chat: answer + citations
    else контекста недостаточно
        Esc-->>Chat: escalation message
    end

    Esc->>Log: timestamp, confidence, sources, escalation
```

## 3. Поток публикации знаний

```mermaid
sequenceDiagram
    autonumber
    participant Admin as Admin UI
    participant Registry as Source Registry
    participant Refresh as Refresh Service
    participant Build as Ingest Pipeline
    participant Chroma as ChromaDB
    participant Chat as Chat UI

    Admin->>Registry: изменяет draft
    Admin->>Refresh: publish_draft
    Refresh->>Registry: валидирует и копирует draft в active
    Refresh->>Build: запускает ingestion
    Build->>Chroma: собирает временную collection
    Build->>Chroma: atomically swaps active collection
    Refresh-->>Chat: снимает maintenance-state
```

## 4. Почему схема устроена именно так

- пользовательский runtime отделён от knowledge-операций;
- `draft` и `active` разрывают прямую связь между “редактирую источник” и “ломаю текущий чат”;
- refresh имеет собственное состояние и прогресс, а не скрыт внутри кнопки “обновить”;
- eval и логирование существуют как отдельный слой проверки качества, а не как ручная demo-проверка.
