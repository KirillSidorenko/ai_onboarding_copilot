# AI Onboarding Copilot — Case Write-up

**Роль:** AI Product Manager  
**Формат:** learning + portfolio project  
**Стек:** Python, Streamlit, ChromaDB, DeepSeek, Google Docs API, Kaiten API, Yandex Wiki API

## Проблема

Внутренние знания команды онбординга живут сразу в нескольких системах: Google Docs, Kaiten, Yandex Wiki, чатах и устных договорённостях. Новичок не понимает, где искать ответ, а тимлид тратит время на повторяющиеся вопросы.

Типичный сбой выглядел так:

1. новичок пишет вопрос в чат;
2. тимлид отвлекается, ищет ответ по нескольким источникам;
3. тот же вопрос через неделю задаёт следующий новичок;
4. никто не видит, какие темы в knowledge base закрыты плохо.

Проблема здесь не только в “долгом ответе”, а в отсутствии управляемого цикла знаний: нет безопасного способа обновлять KB, логировать пробелы и публиковать изменения без риска сломать текущий runtime.

## Решение

Я собрал multi-source RAG-ассистента с двумя отдельными интерфейсами:

- `chat UI` отвечает только по опубликованной `active` базе знаний;
- `admin UI` управляет `draft`-источниками, расписанием refresh и публикацией изменений.

Текущий pipeline:

1. Google Docs, Kaiten и Yandex Wiki загружаются через отдельные loaders.
2. Источники нормализуются в единый формат чанков.
3. Для индексации используется `Qwen/Qwen3-Embedding-0.6B`, для генерации — `deepseek-chat`.
4. Retrieval не ограничивается простым top-k: в коде есть document-aware ranking, definition-aware bonuses и deterministic source reconciliation.
5. Если ответа нет или уверенность низкая, система не галлюцинирует, а эскалирует вопрос человеку и пишет его в gap log.

## Что именно shipped

### 1. Контур управления KB

- реестр источников с разделением на `active` и `draft`;
- отдельная публикация `draft -> active`;
- ручной refresh и interval scheduler;
- maintenance-состояние чата во время refresh.

### 2. Multi-source ingestion

- Google Docs и папки Google Drive;
- Kaiten boards c опциональным фильтром по колонкам;
- Yandex Wiki статьи и разделы.

### 3. Runtime-контур ответа

- retrieval из ChromaDB;
- grounded prompt из `config/prompts.md`;
- deterministic выбор финальных citations;
- confidence + escalation;
- CSV-лог по эскалированным вопросам.

### 4. Eval-дисциплина

- основной eval set на `87` вопросов;
- regression-набор;
- baseline snapshots в `eval/runs/`;
- история качества и графики в `eval/quality_history.md`.

### 5. Продуктовая упаковка

- PRD, roadmap, process docs и workflow diagrams;
- demo script;
- case narrative с инженерными и продуктовыми trade-offs.

## Результаты

Последний полный eval в репозитории (`2026-03-17`) дал такие метрики:

| Метрика | Значение |
|---------|----------|
| Strict pass rate | **93.7%** |
| Answer quality rate | **98.7%** |
| Retrieval match rate | **94.9%** |
| Citation match rate | **93.7%** |
| Avg keyword score | **94.3%** |
| Escalation accuracy | **100.0%** |
| Avg processing time | **5897 ms** |

Самое важное здесь не только итоговое число, а trajectory улучшений:

- baseline на `all-MiniLM-L6-v2` был слишком слаб на русских запросах;
- переход на мультиязычные embeddings дал первый заметный рост;
- переход на `Qwen/Qwen3-Embedding-0.6B` и доработка retrieval/citation logic довели систему до текущего demo baseline.

## Ключевые продуктовые решения

### Почему separate `chat` и `admin`

Если админ редактирует live-источники напрямую, пользовательский runtime становится непредсказуемым. Разделение на `draft` и `active` делает систему объяснимой: в чат попадает только опубликованная и переиндексированная KB.

### Почему real-world источники, а не локальные markdown-файлы

Главная ценность проекта не в “чатике с векторной базой”, а в способности работать с реальными корпоративными источниками и их разной структурой данных. Это ближе к production-реальности и лучше показывает product thinking.

### Почему DeepSeek через OpenAI client

Нужен был провайдер, доступный из РФ, но без хардкода под vendor-specific SDK. Поэтому генерация построена через `openai.OpenAI` с кастомным `base_url`.

### Почему eval и архивы прогонов важнее красивого demo

Без baseline snapshots было бы трудно доказать, что улучшения пришли из retrieval и embeddings, а не из случайного удачного прогона. Исторические артефакты в `eval/runs/` намеренно не переписываются.

## Что я понял

### Про AI-продукт

Для знаний важен не только answer quality, но и operational lifecycle:

- как добавляются новые источники;
- как они публикуются;
- как обновляется runtime;
- как пользователи видят, что система честно не знает ответ.

### Про retrieval

LLM не компенсирует плохой retrieval. Наибольший вклад в качество здесь дали:

- лучшая embedding model;
- логика выбора document-level evidence;
- более строгий выбор финальных citations.

### Про продуктовую рамку

Хороший AI PM-проект выглядит сильнее, когда в нём есть не только inference, но и:

- явные ограничения;
- измерение качества;
- путь для улучшения на основе gap log;
- административный контур, который не ломает runtime.

## Ограничения

- `cross_doc` остаётся слабым местом;
- `paraphrase` ещё требует усиления;
- persistence локальная и не рассчитана на multi-user production;
- реального пользовательского пилота пока не было.

## Следующие шаги

- усилить retrieval для multi-document ответов;
- добавить feedback loop в chat UI;
- собрать controlled pilot на небольшой CS/Ops-команде;
- подготовить более production-like storage и observability для KB lifecycle.
