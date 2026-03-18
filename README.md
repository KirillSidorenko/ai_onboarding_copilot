# AI Onboarding Copilot

RAG-ассистент для онбординга новых сотрудников в SaaS-компании. Отвечает на вопросы по внутренней документации с указанием источников, без галлюцинаций, с автоматической эскалацией к человеку.

## Архитектура

```mermaid
flowchart TD
    subgraph Sources["Источники знаний"]
        GDocs["Google Docs<br/>FAQ, гайды, глоссарий"]
        Kaiten["Kaiten<br/>чек-листы, карточки"]
        Wiki["Yandex Wiki<br/>политики, SLA, процедуры"]
    end

    subgraph Ingestion["Offline ingestion"]
        Loaders["Loaders<br/>normalize to common schema"]
        Chunking["Chunking + metadata"]
        Embeddings["Embeddings<br/>Qwen3-Embedding-0.6B"]
        VectorDB["ChromaDB"]
    end

    subgraph Runtime["Online answer flow"]
        UI["Streamlit UI<br/>chat, citations, confidence"]
        Retrieval["Retrieval<br/>hybrid + doc-aware reranking"]
        Prompt["Grounded prompt assembly"]
        LLM["DeepSeek V3"]
        Guardrails["Confidence check + escalation"]
        Logs["CSV logs<br/>knowledge gaps"]
    end

    GDocs --> Loaders
    Kaiten --> Loaders
    Wiki --> Loaders
    Loaders --> Chunking --> Embeddings --> VectorDB
    UI --> Retrieval
    VectorDB --> Retrieval
    Retrieval --> Prompt --> LLM --> Guardrails --> UI
    Guardrails --> Logs
```

Подробный flow: [docs/workflow_design.md](docs/workflow_design.md)

## Стек

| Компонент | Технология | Почему |
|-----------|-----------|--------|
| KB: Документы | Google Docs API | Используется повсеместно, бесплатный API |
| KB: Задачи | Kaiten API | Российская платформа, бесплатный тариф |
| KB: Вики | Yandex Wiki API | Enterprise-стандарт в РФ |
| Embeddings | Qwen/Qwen3-Embedding-0.6B | Сильный multilingual retrieval baseline |
| Vector Store | ChromaDB | Python-native, zero infra |
| LLM | DeepSeek V3 | $0.14/1M input, доступен из РФ |
| UI | Streamlit | Chat UI с источниками |

## Актуальное качество

Финальный полный eval на `87` вопросах:

| Метрика | Значение |
|---------|----------|
| Strict pass rate | **93.7%** |
| Answer quality rate | **98.7%** |
| Retrieval match rate | **94.9%** |
| Citation match rate | **93.7%** |
| Avg keyword score | **94.3%** |
| Escalation accuracy | **100.0%** |
| Avg processing time | **5897 ms** |

Актуальный baseline: [eval/baseline_2026-03-17_Qwen-Qwen3-Embedding-0.6B.md](eval/baseline_2026-03-17_Qwen-Qwen3-Embedding-0.6B.md)  
История улучшений: [eval/quality_history.md](eval/quality_history.md)

![Quality trend](eval/plots/quality_trend.svg)

## Быстрый старт

### 1. Установка

```bash
git clone <repo-url>
cd ai_onboarding_copilot
uv sync
```

### 2. Настройка

```bash
cp .env.example .env
# Заполните DEEPSEEK_API_KEY
```

### 3. Индексация KB

```bash
uv run python -m src.ingest
```

### 3.1. Синхронизация live-страниц Yandex Wiki

Скрипт смотрит только в саму Yandex Wiki и обновляет metadata для `yandex_wiki` entries в `sources/source_config.json`:

```bash
uv run python scripts/sync_yandex_wiki.py --dry-run
uv run python scripts/sync_yandex_wiki.py
```

После этого при необходимости перепроверьте включённые entries в `sources/source_config.json` или `src/admin_app.py`, затем заново запустите ingestion.

Если API отвечает `FORCED_SYNC_REQUIRED`, откройте Yandex Wiki в браузере под тем же аккаунтом и завершите первичную авторизацию во фронтенде, затем повторите `sync_yandex_wiki.py`.

### 3.2. Нормализация форматирования Google Docs

Если seed-документы в Google Docs были вставлены как markdown-текст (`##`, `###`, `-`, `1.`), можно преобразовать их в нативные стили Google Docs:

```bash
uv run python scripts/reformat_google_docs.py --dry-run
uv run python scripts/reformat_google_docs.py
```

Скрипт читает активные Google Docs из `sources/source_config.json`, превращает markdown-like заголовки и списки в `Heading`/`List` стили Google Docs и создаёт отдельный writer token в `token_google_docs_writer.json`.

### 4. Запуск

```bash
uv run streamlit run src/app.py --server.port 8501
uv run streamlit run src/admin_app.py --server.port 8502
```

- Chat UI: [http://localhost:8501](http://localhost:8501)
- Admin UI: [http://localhost:8502](http://localhost:8502)

### 4.1. Какие интерфейсы есть в проекте

В проекте два отдельных Streamlit-интерфейса:

- `src/app.py` — пользовательский чат. Отвечает только по `active` версии базы знаний.
- `src/admin_app.py` — админка управления источниками знаний, расписанием refresh и публикацией изменений.

Это разделение сделано специально:

- пользователи продолжают задавать вопросы в чате, пока админ редактирует `draft`-источники;
- изменения в источниках не попадают в runtime мгновенно;
- в чат попадает только опубликованная и переиндексированная версия KB.

### 4.2. Как работает интерфейс управления источниками

`src/admin_app.py` открывает экран **«Управление базой знаний»** с тремя вкладками:

- `Обзор` — summary по `active` и `draft`, таблица текущих draft-источников, статус последнего refresh.
- `Источники` — добавление, включение, выключение и удаление источников.
- `Обновление знаний` — расписание автообновления, ручной refresh и публикация draft.

#### Источники

На вкладке `Источники` админ может:

- вставить ссылку на Google Doc или Google Drive folder;
- вставить ссылку на Kaiten board;
- вставить ссылку на статью Yandex Wiki;
- включать и выключать платформы и отдельные entries;
- удалять entries из черновика;
- менять `Kaiten space_id`;
- нажать большую кнопку **«Обновить базу знаний»**, которая публикует текущий `draft` в `active` и запускает переиндексацию.

Поддерживаемая гранулярность источников в UI:

- Google: отдельный Google Doc или папка Google Drive;
- Kaiten: доска целиком или выбранные колонки;
- Yandex Wiki: отдельная статья или целый раздел.

Важно: изменения на вкладке `Источники` сохраняются в `draft` автоматически. Пока админ не запустил публикацию, чат продолжает работать по старой `active` базе знаний.

#### Обновление знаний

На вкладке `Обновление знаний` доступны два разных действия:

- **Обновить active KB сейчас** — переиндексировать уже опубликованные источники без изменения списка источников.
- **Опубликовать draft и обновить KB** — взять текущий `draft`, сделать его `active` и затем переиндексировать KB.

Во время refresh админка показывает:

- очередь или активный статус задачи;
- текущую фазу (`Google Docs`, `Kaiten`, `Yandex Wiki`, `Эмбеддинги`, `ChromaDB`, `Готово`);
- процент выполнения;
- подробный текст текущего шага.

Чат в это время показывает maintenance-статус и временно не принимает новые вопросы, пока не завершится переключение active KB.

### 4.3. Где хранятся настройки админки

- `sources/source_config.json` — реестр источников в модели `active` / `draft`
- `config/kb_refresh.json` — расписание, очередь и статус refresh

Обычно эти файлы не нужно редактировать вручную: основной сценарий — через `src/admin_app.py`.

## Структура проекта

```
ai_onboarding_copilot/
├── docs/                       # PM-артефакты
│   ├── prd.md                  # Product Requirements Document
│   ├── roadmap.md              # Now / Next / Later
│   ├── pm_notes.md             # Trade-off решения
│   ├── process_as_is.md        # Текущий процесс онбординга
│   ├── process_to_be.md        # Целевой процесс с копилотом
│   └── workflow_design.md      # Mermaid-диаграммы архитектуры и flow
├── sources/                    # Loaders для платформ
│   ├── google_docs_loader.py   # Google Docs + папки Google Drive
│   ├── google_workspace.py     # Общий readonly helper для Docs + Drive
│   ├── kaiten_loader.py        # Kaiten REST API
│   ├── yandex_wiki_api.py      # Общий клиент Yandex Wiki API
│   ├── yandex_wiki_loader.py   # Yandex Wiki API
│   └── source_config.json      # Active/draft registry источников
├── scripts/
│   └── sync_yandex_wiki.py     # Refresh metadata Yandex Wiki entries из live Wiki
│   └── reformat_google_docs.py # Нормализация markdown-like Google Docs в native formatting
├── src/                        # Core pipeline
│   ├── ingest.py               # Load → chunk → embed → temp collection → swap
│   ├── retrieval.py            # Query → top-k chunks
│   ├── copilot.py              # RAG pipeline
│   ├── escalation.py           # Confidence → escalation
│   ├── logger.py               # CSV logging
│   ├── source_registry.py      # Active/draft registry service
│   ├── source_discovery.py     # URL parsing + source discovery
│   ├── refresh_service.py      # Refresh state + publish/re-index
│   ├── app.py                  # Streamlit chat app
│   └── admin_app.py            # Streamlit admin app
├── eval/                       # Evaluation
│   ├── test_questions.csv      # 42 тестовых вопроса
│   ├── eval_runner.py          # Автоматический прогон
│   ├── eval_results.csv        # Результаты (после прогона)
│   └── eval_report.md          # Отчёт (после прогона)
├── config/
│   ├── kb_refresh.json         # Расписание и статус refresh
│   ├── settings.json           # Параметры pipeline
│   └── prompts.md              # System prompt
├── demo/
│   └── demo_script.md          # Сценарий демо
├── case_writeup.md             # Портфолио case writeup
├── PLAN.md                     # Мастер-план проекта
└── requirements.txt
```

## Ключевые фичи

- **Multi-source RAG:** данные из Google Docs, Kaiten, Yandex Wiki через API
- **Separate admin app:** управление draft/active источниками, расписанием и publish/re-index
- **Grounded answers:** ответы строго по источникам, каждый ответ со ссылкой
- **Escalation:** при low confidence → эскалация к тимлиду + gap logging
- **Guardrails:** защита от prompt injection, отказ на out-of-scope вопросы
- **Evaluation:** 42 тестовых вопроса, автоматический подсчёт метрик

## Evaluation

Основной eval set сейчас содержит `87` вопросов и проверяет:

| Категория | Кол-во | Что проверяет |
|-----------|--------|---------------|
| `direct_faq` | 20 | Прямые вопросы из FAQ и гайдов |
| `paraphrase` | 4 | Перефразировки и смысловой поиск |
| `glossary` | 8 | Определения терминов и аббревиатур |
| `term_alias` | 22 | Русские написания, транслит, alias |
| `out_of_scope` | 8 | Корректная эскалация |
| `cross_doc` | 2 | Сборка ответа из нескольких источников |
| `kaiten_*` / `wiki_*` | 23 | Реальные operational сценарии по Kaiten и Wiki |

Прогон evaluation:

```bash
uv run python -m eval.eval_runner
```

## Known Limitations

- `cross_doc` остаётся самым слабым местом: ответы, требующие синтеза из нескольких документов, всё ещё нестабильны.
- `paraphrase` лучше, чем в baseline, но ещё не на уровне “production-ready”.
- `kaiten_onboarding` чуть слабее, чем canonical docs/wiki: operational карточки иногда менее устойчивы к вариациям формулировки.
- Полный eval зависит от внешнего LLM API, поэтому latency и стабильность прогона частично зависят от сети и DeepSeek.

## Next Roadmap

- Усилить `cross_doc` через aggregation/reranking, ориентированный на multi-document evidence.
- Поднять `paraphrase` без смены LLM: больше regression-кейсов и тонкая настройка retrieval intent routing.
- Добавить controlled pilot с реальными пользователями и обновить eval set на основе живых вопросов.
- Упростить demo path: прогрев модели, стабильный сценарий live demo и экспорт ключевых метрик в README/case writeup.

## PM-артефакты

| Документ | Описание |
|----------|----------|
| [PRD](docs/prd.md) | Product Requirements Document |
| [Roadmap](docs/roadmap.md) | Now / Next / Later |
| [PM Notes](docs/pm_notes.md) | 7 ключевых trade-off решений |
| [Process AS-IS](docs/process_as_is.md) | Текущий процесс онбординга |
| [Process TO-BE](docs/process_to_be.md) | Целевой процесс с копилотом |
| [Workflow Design](docs/workflow_design.md) | Архитектура и runtime flow в Mermaid |
| [Case Writeup](case_writeup.md) | Портфолио case writeup |
| [Demo Script](demo/demo_script.md) | Сценарий демонстрации |

## Контекст проекта

Проект создан как портфолио-артефакт для перехода в AI Product Management. Демонстрирует:

1. **PM-компетенции:** PRD, roadmap, trade-off analysis, process design, evaluation framework
2. **AI/ML-компетенции:** RAG pipeline, embeddings, vector search, prompt engineering, grounded generation
3. **Продуктовое мышление:** human-in-the-loop, escalation logic, gap analysis, iterative improvement
4. **Знание рынка РФ:** платформы (Google Docs, Kaiten, Yandex Wiki), LLM (DeepSeek), ограничения (Notion/Confluence заблокированы)

---

*Built by Kirill Sidorenko | AI Product Manager*
