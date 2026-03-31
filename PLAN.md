# План и статус: AI Onboarding Copilot

## Зачем проект существует

Это learning и portfolio-проект для перехода в AI Product Management. Его задача не только показать “умею собрать RAG”, но и продемонстрировать продуктовую дисциплину вокруг AI-системы:

- явные guardrails;
- измеримый eval;
- separation между runtime и управлением knowledge base;
- понятный путь от gap log к обновлению KB.

## Что уже собрано

### Продуктовый слой

- пользовательский chat UI на Streamlit;
- отдельный admin UI для управления источниками;
- сценарий `draft -> publish -> refresh`, чтобы изменения не попадали в чат мгновенно;
- PM-артефакты: PRD, roadmap, process docs, workflow diagram, case write-up;
- demo script для короткой презентации проекта.

### Технический слой

- loaders для Google Docs / Google Drive, Kaiten и Yandex Wiki;
- `active/draft` source registry в `sources/source_config.json`;
- refresh service с очередью, прогрессом и interval scheduler;
- ingestion с безопасной пересборкой Chroma-коллекции и атомарным переключением active KB;
- retrieval с document-aware ranking, definition-aware bonuses и deterministic source reconciliation;
- grounded generation через `deepseek-chat`;
- CSV gap log по эскалированным вопросам.

### Eval и качество

- основной eval set на `87` вопросов;
- regression-набор для точечных проверок;
- история baseline-итераций по embeddings и retrieval;
- текущий лучший полный run: `93.7% strict pass`, `94.9% retrieval match`, `93.7% citation match`.

## Текущее состояние репозитория

- В `active` сейчас `15` включённых source entries:
  - `5` Google Docs
  - `2` Kaiten boards
  - `8` Yandex Wiki pages
- Последний сохранённый publish-refresh в репозитории успешно завершился `2026-03-20T12:23:25Z`.
- Автообновление по умолчанию выключено; scheduler включается из админки.

## Что уже доказано

- Проект не ограничивается “чатом поверх PDF”: он умеет жить с разнородными источниками и отдельным административным lifecycle.
- Лучший прирост качества дали не косметические правки prompt, а изменения в retrieval и embeddings.
- Разделение `active` и `draft` делает UX админки и поведение runtime заметно понятнее, чем прямое редактирование live-конфига.

## Главные незакрытые риски

1. `cross_doc` всё ещё слабее single-source сценариев.
2. `paraphrase` улучшен, но не выглядит полностью закрытым.
3. Локальная persistence-модель (`JSON + CSV + local ChromaDB`) хороша для demo, но не для совместной эксплуатации.
4. Нет пользовательского feedback loop внутри chat UI.

## Следующие рабочие пакеты

### 1. Retrieval hardening

- усилить `cross_doc` через evidence aggregation;
- расширить regression-набор под paraphrase и multi-source ответы;
- проверить, нужен ли отдельный reranking-слой поверх текущей логики.

### 2. Pilot instrumentation

- добавить feedback-кнопки `полезно / не полезно`;
- сделать более явный gap dashboard в админке;
- собрать короткий сценарий controlled pilot на 5-10 пользователях.

### 3. Ops cleanup

- задокументировать runbook для refresh и source management;
- упростить первый запуск через более явный bootstrap checklist;
- подготовить безопасный путь для переноса persistence из локальных файлов во внешний storage.

## Что сознательно не делаю сейчас

- не переписываю архивы в `eval/runs/`: это исторические снимки прогонов;
- не превращаю проект в production web app;
- не добавляю новые интеграции до стабилизации retrieval на текущем наборе сценариев.
