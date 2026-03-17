# PM Notes: Ключевые решения

Документ фиксирует trade-off решения, принятые в ходе проекта, с обоснованием.

---

## 1. Три реальные платформы вместо локальных файлов

**Решение:** Google Docs + Kaiten + Yandex Wiki как источники знаний.

**Альтернативы:** Notion (заблокирован в РФ с сен 2024), Confluence (заблокирован с 2022), локальные .md файлы.

**Почему:** Multi-source RAG с инструментами, которые реально используются на российском рынке. Показывает способность работать с разнородными API и нормализовать данные в единый формат. Для портфолио — демонстрация production-like архитектуры, а не toy example.

**Trade-off:** +2-3 часа на loaders и тестовый контент. Yandex Wiki требует платную подписку Yandex 360 — отложен на v1.1.

---

## 2. DeepSeek V3 вместо GPT-4o / Claude

**Решение:** DeepSeek V3 (deepseek-chat) через OpenAI-compatible API.

**Альтернативы:** GPT-4o ($2.50/1M input), Claude Haiku ($0.25/1M input).

**Почему:**
- OpenAI API **недоступен из России** — требует VPN + иностранную карту
- DeepSeek: $0.14/1M input (36x дешевле Claude Sonnet), доступен из РФ напрямую
- Отличное качество на русском языке
- OpenAI-compatible API — можно заменить на любой другой LLM без изменения кода

**Trade-off:** DeepSeek менее известен в западных компаниях, но для российского рынка это преимущество (доступность + цена).

---

## 3. Python целиком вместо n8n или гибрида

**Решение:** Весь pipeline на Python.

**Альтернативы:** n8n + Python, чистый n8n.

**Почему:**
- RAG требует контроля над chunking, retrieval, embedding — в n8n это неудобно
- RAGAS evaluation невозможен в n8n
- Для заказчика: контент меняется в платформах (без кода), промпт — в `config/prompts.md`
- Гибрид n8n+Python добавляет +4-6ч без функциональных плюсов
- Отличается от triage_bot (n8n) — показывает разнообразие стека в портфолио

**Trade-off:** Заказчику сложнее модифицировать pipeline самостоятельно, но на практике меняются только контент и промпт.

---

## 4. ChromaDB вместо Pinecone / Qdrant / Weaviate

**Решение:** ChromaDB (PersistentClient, cosine similarity).

**Альтернативы:** Pinecone (managed, $70/mo), Qdrant (self-hosted), Weaviate, pgvector.

**Почему:**
- Python-native, zero infrastructure
- Rust rewrite в 2025 — 4x быстрее
- Достаточно для <1000 документов
- Бесплатно, работает локально
- Простая миграция на Qdrant/Pinecone в v2 при необходимости

**Trade-off:** Не подходит для >10K документов или multi-user concurrent access. Для MVP и demo — оптимально.

---

## 5. Streamlit вместо Telegram / Web app

**Решение:** Streamlit chat UI.

**Альтернативы:** Telegram bot (как в triage_bot), React/Next.js web app, Gradio.

**Почему:**
- Triage bot уже на Telegram — нужна дифференциация в портфолио
- Streamlit идеален для chat-with-sources UI (expandable citations, sidebar)
- Быстро собрать (<2ч), demo-friendly
- Нативная поддержка `st.chat_message`, session state, markdown

**Trade-off:** Не production-ready для 100+ concurrent users. Для demo и pilot — достаточно.

---

## 6. Similarity threshold 0.3 (низкий порог)

**Решение:** Порог cosine similarity = 0.3 для retrieval.

**Альтернативы:** 0.5 (стандартный), 0.7 (строгий).

**Почему:**
- all-MiniLM-L6-v2 на русском тексте даёт более низкие similarity scores, чем на английском
- Низкий порог → больше recall, меньше пропущенных ответов
- Фильтрация нерелевантного — на уровне LLM (grounded prompt), а не только retrieval
- Лучше показать частичный контекст и дать LLM решить, чем молча эскалировать

**Trade-off:** Может подтянуть нерелевантные чанки. Mitigation: top_k=3 ограничивает шум, LLM prompt фильтрует.

---

## 7. Evaluation: синтетические кейсы вместо реальных

**Решение:** 42 тестовых вопроса, написанных вручную (5 категорий).

**Альтернативы:** Реальные вопросы от пользователей, LLM-generated test set.

**Почему:**
- Нет реальных пользователей на этапе MVP
- Ручные вопросы позволяют контролировать покрытие категорий и edge cases
- Включены paraphrased-версии (проверка semantic search), cross-doc (проверка multi-source), out-of-scope (проверка guardrails)

**Trade-off:** Синтетические кейсы не отражают реальное распределение вопросов. На pilot-этапе нужно собрать реальные запросы и обновить eval set.
