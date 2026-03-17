# Baseline Snapshot: 2026-03-13

## Run Identity

- **Дата:** 2026-03-13 18:05:58
- **LLM:** `deepseek-chat`
- **Embedding model:** `all-MiniLM-L6-v2`
- **Vector store:** `ChromaDB`
- **Eval set size:** `77` вопросов
- **Archive results:** [eval_results_20260313_180558_all-MiniLM-L6-v2.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_results_20260313_180558_all-MiniLM-L6-v2.csv)
- **Archive report:** [eval_report_20260313_180558_all-MiniLM-L6-v2.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_report_20260313_180558_all-MiniLM-L6-v2.md)

## Source Configuration

Текущий baseline зафиксирован на конфигурации:

- `Google Docs`: включён, 4 seed-документа из [source_config.json](/Users/sidorenko/Documents/ai_onboarding_copilot/sources/source_config.json)
- `Kaiten`: включён, 2 доски: `1696476` и `1696856`
- `Yandex Wiki`: выключен

## Headline Metrics

| Метрика | Значение |
|---------|----------|
| Escalation accuracy | `58.4%` |
| Escalation precision | `20.0%` |
| Escalation recall | `100.0%` |
| Avg keyword score | `51.5%` |
| Avg retrieval score | `70.8%` |
| Avg citation score | `65.6%` |
| Answer quality rate | `46.4%` |
| Retrieval match rate | `68.1%` |
| Citation match rate | `62.3%` |
| Strict pass rate | `42.0%` |
| Avg processing time | `17759 ms` |

## Category Breakdown

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| `direct_faq` | 20 | `65%` | `48%` | `75%` | `70%` | `40%` |
| `paraphrase` | 4 | `25%` | `38%` | `50%` | `50%` | `25%` |
| `glossary` | 8 | `50%` | `25%` | `62%` | `62%` | `25%` |
| `term_alias` | 22 | `36%` | `32%` | `64%` | `50%` | `32%` |
| `typo_alias` | 1 | `100%` | `100%` | `100%` | `100%` | `100%` |
| `out_of_scope` | 8 | `100%` | `100%` | `100%` | `100%` | `0%` |
| `cross_doc` | 2 | `50%` | `100%` | `25%` | `25%` | `50%` |
| `kaiten_support` | 6 | `67%` | `58%` | `67%` | `67%` | `67%` |
| `kaiten_onboarding` | 6 | `83%` | `83%` | `83%` | `83%` | `83%` |

## Interpretation

### What This Baseline Says

- Система надёжно отказывает на `out_of_scope`, но делает слишком много ложных эскалаций на answerable-вопросах.
- Retrieval уже не “сломанный”, но остаётся узким местом для `glossary`, `term_alias`, `paraphrase` и особенно `cross_doc`.
- Добавление Kaiten улучшило покрытие именно для рабочих сценариев по поддержке и онбордингу:
  - `kaiten_support`: `strict pass = 67%`
  - `kaiten_onboarding`: `strict pass = 83%`
- Главный слабый участок для следующего эксперимента с embedding model: русские алиасы и транслитерация терминов.

### Primary Bottlenecks

1. **False escalations**
   - `Escalation precision = 20%`
   - `Escalation recall = 100%`
   - Интерпретация: guardrail слишком консервативен и часто эскалирует даже тогда, когда нужный контекст уже найден.

2. **Glossary / term alias understanding**
   - `glossary strict pass = 25%`
   - `term_alias strict pass = 32%`
   - Интерпретация: модель и/или retrieval слабо держат русский вариант англоязычных терминов.

3. **Cross-document reasoning**
   - `cross_doc retrieval = 25%`
   - Интерпретация: текущий retrieval плохо собирает несколько документов в один устойчивый контекст.

4. **Latency**
   - `17759 ms` в среднем
   - Интерпретация: baseline заметно медленнее целевого `<10 сек`, особенно для eval-run с большим числом запросов.

## How To Use This Baseline

- Этот snapshot считать **официальным baseline перед сменой embedding model**.
- Следующий эксперимент должен менять только embedding model и переиндексировать ту же KB.
- Сравнивать в первую очередь:
  - `term_alias`
  - `glossary`
  - `paraphrase`
  - `retrieval_match_rate`
  - `strict_pass_rate`

## Notes

- `out_of_scope strict pass = 0%` не означает, что система плохо отказывает. Это артефакт текущего способа агрегации категории, где `strict_pass` осмыслен в первую очередь для answerable-вопросов.
- Этот baseline не следует сравнивать с более ранними прогонами на одном только Google Docs: состав источников уже изменился.
