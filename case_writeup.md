# AI Onboarding Copilot — Case Write-up

**Роль:** AI Product Manager
**Срок:** 2 недели (solo)
**Стек:** Python · ChromaDB · DeepSeek V3 · Streamlit · Google Docs API · Kaiten API

---

## Проблема

В SaaS-компаниях среднего размера (50-200 человек) знания для онбординга новичков размазаны по нескольким платформам: Google Docs, Kaiten, Wiki, чаты, устные договорённости.

- **30-60 мин/день** тимлид тратит на повторяющиеся вопросы от новичков
- **80% вопросов повторяются** от одного новичка к другому
- **4-8 недель** до продуктивности вместо возможных 2-3
- **1-3 часа** среднее время ответа (тимлид занят основной работой)
- **Нет аналитики:** никто не знает, какие темы вызывают больше всего затруднений

Команды уже используют ChatGPT ad-hoc, но без guardrails: модель галлюцинирует политики, не ссылается на источники, не эскалирует то, чего не знает.

---

## Решение

RAG-pipeline, который отвечает на вопросы новичков строго по внутренней документации:

1. **Ingest** — загрузка документов из Google Docs, Kaiten, Yandex Wiki через API → chunking по секциям → embeddings через SentenceTransformers → хранение в ChromaDB
2. **Retrieve** — semantic search по запросу пользователя → hybrid retrieval с document-aware reranking, glossary-aware routing и canonical source selection
3. **Generate** — grounded prompt + контекст → DeepSeek V3 → JSON-ответ с источниками и confidence
4. **Escalate** — при low confidence или отсутствии контекста → эскалация к тимлиду + запись в gap log
5. **UI** — Streamlit chat с цитированием источников, индикатором уверенности, sidebar с пробелами в KB

**Ключевой принцип:** Human augmentation, not replacement. Копилот — first line для 70-80% вопросов, тимлид — second line для сложных/нестандартных.

---

## Ключевые решения

**Почему 3 реальные платформы (Google Docs + Kaiten + Yandex Wiki)?**
Multi-source RAG с инструментами, которые реально используются на российском рынке. Notion заблокирован в РФ (сен 2024), Confluence — с 2022. Каждая платформа — свой API, свой формат данных, нормализация в единую схему. Это отражает production-реальность: знания компании никогда не живут в одном месте.

**Почему DeepSeek V3?**
OpenAI API недоступен из России. DeepSeek: $0.14/1M input tokens (36x дешевле Claude Sonnet), доступен напрямую, отличное качество на русском. OpenAI-compatible API — можно заменить на любой другой LLM одной строкой в конфиге.

**Почему Python, а не n8n?**
RAG требует контроля над chunking, retrieval quality, evaluation. В n8n это неудобно и непрозрачно. Для заказчика: контент меняется в платформах (без кода), промпт — в конфиг-файле. RAGAS evaluation невозможен в n8n.

**Почему низкий similarity threshold (0.3)?**
Для русскоязычных и mixed-language запросов retrieval давал более низкие scores, чем для английских формулировок. На практике для onboarding-вопросов лучше подтянуть чуть больше контекста и отфильтровать его на следующем шаге, чем агрессивно отсечь релевантный документ.

---

## Результаты

Финальный evaluation-run на **87 тестовых вопросах** по Google Docs + Kaiten + Yandex Wiki показал, что система уже выглядит как сильный demo/portfolio проект: она стабильно отвечает на single-source onboarding-вопросы, корректно эскалирует out-of-scope запросы и прозрачно показывает источники.

### Финальное состояние системы

| Метрика | Финальное значение |
|---------|--------------------|
| Strict pass rate | **93.7%** |
| Answer quality rate | **98.7%** |
| Retrieval match rate | **94.9%** |
| Citation match rate | **93.7%** |
| Avg keyword score | **94.3%** |
| Escalation accuracy | **100.0%** |
| Avg processing time | **5897 ms** |

### Что это значит practically

- `glossary = 100% strict pass`
- `term_alias = 100% strict pass`
- `wiki_handoffs`, `wiki_quality`, `wiki_customer_onboarding` = `100% strict pass`
- `kaiten_support = 100% strict pass`

Остаточные слабые места всё ещё видны, но они уже локализованы:

- `cross_doc = 50% strict pass`
- `paraphrase = 75%`
- `kaiten_onboarding = 83%`

### Baseline vs multilingual A/B

Чистый A/B-эксперимент: менялась только embedding model, при неизменных источниках, prompt'ах, eval set и retrieval thresholds.

| Метрика | Baseline (`all-MiniLM-L6-v2`) | Multilingual (`paraphrase-multilingual-MiniLM-L12-v2`) | Delta |
|---------|--------------------------------|---------------------------------------------------------|-------|
| Strict pass rate | **42.0%** | **62.3%** | **+20.3 п.п.** |
| Answer quality rate | **46.4%** | **65.2%** | **+18.8 п.п.** |
| Retrieval match rate | **68.1%** | **76.8%** | **+8.7 п.п.** |
| Citation match rate | **62.3%** | **75.4%** | **+13.1 п.п.** |
| Avg keyword score | **51.5%** | **66.9%** | **+15.4 п.п.** |
| Escalation accuracy | **58.4%** | **72.7%** | **+14.3 п.п.** |
| Escalation precision | **20.0%** | **27.6%** | **+7.6 п.п.** |
| Avg processing time | **17759 ms** | **7659 ms** | **-10100 ms** |

### Что улучшилось после смены embeddings

- `direct_faq`: `strict pass` вырос с `40%` до `75%`
- `paraphrase`: `25%` → `50%`
- `kaiten_support`: `67%` → `100%`
- `kaiten_onboarding`: `83%` → `100%`
- `term_alias`: `32%` → `45%`

### Что произошло после A/B

Замена baseline embedding model дала первый сильный прирост, но не решила всё. После этого потребовались ещё две инженерные итерации:

- переход на `Qwen/Qwen3-Embedding-0.6B`
- document-aware retrieval + deterministic source reconciliation
- definition-aware routing для glossary/term queries

Именно эти шаги довели систему до текущих `93.7% strict pass` на полном eval.

### Вывод

Смена baseline embedding model `all-MiniLM-L6-v2` на мультиязычную `paraphrase-multilingual-MiniLM-L12-v2` дала заметный прирост без изменения retrieval-логики. Главный эффект: система стала лучше понимать русские формулировки, транслитерированные термины и практические Kaiten-сценарии, а также чаще доводить retrieval до корректного grounded-ответа.

---

## Что я понял

**Про RAG:** Качество retrieval определяет качество всего pipeline. Если правильный чанк не попал в top-k — никакой промпт не спасёт. Chunking strategy и embedding model важнее, чем выбор LLM.

**Про multi-source:** Каждая платформа — свой API, свой формат, свои edge cases. Нормализация данных в единую схему — самая трудоёмкая часть. Но именно это делает продукт ценным: пользователю не нужно знать, где хранится информация.

**Про evaluation:** Без формализованного eval set улучшения — гадание. Eval-набор из 87 вопросов, regression set и отдельный A/B по embeddings позволили увидеть не только общий прирост, но и локализовать проблемные зоны: сначала `glossary`, потом `wiki_*`, затем source attribution.

**Про PM-подход к AI:** PRD до кода — не формальность. Определение guardrails, escalation rules, success metrics до реализации предотвратило 3 scope creep момента. AI-продукты требуют explicit constraints больше, чем классические фичи.

---

## Следующие шаги

**Controlled pilot:**
- Запустить с реальной CS-командой (5-10 человек, 2 недели)
- Собрать feedback (полезно / не полезно) и реальные вопросы
- Обновить eval set на основе реальных данных
- Проверить реальную частоту эскалаций и полезность citation UI

**v2 (масштабирование):**
- Автоматический re-ingest при обновлении документов
- Slack / Telegram интеграция
- Re-ranking с cross-encoder
- Улучшение `cross_doc` и `paraphrase`
- Admin panel для управления KB
