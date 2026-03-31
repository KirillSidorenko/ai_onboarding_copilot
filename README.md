# AI Onboarding Copilot

RAG-ассистент для онбординга новых сотрудников в SaaS-команде. Проект уже вырос из простого demo-чата в небольшой knowledge platform prototype: есть пользовательский chat UI, отдельная админка, черновик и опубликованная версия базы знаний, фоновые refresh-задачи и формализованный eval на 87 вопросах.

## Что реально есть в репозитории

- `src/app.py` — пользовательский чат, который отвечает только по `active`-версии базы знаний и показывает источники.
- `src/admin_app.py` — админка для управления `draft`-источниками, расписанием refresh и публикацией изменений.
- `sources/source_config.json` — реестр источников с разделением на `active` и `draft`.
- `config/kb_refresh.json` — состояние очереди, ручного refresh и расписания.
- `src/ingest.py` — ingestion с безопасной сборкой новой Chroma-коллекции и атомарным переключением active KB.
- `src/retrieval.py` и `src/copilot.py` — retrieval, deterministic source reconciliation, grounded generation и escalation.
- `eval/` — eval harness, отчёты, baseline snapshots и история качества.

Текущий seed-набор активных источников:

- `Google Docs`: 5 документов
- `Kaiten`: 2 доски
- `Yandex Wiki`: 8 страниц

## Архитектура

```mermaid
flowchart TD
    subgraph Sources["Источники знаний"]
        GDocs["Google Docs"]
        Kaiten["Kaiten boards"]
        Wiki["Yandex Wiki"]
    end

    subgraph Control["Контур управления KB"]
        Admin["Admin UI"]
        Registry["active/draft registry"]
        Refresh["refresh queue + scheduler"]
    end

    subgraph Ingestion["Сборка active KB"]
        Loaders["Loaders"]
        Embed["Qwen embeddings"]
        Chroma["ChromaDB active collection"]
    end

    subgraph Runtime["Ответ на вопрос"]
        Chat["Chat UI"]
        Retrieve["retrieval + reranking"]
        LLM["DeepSeek via OpenAI client"]
        Escalate["confidence + escalation"]
        Logs["CSV gap log"]
    end

    Sources --> Loaders --> Embed --> Chroma
    Admin --> Registry
    Admin --> Refresh
    Registry --> Loaders
    Refresh --> Loaders
    Chat --> Retrieve --> LLM --> Escalate --> Chat
    Chroma --> Retrieve
    Escalate --> Logs
```

Подробнее про flow и экраны: [docs/workflow_design.md](docs/workflow_design.md)

## Актуальное качество

Последний полный eval в репозитории: `2026-03-17`, `87` вопросов, `deepseek-chat` + `Qwen/Qwen3-Embedding-0.6B`.

| Метрика | Значение |
|---------|----------|
| Strict pass rate | **93.7%** |
| Answer quality rate | **98.7%** |
| Retrieval match rate | **94.9%** |
| Citation match rate | **93.7%** |
| Avg keyword score | **94.3%** |
| Escalation accuracy | **100.0%** |
| Avg processing time | **5897 ms** |

- Последний сводный отчёт: [eval/eval_report.md](eval/eval_report.md)
- Текущий demo-baseline: [eval/baseline_2026-03-17_Qwen-Qwen3-Embedding-0.6B.md](eval/baseline_2026-03-17_Qwen-Qwen3-Embedding-0.6B.md)
- История улучшений: [eval/quality_history.md](eval/quality_history.md)

![Quality trend](eval/plots/quality_trend.svg)

## Быстрый старт

### 1. Установка

```bash
git clone <repo-url>
cd ai_onboarding_copilot
uv sync
```

### 2. Настройка окружения

```bash
cp .env.example .env
```

Что нужно подготовить:

- `DEEPSEEK_API_KEY`
- `KAITEN_API_TOKEN` и корректный `KAITEN_BASE_URL`
- `YANDEX_OAUTH_TOKEN` и `YANDEX_CLOUD_ORG_ID`
- `google_credentials.json` в корне проекта

На первом запуске Google-интеграций создаются локальные токены `token.json` и `token_google_drive.json`. Скрипт форматирования Google Docs создаёт отдельный writer-token `token_google_docs_writer.json`.

### 3. Проверить или отредактировать источники

Базовый seed уже лежит в [sources/source_config.json](sources/source_config.json). Основной рабочий сценарий сейчас такой:

1. поднять админку;
2. добавить или отключить источники в `draft`;
3. опубликовать `draft` в `active`;
4. дождаться refresh.

### 4. Собрать active KB

```bash
uv run python -m src.ingest
```

### 5. Запустить интерфейсы

```bash
uv run streamlit run src/app.py --server.port 8501
uv run streamlit run src/admin_app.py --server.port 8502
```

- Chat UI: [http://localhost:8501](http://localhost:8501)
- Admin UI: [http://localhost:8502](http://localhost:8502)

### 6. Прогнать тесты

```bash
uv run python -m unittest discover -s tests
```

## Как сейчас работает управление базой знаний

### Active и draft

- Чат всегда читает только `active`-конфигурацию источников.
- Админка редактирует `draft`, чтобы не ломать runtime во время изменения набора документов.
- Публикация переносит `draft` в `active` и запускает переиндексацию.

### Refresh

- Есть ручной запуск refresh для текущей `active` KB.
- Есть публикация `draft + refresh` одним действием.
- Есть простой interval scheduler в часах.
- Во время refresh чат переходит в maintenance-состояние и не принимает новые вопросы.

Текущее сохранённое состояние refresh в репозитории:

- автообновление выключено по умолчанию;
- последний успешный publish-refresh завершился `2026-03-20T12:23:25Z`.

### Источники

Админка умеет распознавать и добавлять по URL:

- отдельный Google Doc;
- папку Google Drive;
- Kaiten board;
- страницу Yandex Wiki.

По платформам доступны такие сценарии:

- Google Drive: документ или папка, опционально с подпапками.
- Kaiten: доска целиком или выбранные колонки.
- Yandex Wiki: отдельная статья или целый раздел с дочерними страницами.

## Служебные скрипты

```bash
uv run python scripts/sync_yandex_wiki.py --dry-run
uv run python scripts/sync_yandex_wiki.py
```

Скрипт синхронизирует metadata для `yandex_wiki` entries в `sources/source_config.json`.

```bash
uv run python scripts/reformat_google_docs.py --dry-run
uv run python scripts/reformat_google_docs.py
```

Скрипт превращает markdown-like заголовки и списки в нативное форматирование Google Docs.

## Структура проекта

```text
ai_onboarding_copilot/
├── config/                # runtime config, prompt, refresh state
├── demo/                  # сценарий демонстрации
├── docs/                  # PRD, roadmap, process docs, workflow notes
├── eval/                  # eval harness, baselines, metrics history
├── scripts/               # сервисные утилиты для seed/sync/formatting
├── sources/               # loaders и source registry
├── src/                   # chat app, admin app, retrieval, ingest, refresh
├── tests/                 # unit tests для registry/loaders/retrieval/refresh
├── case_writeup.md        # portfolio case summary
├── PLAN.md                # статус и план следующих итераций
├── pyproject.toml
└── requirements.txt
```

## Known Limitations

- `cross_doc` остаётся самым слабым сценарием: если ответ требует устойчивого синтеза нескольких документов, метрики заметно хуже.
- `paraphrase` уже рабочий, но ещё не выглядит как “production-hard”.
- `kaiten_onboarding` менее стабилен, чем canonical docs/wiki.
- Persistence пока локальный: ChromaDB, JSON и CSV в репозитории подходят для demo и learning-проекта, но не для многопользовательского production.

## Что важно про eval-артефакты

- Файлы в `eval/runs/` и baseline snapshots intentionally frozen: это архивы конкретных прогонов, а не “живая” документация.
- Если нужно обновить текущую картину качества, запускайте новый eval и затем пересобирайте историю через:

```bash
uv run python scripts/generate_eval_history.py
```

## PM-артефакты

- [docs/prd.md](docs/prd.md)
- [docs/roadmap.md](docs/roadmap.md)
- [docs/pm_notes.md](docs/pm_notes.md)
- [docs/process_as_is.md](docs/process_as_is.md)
- [docs/process_to_be.md](docs/process_to_be.md)
- [docs/workflow_design.md](docs/workflow_design.md)
- [case_writeup.md](case_writeup.md)
- [demo/demo_script.md](demo/demo_script.md)
