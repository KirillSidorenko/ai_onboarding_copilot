# Evaluation Report: AI Onboarding Copilot

**Дата:** 2026-03-16 16:20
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

- [run_metadata_20260316_161901_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260316_161901_Qwen-Qwen3-Embedding-0.6B.json)
- [settings_20260316_161901_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/settings_20260316_161901_Qwen-Qwen3-Embedding-0.6B.json)
- [source_config_20260316_161901_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/source_config_20260316_161901_Qwen-Qwen3-Embedding-0.6B.json)
- [test_questions_20260316_161901_Qwen-Qwen3-Embedding-0.6B.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/test_questions_20260316_161901_Qwen-Qwen3-Embedding-0.6B.csv)

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **83.3%** | ≥90% |
| Escalation precision | **0.0%** | ≥90% |
| Escalation recall | **0.0%** | 100% |
| Avg keyword match | **77.8%** | ≥80% |
| Avg retrieval score | **100.0%** | ≥80% |
| Avg citation score | **100.0%** | ≥80% |
| Answer quality rate | **83.3%** | ≥80% |
| Retrieval match rate | **100.0%** | ≥80% |
| Citation match rate | **100.0%** | ≥80% |
| Strict pass rate | **66.7%** | ≥75% |
| Avg processing time | **11838 ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| regression_customer_onboarding | 2 | 100% | 100% | 100% | 100% | 100% |
| regression_handoff | 2 | 50% | 67% | 100% | 100% | 0% |
| regression_quality_vs_selfcheck | 2 | 100% | 67% | 100% | 100% | 100% |


## Классификация провалов

| Тип | Кол-во |
|-----|--------|
| answer_semantic_gap | 1 |
| strict_keyword_miss | 1 |

---

## Ошибки и проблемы (2)

| Вопрос | Категория | Тип | Chosen citation | Retrieval docs | Проблема |
|--------|-----------|-----|-----------------|----------------|----------|
| Что обязательно должно быть в handoff между сменам... | regression_handoff | answer_semantic_gap | Handoff между сменами и владельцами кейсов | Handoff между сменами и владельцами кейсов; Playbook онбординга клиента; Quality review клиентских ответов; Коммуникация с клиентом во время инцидента | keywords missed: следующ шаг; обещан |
| В каких случаях handoff нельзя откладывать до завт... | regression_handoff | strict_keyword_miss | Handoff между сменами и владельцами кейсов; SLA, severity и эскалации | Handoff между сменами и владельцами кейсов; SLA, severity и эскалации; Коммуникация с клиентом во время инцидента; Playbook онбординга клиента | esc: ожидалось False, получено True |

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
