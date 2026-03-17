# Baseline Snapshot: 2026-03-16 (Qwen + Retrieval/Citation Fixes)

## Run Identity

- **Дата:** `2026-03-16 16:36:00`
- **LLM:** `deepseek-chat`
- **Embedding model:** `Qwen/Qwen3-Embedding-0.6B`
- **Vector store:** `ChromaDB`
- **Eval set size:** `87` вопросов
- **Archive results:** [eval_results_20260316_163600_Qwen-Qwen3-Embedding-0.6B.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_results_20260316_163600_Qwen-Qwen3-Embedding-0.6B.csv)
- **Archive report:** [eval_report_20260316_163600_Qwen-Qwen3-Embedding-0.6B.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_report_20260316_163600_Qwen-Qwen3-Embedding-0.6B.md)
- **Run metadata:** [run_metadata_20260316_163600_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260316_163600_Qwen-Qwen3-Embedding-0.6B.json)

## Source Configuration

Текущий baseline зафиксирован на конфигурации:

- `Google Docs`: включён, `4` seed-документа
- `Kaiten`: включён, `2` доски
- `Yandex Wiki`: включён, `8` seed-страниц

## Headline Metrics

| Метрика | Значение |
|---------|----------|
| Escalation accuracy | `95.4%` |
| Escalation precision | `66.7%` |
| Escalation recall | `100.0%` |
| Avg keyword score | `90.9%` |
| Avg retrieval score | `89.7%` |
| Avg citation score | `83.9%` |
| Answer quality rate | `92.4%` |
| Retrieval match rate | `89.9%` |
| Citation match rate | `83.5%` |
| Strict pass rate | `82.3%` |
| Avg processing time | `10259 ms` |

## Category Breakdown

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| `direct_faq` | 20 | `100%` | `99%` | `95%` | `90%` | `90%` |
| `paraphrase` | 4 | `100%` | `92%` | `75%` | `75%` | `75%` |
| `glossary` | 8 | `88%` | `88%` | `75%` | `38%` | `38%` |
| `term_alias` | 22 | `86%` | `84%` | `86%` | `82%` | `82%` |
| `typo_alias` | 1 | `100%` | `100%` | `100%` | `100%` | `100%` |
| `out_of_scope` | 8 | `100%` | `100%` | `100%` | `100%` | `0%` |
| `cross_doc` | 2 | `100%` | `100%` | `50%` | `50%` | `100%` |
| `kaiten_support` | 6 | `100%` | `96%` | `100%` | `100%` | `100%` |
| `kaiten_onboarding` | 6 | `100%` | `79%` | `83%` | `83%` | `83%` |
| `wiki_handoffs` | 2 | `100%` | `83%` | `100%` | `100%` | `100%` |
| `wiki_incident` | 2 | `100%` | `100%` | `100%` | `100%` | `100%` |
| `wiki_quality` | 2 | `100%` | `100%` | `100%` | `100%` | `100%` |
| `wiki_kb` | 2 | `100%` | `50%` | `100%` | `100%` | `50%` |
| `wiki_customer_onboarding` | 2 | `100%` | `100%` | `100%` | `100%` | `100%` |

## Interpretation

### What This Baseline Says

- Это первый baseline, где `Qwen/Qwen3-Embedding-0.6B` сочетается не только с новой embedding model, но и с retrieval diversification, document-aware reranking и deterministic source reconciliation.
- Wiki-сценарии, которые раньше были нестабильными, теперь в целом закрыты: `wiki_handoffs`, `wiki_quality` и `wiki_customer_onboarding` дошли до `100% strict pass`.
- Система впервые вышла выше целевого порога PRD по `strict_pass_rate` и `answer_quality_rate`.

### Delta vs Previous Full Qwen Run

Сравнение с предыдущим полным Qwen-run: [eval_report_20260316_152929_Qwen-Qwen3-Embedding-0.6B.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_report_20260316_152929_Qwen-Qwen3-Embedding-0.6B.md)

| Метрика | Было | Стало | Delta |
|---------|------|-------|-------|
| Strict pass rate | `69.6%` | `82.3%` | `+12.7 п.п.` |
| Answer quality rate | `74.7%` | `92.4%` | `+17.7 п.п.` |
| Avg keyword score | `76.4%` | `90.9%` | `+14.5 п.п.` |
| Retrieval match rate | `88.6%` | `89.9%` | `+1.3 п.п.` |
| Citation match rate | `81.0%` | `83.5%` | `+2.5 п.п.` |
| Escalation precision | `61.5%` | `66.7%` | `+5.2 п.п.` |

### Remaining Bottlenecks

1. **Glossary / canonical glossary citation**
   - `glossary strict pass = 38%`
   - `glossary citation = 38%`
   - Интерпретация: часть терминов всё ещё уходит в соседние operational/policy документы вместо глоссария.

2. **Kaiten onboarding operational cards**
   - `kaiten_onboarding strict pass = 83%`
   - Интерпретация: canonical-source preference иногда конкурирует с узкоспециализированными Kaiten-карточками.

3. **Knowledge-base wording**
   - `wiki_kb strict pass = 50%` при `retrieval = 100%` и `citation = 100%`
   - Интерпретация: это уже не retrieval problem, а answer phrasing / eval expectation gap.

## How To Use This Baseline

- Этот snapshot считать **официальным baseline после Qwen migration и retrieval/source fixes**.
- Следующие эксперименты сравнивать уже с ним, а не с baseline от `13:00`.
- При следующей итерации смотреть в первую очередь:
  - `glossary`
  - `kaiten_onboarding`
  - распределение `failure_type`
  - `citation_drift` vs `retrieval_miss`

## Notes

- Строка `Download complete: 0.00B ...` в логе остаётся косметическим артефактом progress bar, а не ошибкой run-а.
- Этот baseline supersedes [baseline_2026-03-16_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/baseline_2026-03-16_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.md#L1) как основной reference point для дальнейших улучшений.
