# Roadmap: AI Onboarding Copilot

## Now (v1.0 — built and evaluated)

**Цель:** работающий RAG-pipeline с multi-source KB, evaluation и demo

- [x] Discovery: as-is процесс онбординга, боли новичков и тимлидов
- [x] PM artifacts: PRD, roadmap, PM notes, process as-is/to-be
- [x] Knowledge base: контент в Google Docs (FAQ, глоссарий, регламенты, гайды)
- [x] Multi-source loaders: Google Docs API, Kaiten API, Yandex Wiki API
- [x] Ingestion pipeline: load → chunk by H2 → embed → ChromaDB
- [x] Retrieval: cosine similarity search, top-3, threshold filtering
- [x] RAG pipeline: retrieve → augment prompt → DeepSeek V3 → parse JSON
- [x] Grounded prompting: ответы только по источникам, ссылки, confidence
- [x] Escalation logic: low confidence / no retrieval → human handoff
- [x] CSV logging: timestamp, question, answer, confidence, sources, escalation
- [x] Streamlit chat UI: chat, source citations, confidence indicator, gap sidebar
- [x] Evaluation set (базовый набор + Kaiten-based кейсы)
- [x] Eval run + report
- [x] Demo script + case write-up

**Текущее состояние:** Google Docs и Kaiten подключены как live-источники. Kaiten seeded двумя рабочими досками (`Тикеты поддержки`, `Онбоардинг новичков`). Yandex Wiki остаётся отложенным источником.

**Один LLM (DeepSeek V3), три источника знаний, grounded answers, human-in-the-loop escalation.**

## Next (v1.1 / pilot hardening)

**Цель:** довести до состояния controlled pilot в реальной команде

- [ ] Автоматизировать re-seed и регулярную синхронизацию Kaiten-карточек в KB
- [ ] Подключить Yandex Wiki (политики, процедуры)
- [ ] Feedback loop: кнопки "полезно / не полезно" в Streamlit
- [ ] Re-ranking: cross-encoder для улучшения retrieval precision
- [ ] Chunk overlap tuning по результатам eval (cross-doc вопросы)
- [ ] Prompt iteration по результатам hallucination analysis
- [ ] Gap analysis dashboard: автоматический отчёт по эскалированным вопросам
- [ ] Controlled pilot на реальной CS-команде (5-10 человек)
- [ ] Сбор NPS/CSAT от пользователей пилота

## Later (v2+)

**Цель:** масштабирование и продуктизация

- Автоматический re-ingest при обновлении документов (webhook / cron)
- Slack / Telegram интеграция (бот в рабочих чатах)
- Multi-language auto-detect (RU/EN)
- Персонализированные onboarding-пути по роли (CS, Ops, Sales)
- Admin panel: управление KB, просмотр логов, настройка промптов
- Fine-tuning embedding model на доменных данных
- A/B testing промптов
- Analytics dashboard: тренды вопросов, покрытие KB, время ответа
- RAGAS automated evaluation в CI/CD
- Интеграция с HR-системами (автоматический онбординг-трек)
