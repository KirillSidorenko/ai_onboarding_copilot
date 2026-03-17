# Evaluation Report: AI Onboarding Copilot

**Дата:** 2026-03-16 16:24
**Тестовых вопросов:** 6
**Test file:** eval/regression_questions.csv
**Модель:** deepseek-chat
**Embedding:** Qwen/Qwen3-Embedding-0.6B
**Vector Store:** ChromaDB (cosine similarity)
**Settings SHA-256:** `96e84cf193ed...`
**Source config SHA-256:** `63c91f8df5f5...`
**Test set SHA-256:** `bdfe0d782f7c...`

---

## Snapshot Files

- [run_metadata_20260316_162326_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260316_162326_Qwen-Qwen3-Embedding-0.6B.json)
- [settings_20260316_162326_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/settings_20260316_162326_Qwen-Qwen3-Embedding-0.6B.json)
- [source_config_20260316_162326_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/source_config_20260316_162326_Qwen-Qwen3-Embedding-0.6B.json)
- [test_questions_20260316_162326_Qwen-Qwen3-Embedding-0.6B.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/test_questions_20260316_162326_Qwen-Qwen3-Embedding-0.6B.csv)

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **100.0%** | ≥90% |
| Escalation precision | **0.0%** | ≥90% |
| Escalation recall | **0.0%** | 100% |
| Avg keyword match | **77.8%** | ≥80% |
| Avg retrieval score | **83.3%** | ≥80% |
| Avg citation score | **83.3%** | ≥80% |
| Answer quality rate | **83.3%** | ≥80% |
| Retrieval match rate | **83.3%** | ≥80% |
| Citation match rate | **83.3%** | ≥80% |
| Strict pass rate | **83.3%** | ≥75% |
| Avg processing time | **12506 ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| regression_customer_onboarding | 2 | 100% | 100% | 100% | 100% | 100% |
| regression_handoff | 2 | 100% | 83% | 100% | 100% | 100% |
| regression_quality_vs_selfcheck | 2 | 100% | 50% | 50% | 50% | 50% |


## Классификация провалов

| Тип | Кол-во |
|-----|--------|
| retrieval_miss | 1 |

---

## Ошибки и проблемы (1)

| Вопрос | Категория | Тип | Chosen citation | Retrieval docs | Проблема |
|--------|-----------|-----|-----------------|----------------|----------|
| Что проверить перед первым самостоятельным ответом... | regression_quality_vs_selfcheck | retrieval_miss | Quality review клиентских ответов | Quality review клиентских ответов; Playbook онбординга клиента; Handoff между сменами и владельцами кейсов | keywords missed: sla; severity; #cs-qa; retrieval missed: Что проверить перед первым самостоятельным ответом клиенту; citation missed: Что проверить перед первым самостоятельным ответом клиенту |

---

## Методология

- **Тестовый набор:** 6 вопросов, категории: regression_customer_onboarding, regression_handoff, regression_quality_vs_selfcheck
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
