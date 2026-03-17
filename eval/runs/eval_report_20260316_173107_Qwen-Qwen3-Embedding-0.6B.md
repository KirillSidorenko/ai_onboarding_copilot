# Evaluation Report: AI Onboarding Copilot

**Дата:** 2026-03-16 17:32
**Тестовых вопросов:** 14
**Test file:** eval/regression_questions.csv
**Модель:** deepseek-chat
**Embedding:** Qwen/Qwen3-Embedding-0.6B
**Vector Store:** ChromaDB (cosine similarity)
**Settings SHA-256:** `b9bbaa1574d3...`
**Source config SHA-256:** `63c91f8df5f5...`
**Test set SHA-256:** `7fd4b562bea0...`

---

## Snapshot Files

- [run_metadata_20260316_173107_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260316_173107_Qwen-Qwen3-Embedding-0.6B.json)
- [settings_20260316_173107_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/settings_20260316_173107_Qwen-Qwen3-Embedding-0.6B.json)
- [source_config_20260316_173107_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/source_config_20260316_173107_Qwen-Qwen3-Embedding-0.6B.json)
- [test_questions_20260316_173107_Qwen-Qwen3-Embedding-0.6B.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/test_questions_20260316_173107_Qwen-Qwen3-Embedding-0.6B.csv)

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **100.0%** | ≥90% |
| Escalation precision | **0.0%** | ≥90% |
| Escalation recall | **0.0%** | 100% |
| Avg keyword match | **94.0%** | ≥80% |
| Avg retrieval score | **100.0%** | ≥80% |
| Avg citation score | **100.0%** | ≥80% |
| Answer quality rate | **100.0%** | ≥80% |
| Retrieval match rate | **100.0%** | ≥80% |
| Citation match rate | **100.0%** | ≥80% |
| Strict pass rate | **100.0%** | ≥75% |
| Avg processing time | **24957 ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| regression_customer_onboarding | 2 | 100% | 100% | 100% | 100% | 100% |
| regression_glossary | 8 | 100% | 94% | 100% | 100% | 100% |
| regression_handoff | 2 | 100% | 83% | 100% | 100% | 100% |
| regression_quality_vs_selfcheck | 2 | 100% | 100% | 100% | 100% | 100% |

---

## Методология

- **Тестовый набор:** 14 вопросов, категории: regression_customer_onboarding, regression_glossary, regression_handoff, regression_quality_vs_selfcheck
- **Keyword matching:** прямое и fuzzy-сопоставление ожидаемых ключевых слов/фраз
- **Escalation check:** бинарное сравнение expected vs actual needs_escalation
- **Retrieval coverage:** проверка, нашёлся ли ожидаемый документ в retrieval sources
- **Citation coverage:** проверка, сослался ли финальный ответ на ожидаемый документ
- **Strict pass:** для answerable-вопросов требует content pass + retrieval match + citation match + корректную escalation
- **Failure types:** `retrieval_miss`, `citation_drift`, `answer_semantic_gap`, `strict_keyword_miss`

## Ограничения

- Синтетический тестовый набор (не реальные вопросы пользователей)
- Даже fuzzy keyword matching остаётся прокси-метрикой и не заменяет ручной review
- Нет ручной проверки hallucination (требует human review)
- Для специальных regression-сценариев можно использовать `EVAL_TEST_FILE=eval/regression_questions.csv`
