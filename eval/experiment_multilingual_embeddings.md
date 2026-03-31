# Multilingual Embedding Experiment

## Статус

Эксперимент завершён. Документ оставлен как summary перехода от ранних baseline-моделей к текущему retrieval baseline проекта.

## Что сравнивали

Целью было поменять только embedding layer и проверить, как это влияет на русскоязычный retrieval без изменения:

- источников;
- prompt;
- LLM;
- retrieval thresholds;
- eval set.

## История перехода

### Шаг 1. Ранний baseline

- `all-MiniLM-L6-v2`
- слабое качество на русских формулировках;
- много ложных эскалаций и потерянных документов.

### Шаг 2. Multilingual baseline

- `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- заметный прирост на русских и translit-запросах;
- первый устойчивый сигнал, что bottleneck был именно в embeddings.

### Шаг 3. Текущий baseline

- `Qwen/Qwen3-Embedding-0.6B`
- query-side protocol: `prompt_name="query"`
- именно этот слой стал основой текущего лучшего полного eval-run.

## Почему эксперимент был важен

Он показал два продуктавых вывода:

1. качество ответов в этом проекте определяется retrieval намного сильнее, чем “силой LLM”;
2. для русскоязычного onboarding-контента нельзя без проверки опираться на англоязычные baseline embeddings.

## Итог

После перехода на `Qwen/Qwen3-Embedding-0.6B` и последующих доработок retrieval/citation logic проект пришёл к текущему demo baseline:

- `93.7% strict pass`
- `94.9% retrieval match`
- `93.7% citation match`

## Связанные артефакты

- текущий baseline: [baseline_2026-03-17_Qwen-Qwen3-Embedding-0.6B.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/baseline_2026-03-17_Qwen-Qwen3-Embedding-0.6B.md)
- история качества: [quality_history.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/quality_history.md)
- последний полный отчёт: [eval_report.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/eval_report.md)
