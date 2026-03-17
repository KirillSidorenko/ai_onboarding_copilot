# Eval Quality History

Этот документ фиксирует, как менялось качество RAG-пайплайна по мере развития проекта. Источник данных — архивные полные eval-run'ы на основном наборе [test_questions.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/test_questions.csv).

## Артефакты

- Сводная таблица метрик: [metrics_history.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/metrics_history.csv)
- Актуальный baseline: [baseline_2026-03-17_Qwen-Qwen3-Embedding-0.6B.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/baseline_2026-03-17_Qwen-Qwen3-Embedding-0.6B.md#L1)
- Генератор истории: [generate_eval_history.py](/Users/sidorenko/Documents/ai_onboarding_copilot/scripts/generate_eval_history.py)

## Графики

![Quality trend](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/plots/quality_trend.svg)

![Retrieval trend](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/plots/retrieval_trend.svg)

![Guardrails trend](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/plots/ops_trend.svg)

![Latency trend](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/plots/latency_trend.svg)

## Вехи

| Milestone | Run | Что изменилось | Ключевой эффект |
|-----------|-----|----------------|-----------------|
| `M1` | `2026-03-13 17:30` | Первый baseline на `all-MiniLM-L6-v2`, ранний eval set | Низкий `strict pass`, частые лишние эскалации |
| `M2` | `2026-03-13 18:05` | Расширение KB, baseline на `77` вопросах | Метрики просели из-за более реалистичного состава источников |
| `M3` | `2026-03-13 19:08` | Переход на `paraphrase-multilingual-MiniLM-L12-v2` | Сильный прирост на русских формулировках и Kaiten-сценариях |
| `M4` | `2026-03-16 13:00` | Добавлен Yandex Wiki, новый baseline на `87` вопросах | Система стала полезнее, но wiki и glossary оставались нестабильными |
| `M5` | `2026-03-16 15:29` | Первый полный run на `Qwen/Qwen3-Embedding-0.6B` | Сильный прирост retrieval и guardrails, но wiki ещё шумел |
| `M6` | `2026-03-16 15:54` | Стабилизация Qwen-run на полном eval | Дополнительный прирост без смены KB |
| `M7` | `2026-03-16 16:36` | Retrieval diversification + canonical source reconciliation | `strict pass` вышел на `82.3%`, wiki-сценарии стали стабильными |
| `M8` | `2026-03-17 16:05` | Definition-aware routing + glossary/source tuning | `strict pass` вырос до `93.7%`, `glossary` и `term_alias` закрыты на `100%` |

## Короткий вывод

- Самый большой качественный скачок дали три вещи: мультиязычные embeddings, затем переход на Qwen, и потом definition-aware retrieval/citation tuning.
- После последней итерации `glossary` и `term_alias` перестали быть основным bottleneck; оставшиеся слабые места теперь сосредоточены в `cross_doc`, `paraphrase` и части `kaiten_onboarding`.
- Для обновления этой страницы и SVG-графиков достаточно заново запустить:

```bash
uv run python scripts/generate_eval_history.py
```
