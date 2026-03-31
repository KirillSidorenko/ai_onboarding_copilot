# Roadmap: AI Onboarding Copilot

## Now

**Статус:** core prototype собран и задокументирован.

- [x] Chat UI для пользователей с citations, confidence и gap sidebar
- [x] Admin UI для управления источниками и refresh lifecycle
- [x] `active/draft` source registry
- [x] Multi-source loaders: Google Docs / Drive, Kaiten, Yandex Wiki
- [x] Refresh queue, scheduler и maintenance-state чата
- [x] Ingestion с атомарным переключением active Chroma collection
- [x] Retrieval с document-aware ranking и deterministic source reconciliation
- [x] Eval harness на `87` вопросах
- [x] Baseline snapshots, quality history и demo script
- [x] PM-артефакты и portfolio write-up

**Актуальный результат:** проект уже выглядит как цельный demo и learning artifact, а не как “одноразовый ноутбук с RAG”.

## Next

**Фокус:** довести текущую архитектуру до pilot-ready состояния.

- [ ] Усилить `cross_doc` ответы через evidence aggregation / reranking
- [ ] Расширить regression-набор под paraphrase и multi-source cases
- [ ] Добавить feedback-кнопки `полезно / не полезно` в chat UI
- [ ] Показать gap analytics в админке более явно, чем просто sidebar/log
- [ ] Упростить bootstrap первого запуска и runbook для refresh
- [ ] Провести controlled pilot на небольшой команде

## Later

**Фокус:** продуктивизация и масштабирование.

- [ ] Slack / Telegram интерфейс поверх того же runtime
- [ ] Более надёжное хранилище для registry, refresh state и query logs
- [ ] Webhook/event-driven refresh вместо локального interval scheduler
- [ ] Role-based onboarding paths
- [ ] A/B testing prompt and retrieval strategies
- [ ] Расширенная аналитика по coverage KB, latency и user feedback
