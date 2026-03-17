# Baseline Snapshot: 2026-03-17 (Qwen Final Demo Baseline)

## Run Identity

- **Дата:** `2026-03-17 16:05:38`
- **LLM:** `deepseek-chat`
- **Embedding model:** `Qwen/Qwen3-Embedding-0.6B`
- **Vector store:** `ChromaDB`
- **Eval set size:** `87` вопросов
- **Archive results:** [eval_results_20260317_160538_Qwen-Qwen3-Embedding-0.6B.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_results_20260317_160538_Qwen-Qwen3-Embedding-0.6B.csv)
- **Archive report:** [eval_report_20260317_160538_Qwen-Qwen3-Embedding-0.6B.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_report_20260317_160538_Qwen-Qwen3-Embedding-0.6B.md)
- **Run metadata:** [run_metadata_20260317_160538_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260317_160538_Qwen-Qwen3-Embedding-0.6B.json)

## Source Configuration

- `Google Docs`: включён, `4` seed-документа
- `Kaiten`: включён, `2` доски
- `Yandex Wiki`: включён, `8` seed-страниц

## Headline Metrics

| Метрика | Значение |
|---------|----------|
| Escalation accuracy | `100.0%` |
| Escalation precision | `100.0%` |
| Escalation recall | `100.0%` |
| Avg keyword score | `94.3%` |
| Avg retrieval score | `95.4%` |
| Avg citation score | `93.7%` |
| Answer quality rate | `98.7%` |
| Retrieval match rate | `94.9%` |
| Citation match rate | `93.7%` |
| Strict pass rate | `93.7%` |
| Avg processing time | `5897 ms` |

## Failure Profile

- `citation_drift`: `1`
- `retrieval_miss`: `4`

## Category Breakdown

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| `direct_faq` | 20 | `100%` | `98%` | `95%` | `90%` | `90%` |
| `paraphrase` | 4 | `100%` | `92%` | `75%` | `75%` | `75%` |
| `glossary` | 8 | `100%` | `100%` | `100%` | `100%` | `100%` |
| `term_alias` | 22 | `100%` | `97%` | `100%` | `100%` | `100%` |
| `typo_alias` | 1 | `100%` | `100%` | `100%` | `100%` | `100%` |
| `out_of_scope` | 8 | `100%` | `100%` | `100%` | `100%` | `0%` |
| `cross_doc` | 2 | `100%` | `100%` | `50%` | `25%` | `50%` |
| `kaiten_support` | 6 | `100%` | `92%` | `100%` | `100%` | `100%` |
| `kaiten_onboarding` | 6 | `100%` | `79%` | `83%` | `83%` | `83%` |
| `wiki_handoffs` | 2 | `100%` | `83%` | `100%` | `100%` | `100%` |
| `wiki_incident` | 2 | `100%` | `100%` | `100%` | `100%` | `100%` |
| `wiki_quality` | 2 | `100%` | `100%` | `100%` | `100%` | `100%` |
| `wiki_kb` | 2 | `100%` | `67%` | `100%` | `100%` | `100%` |
| `wiki_customer_onboarding` | 2 | `100%` | `67%` | `100%` | `100%` | `100%` |

## Interpretation

### What This Baseline Says

- Это лучший полный eval-run проекта на текущем стеке.
- После перехода на `Qwen/Qwen3-Embedding-0.6B` и двух итераций retrieval/citation tuning система стала устойчивой на single-source onboarding-вопросах.
- `glossary` и `term_alias`, которые раньше были основным bottleneck, теперь закрыты на `100% strict pass`.
- Guardrails ведут себя корректно: на полном eval нет ложных и пропущенных эскалаций.

### Delta vs Previous Full Qwen Baseline

Сравнение с предыдущим полным baseline: [baseline_2026-03-16_Qwen-Qwen3-Embedding-0.6B.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/baseline_2026-03-16_Qwen-Qwen3-Embedding-0.6B.md#L1)

| Метрика | Было | Стало | Delta |
|---------|------|-------|-------|
| Strict pass rate | `82.3%` | `93.7%` | `+11.4 п.п.` |
| Answer quality rate | `92.4%` | `98.7%` | `+6.3 п.п.` |
| Retrieval match rate | `89.9%` | `94.9%` | `+5.0 п.п.` |
| Citation match rate | `83.5%` | `93.7%` | `+10.2 п.п.` |
| Avg keyword score | `90.9%` | `94.3%` | `+3.4 п.п.` |
| Avg processing time | `10259 ms` | `5897 ms` | `-4362 ms` |

### Remaining Bottlenecks

1. **Cross-document synthesis**
   - `cross_doc strict pass = 50%`
   - Интерпретация: система хорошо отвечает по одному документу, но всё ещё нестабильна, когда ответ требует собрать факты из нескольких источников.

2. **Paraphrase robustness**
   - `paraphrase strict pass = 75%`
   - Интерпретация: смысловые перефразировки уже обрабатываются неплохо, но это ещё не уровень “безоговорочно production-ready”.

3. **Kaiten onboarding edge cases**
   - `kaiten_onboarding strict pass = 83%`
   - Интерпретация: operational карточки по-прежнему немного хрупче, чем canonical docs/wiki.

## Portfolio Readiness

- Для **портфолио и demo-case** проект уже выглядит сильным:
  - multi-source ingestion
  - измеримый A/B по embeddings
  - финальный полный eval с `93.7% strict pass`
  - явная история инженерных улучшений retrieval и citation
- Для **production claim** ещё рано: остаются `cross_doc` и часть `paraphrase` кейсов.

## Notes

- Строка `Download complete: 0.00B ...` остаётся косметическим артефактом progress bar, а не ошибкой run-а.
- Этот baseline supersedes [baseline_2026-03-16_Qwen-Qwen3-Embedding-0.6B.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/baseline_2026-03-16_Qwen-Qwen3-Embedding-0.6B.md#L1) как основной reference point проекта.
