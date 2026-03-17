# Multilingual Embedding Experiment Protocol

## Goal

Сравнить текущий baseline и мультиязычную embedding model так, чтобы менялась только одна переменная: `embedding.model`.

## Frozen Baseline

- **Baseline date:** `2026-03-16`
- **Baseline embedding:** `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- **Baseline snapshot:** [baseline_2026-03-16_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/baseline_2026-03-16_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.md)
- **Baseline archive results:** [eval_results_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_results_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.csv)
- **Baseline archive report:** [eval_report_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.md](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/eval_report_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.md)

## Candidate Model

Текущий следующий кандидат:

- `Qwen/Qwen3-Embedding-0.6B`

Почему именно она:

- мультиязычная;
- retrieval-oriented;
- сильнее baseline-кандидата по актуальным benchmark claims;
- поддерживает instruction-aware query encoding через `prompt_name="query"`.

## Invariants

Между baseline и candidate run нельзя менять:

- [sources/source_config.json](/Users/sidorenko/Documents/ai_onboarding_copilot/sources/source_config.json)
- [eval/test_questions.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/test_questions.csv)
- [config/prompts.md](/Users/sidorenko/Documents/ai_onboarding_copilot/config/prompts.md)
- LLM model и её temperature в [config/settings.json](/Users/sidorenko/Documents/ai_onboarding_copilot/config/settings.json)
- retrieval thresholds в [config/settings.json](/Users/sidorenko/Documents/ai_onboarding_copilot/config/settings.json)
- код `retrieval`, `copilot`, `eval_runner`

Допустимое изменение только одно:

- секция `embedding` в [config/settings.json](/Users/sidorenko/Documents/ai_onboarding_copilot/config/settings.json)

## Run Procedure

1. Обновить секцию `embedding` в [config/settings.json](/Users/sidorenko/Documents/ai_onboarding_copilot/config/settings.json):
   - `model = "Qwen/Qwen3-Embedding-0.6B"`
   - `query_encode_kwargs.prompt_name = "query"`
   - `document_encode_kwargs = {}`
2. Полностью переиндексировать базу знаний:

```bash
uv run python -m src.ingest
```

3. Прогнать тот же eval:

```bash
uv run python -m eval.eval_runner
```

4. Зафиксировать archive-файлы из `eval/runs/`.
5. Сравнить candidate run с baseline.

## Why Reindex Is Mandatory

Document embeddings и query embeddings должны быть созданы одной и той же моделью. Простая смена `config/settings.json` без повторного `src.ingest` делает эксперимент невалидным. Для Qwen query protocol применяется только на query side, но reindex всё равно обязателен из-за смены самой embedding model.

## Primary Comparison Metrics

Сравнивать в первую очередь:

- `strict_pass_rate`
- `retrieval_match_rate`
- `citation_match_rate`
- `avg_retrieval_score`
- `avg_citation_score`

И по категориям:

- `term_alias`
- `glossary`
- `paraphrase`
- `kaiten_support`
- `kaiten_onboarding`
- `wiki_*`

## Expected Outcome

Если гипотеза верна, Qwen должен прежде всего улучшить:

- русские варианты англоязычных терминов;
- транслитерацию вроде `кайтен`, `беклог`;
- paraphrase-вопросы на русском.
- сложные wiki-формулировки, где документ уже находится, но baseline слабо удерживает phrasing.

Она не обязана автоматически решить:

- `cross_doc`
- низкую `escalation precision`
- latency

## Reproducibility Notes

Каждый новый eval run теперь автоматически архивирует:

- `settings.json`
- `source_config.json`
- `test_questions.csv`
- `run_metadata_*.json`

Это значит, что сравнение можно повторить даже если позже конфиги изменятся.
