# План: AI Onboarding Copilot

## Context

Проект 2 в портфолио для перехода в AI PM. Проект 1 (triage_bot) уже готов — с PRD, eval, case writeup. Onboarding Copilot должен дополнить портфолио: показать RAG-компетенцию, knowledge management и enablement-нарратив (мост из Mindbox-опыта). Директория `/Users/sidorenko/Documents/ai_onboarding_copilot/` пустая — строим с нуля.

Двойная цель: (1) портфолио-артефакт для найма, (2) фриланс-оффер "AI-ассистент для базы знаний".

**Решения по итогам обсуждения:**
- Язык: всё на русском (PRD, case writeup, README)
- KB источники: **Google Docs + Kaiten + Yandex Wiki** — три реальные платформы, используемые в РФ
- LLM: **DeepSeek V3** — дешёвый, доступен из РФ, отличный русский (OpenAI API недоступен из РФ)
- Стек: **Python целиком** (не n8n, не гибрид) — контроль над RAG, RAGAS eval, отличается от triage_bot
- Порядок: PRD первым, затем реализация

---

## Track 1: PRD (создаётся первым)

Формат и уровень детализации — как в triage_bot/docs/prd.md. Структура:

| Секция | Ключевое содержание |
|--------|-------------------|
| 1. Резюме | AI-копилот для онбординга нетехнических специалистов. RAG поверх внутренней KB. Ответы только по источникам + эскалация + лог пробелов. |
| 2. Проблема | Знания размазаны (Notion/Docs/чаты/устно). Тимлид тратит 30-60 мин/день на повторяющиеся вопросы. Новичок выходит на продуктивность за 4-8 недель вместо 2-3. |
| 3. Персоны | Новичок Маша (CS/Ops, первая неделя), Тимлид Дима (enablement owner, 3-5 онбордингов в квартал) |
| 4. Стратегический контекст | Команды уже используют ChatGPT ad-hoc без guardrails. Notion AI — vendor lock-in. Наш подход: lightweight, source-grounded, с эскалацией. |
| 5. Решение | Google Docs + Kaiten + Yandex Wiki → multi-source ingest → chunking → embeddings → ChromaDB → DeepSeek V3 с grounded prompt → ответ с источниками → Streamlit UI |
| 6. Метрики | AI-специфические: retrieval accuracy ≥80%, hallucination rate <5%, answer grounding ≥95%, escalation precision ≥90%. Бизнес: automation rate ≥70%, time-to-answer <10 сек |
| 7. User Stories | 5 историй с acceptance criteria (ответ из KB, эскалация, лог пробелов, глоссарий, guardrail-отказ) |
| 8. Guardrails | Только по источникам, всегда ссылка, не выдумывать policy, эскалация при неуверенности, защита от prompt injection |
| 9. Out of scope | Notion API sync, Slack/Teams интеграция, персонализированные пути, multi-language auto-detect |
| 10. Риски | Hallucination, KB coverage gaps, retrieval misses, user trust |

---

## Track 2: Техническая реализация

### Структура проекта

```
ai_onboarding_copilot/
├── docs/
│   ├── prd.md
│   ├── roadmap.md              # Now / Next / Later
│   ├── pm_notes.md             # Trade-off decisions
│   ├── process_as_is.md        # Ручной онбординг
│   ├── process_to_be.md        # С копилотом
│   └── workflow_design.md      # Архитектура + flow
├── sources/                        # Конфигурация источников
│   ├── google_docs_loader.py       # Загрузка из Google Docs API
│   ├── kaiten_loader.py            # Загрузка из Kaiten API
│   ├── yandex_wiki_loader.py       # Загрузка из Yandex Wiki API
│   └── source_config.json          # ID документов, workspace'ов, токены
├── eval/
│   ├── test_questions.csv      # 30-40 тестовых вопросов
│   ├── eval_results.csv
│   └── eval_report.md
├── config/
│   ├── prompts.md              # System prompt + few-shot
│   └── settings.json           # Thresholds, model, chunk params
├── src/
│   ├── __init__.py
│   ├── ingest.py               # Load → chunk → embed → store
│   ├── retrieval.py            # Query → top-k chunks
│   ├── copilot.py              # RAG pipeline: retrieve → augment → generate
│   ├── escalation.py           # Confidence check + escalation
│   ├── logger.py               # CSV logging
│   └── app.py                  # Streamlit chat UI
├── demo/
│   └── demo_script.md
├── logs/                       # gitignored
├── .env.example
├── .gitignore
├── requirements.txt
├── case_writeup.md
├── index.html                  # GitHub Pages
└── README.md
```

### Стек

| Компонент | Технология | Почему |
|-----------|-----------|--------|
| KB: Документы | **Google Docs API** | Используется повсеместно, Python SDK, бесплатный API |
| KB: Задачи/карточки | **Kaiten API** | Российская платформа, бесплатный тариф, REST API |
| KB: Вики | **Yandex Wiki API** | Enterprise-стандарт в РФ, OAuth + REST API |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) | Бесплатно, локально, хорошее качество |
| Vector Store | ChromaDB | Python-native, zero infra, Rust rewrite 2025 (4x быстрее) |
| LLM | **DeepSeek V3** (deepseek-chat) | $0.14/1M input, доступен из РФ, отличный русский |
| UI | Streamlit | Быстро собрать, demo-friendly (отличается от Telegram в triage_bot) |
| Logging | CSV + Google Sheets | Аналогично triage_bot, видимо для stakeholders |

### Фазы сборки

#### Фаза 0: Setup (30 мин)
- `git init`, структура директорий
- `requirements.txt`: openai (DeepSeek-compatible), chromadb, sentence-transformers, streamlit, pandas, google-api-python-client, requests
- `.env.example`, `.gitignore`

#### Фаза 1: Knowledge Sources — подключение платформ (3 часа)
Ключевая фича: копилот тянет знания из **3 реальных платформ**, используемых в российских компаниях.

| Платформа | Что хранится | Loader | API |
|-----------|-------------|--------|-----|
| **Google Docs** | FAQ, регламенты, гайды по инструментам, глоссарий | `google_docs_loader.py` | Google Docs API + `google-api-python-client` |
| **Kaiten** | Чек-листы онбординга, карточки задач, контакты команд | `kaiten_loader.py` | REST API + Bearer token |
| **Yandex Wiki** | Вики-страницы: политики, процедуры, SLA | `yandex_wiki_loader.py` | REST API + OAuth (Yandex 360) |

Контент — SaaS-компания средних размеров (50-200 чел), CS/Ops команда.
Каждый loader нормализует данные в единый формат: `{text, source_platform, source_url, title, section}`.
Нужно создать тестовый контент в каждой платформе (5-8 документов на платформу).

#### Фаза 2: Ingestion + Retrieval (2.5 часа)
- `ingest.py`: load из всех loaders → split by sections → add metadata (source_platform, source_url, section_title) → embed → store in ChromaDB
- `retrieval.py`: query → top-3 chunks с similarity scores → threshold check

#### Фаза 3: RAG Pipeline (2.5 часа)
- `copilot.py`: retrieve → augment prompt → DeepSeek V3 API → parse JSON (answer, sources, confidence, needs_escalation)
- `config/prompts.md`: system prompt с правилами grounding
- `escalation.py`: confidence == low → escalation message
- `logger.py`: CSV log (timestamp, question, answer, confidence, sources, escalation)

#### Фаза 4: Streamlit UI (1.5 часа)
- Chat interface с `st.chat_message`
- Source citations в каждом ответе (с ссылкой на платформу-источник)
- Confidence indicator (green/yellow/red)
- Sidebar: knowledge gaps (top escalated questions)

#### Фаза 5: Evaluation (2 часа)
- 30-40 test questions: direct FAQ (10), paraphrased (10), cross-doc (5), out-of-scope (10), edge cases (5)
- Метрики: retrieval accuracy, answer grounding, hallucination rate, escalation precision/recall
- `eval_report.md` со structured analysis

#### Фаза 6: PM Artifacts + Demo (2 часа)
- PRD, roadmap, PM notes, process as-is/to-be
- Case writeup на русском (формат как triage_bot/case_writeup.md)
- Demo script: 4 сценария (FAQ → glossary → out-of-KB → gap log)

#### Фаза 7: Polish (1 час)
- README с результатами и архитектурой
- index.html для GitHub Pages

**Итого: ~16.5 часов** (чуть выше 15ч бюджета из-за 3 платформ; если нужно сократить — Yandex Wiki можно отложить на v2)

---

## Ключевые решения (для PM Notes)

1. **3 реальных платформы (Google Docs + Kaiten + Yandex Wiki):** Multi-source RAG с инструментами российского рынка. Notion и Confluence заблокированы в РФ.
2. **Python целиком (не n8n, не гибрид):** RAG требует контроля над chunking, retrieval, eval. Для заказчика: контент меняется в платформах (без кода), промпт — в config. Гибрид n8n+Python добавляет +4-6ч без функциональных плюсов.
3. **DeepSeek V3 (не Claude/GPT-4o):** OpenAI API недоступен из РФ. DeepSeek: $0.14/1M input (36x дешевле Claude), доступен из РФ, отличный русский.
4. **ChromaDB:** Python-native, zero infra, Rust rewrite 2025. Pinecone/Qdrant — overkill для <1000 docs.
5. **Streamlit (не Telegram):** Triage_bot на Telegram. Streamlit лучше для chat-with-sources UI.

---

## Порядок работы

1. **PRD** → фиксирует scope, метрики, guardrails (направляет всё остальное)
2. **Knowledge base content** → KB должна существовать до retrieval
3. **Ingestion → Retrieval → Copilot** → core tech chain, инкрементально
4. **Streamlit UI** → оборачивает pipeline в demo
5. **Evaluation** → прогон, метрики, итерация prompt/chunking
6. **PM artifacts** → roadmap, case writeup (после реальных eval-цифр)
7. **README + GitHub Pages** → финальная упаковка

---

## Верификация

- **Unit:** ingestion — chunk count, metadata; retrieval — top-3 для 5 known questions; copilot — JSON format, source citations
- **Eval set:** 30-40 вопросов программно, метрики автоматически + manual review для hallucination
- **Demo walkthrough:** 4 сценария end-to-end через Streamlit
- **Portfolio check:** PRD, roadmap, case writeup, eval report — все на месте

---

## Файлы-референсы из triage_bot (паттерны для повторного использования)

- `triage_bot/docs/prd.md` — формат PRD
- `triage_bot/docs/roadmap.md` — формат Now/Next/Later
- `triage_bot/case_writeup.md` — формат case writeup
- `ai_transition/portfolio/project_1_internal_ai_onboarding_copilot.md` — исходное ТЗ проекта
