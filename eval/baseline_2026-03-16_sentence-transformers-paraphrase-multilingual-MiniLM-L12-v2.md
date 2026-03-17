# Baseline Snapshot: 2026-03-16

## Run Identity

- **Дата:** `2026-03-16 13:00:21`
- **LLM:** `deepseek-chat`
- **Embedding model:** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- **Vector store:** `ChromaDB`
- **Eval set size:** `87` вопросов
- **Archive results:** [eval_results_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_results_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.csv)
- **Archive report:** [eval_report_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_report_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.md)
- **Run metadata:** [run_metadata_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json)

## Source Configuration

Текущий baseline зафиксирован на конфигурации:

- `Google Docs`: включён, `4` seed-документа
- `Kaiten`: включён, `2` доски: `1696476` и `1696856`
- `Yandex Wiki`: включён, `8` seed-страниц

## Headline Metrics

| Метрика | Значение |
|---------|----------|
| Escalation accuracy | `77.0%` |
| Escalation precision | `28.6%` |
| Escalation recall | `100.0%` |
| Avg keyword score | `66.9%` |
| Avg retrieval score | `75.3%` |
| Avg citation score | `73.0%` |
| Answer quality rate | `63.3%` |
| Retrieval match rate | `73.4%` |
| Citation match rate | `70.9%` |
| Strict pass rate | `58.2%` |
| Avg processing time | `9024 ms` |

## Category Breakdown

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| `direct_faq` | 20 | `75%` | `69%` | `90%` | `80%` | `65%` |
| `paraphrase` | 4 | `75%` | `58%` | `50%` | `50%` | `50%` |
| `glossary` | 8 | `75%` | `54%` | `38%` | `38%` | `25%` |
| `term_alias` | 22 | `45%` | `45%` | `50%` | `50%` | `45%` |
| `typo_alias` | 1 | `100%` | `100%` | `100%` | `100%` | `100%` |
| `out_of_scope` | 8 | `100%` | `100%` | `100%` | `100%` | `0%` |
| `cross_doc` | 2 | `100%` | `75%` | `25%` | `25%` | `50%` |
| `kaiten_support` | 6 | `100%` | `92%` | `100%` | `100%` | `100%` |
| `kaiten_onboarding` | 6 | `100%` | `96%` | `100%` | `100%` | `100%` |
| `wiki_handoffs` | 2 | `100%` | `0%` | `100%` | `100%` | `0%` |
| `wiki_incident` | 2 | `100%` | `100%` | `100%` | `100%` | `100%` |
| `wiki_quality` | 2 | `100%` | `67%` | `100%` | `100%` | `50%` |
| `wiki_kb` | 2 | `100%` | `33%` | `100%` | `100%` | `0%` |
| `wiki_customer_onboarding` | 2 | `100%` | `100%` | `100%` | `100%` | `100%` |

## Interpretation

### What This Baseline Says

- Система уже хорошо покрывает прикладные сценарии по `Kaiten` и большую часть Yandex Wiki, но всё ещё нестабильна на `glossary`, `term_alias` и `cross_doc`.
- Retrieval стал устойчивее, чем на старых baseline, но по wiki-категориям видно, что часть промахов уже не retrieval-level, а answer formulation / keyword-level.
- Текущий baseline достаточно сильный, чтобы сравнивать с более тяжёлой retrieval-oriented embedding model.

### Primary Bottlenecks

1. **Glossary / term alias understanding**
   - `glossary strict pass = 25%`
   - `term_alias strict pass = 45%`
   - Интерпретация: система по-прежнему слабо держит часть русских алиасов и терминов из глоссария.

2. **Cross-document reasoning**
   - `cross_doc retrieval = 25%`
   - Интерпретация: retrieval плохо собирает несколько документов в один устойчивый контекст.

3. **False escalations**
   - `Escalation precision = 28.6%`
   - `Escalation recall = 100%`
   - Интерпретация: guardrail по-прежнему слишком консервативен.

4. **Wiki answer wording**
   - `wiki_handoffs strict pass = 0%`
   - `wiki_kb strict pass = 0%`
   - Интерпретация: документы находятся, но ответы не всегда попадают в ожидаемую формулировку.

## How To Use This Baseline

- Этот snapshot считать **официальным baseline перед переходом на Qwen3-Embedding-0.6B**.
- Следующий эксперимент должен менять только embedding model и embedding protocol.
- Сравнивать в первую очередь:
  - `strict_pass_rate`
  - `retrieval_match_rate`
  - `citation_match_rate`
  - `glossary`
  - `term_alias`
  - `wiki_*`

## Notes

- `out_of_scope strict pass = 0%` остаётся артефактом текущей агрегации метрики, а не признаком провала отказов.
- Этот baseline supersedes более ранний baseline от `2026-03-13`, потому что состав источников и eval set уже изменились.
