# Evaluation Report: AI Onboarding Copilot

**Дата:** 2026-03-16 17:23
**Тестовых вопросов:** 4
**Test file:** ../../../../tmp/eval_subset4.csv
**Модель:** deepseek-chat
**Embedding:** Qwen/Qwen3-Embedding-0.6B
**Vector Store:** ChromaDB (cosine similarity)
**Settings SHA-256:** `b9bbaa1574d3...`
**Source config SHA-256:** `63c91f8df5f5...`
**Test set SHA-256:** `d04497f2538e...`

---

## Snapshot Files

- [run_metadata_20260316_172310_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260316_172310_Qwen-Qwen3-Embedding-0.6B.json)
- [settings_20260316_172310_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/settings_20260316_172310_Qwen-Qwen3-Embedding-0.6B.json)
- [source_config_20260316_172310_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/source_config_20260316_172310_Qwen-Qwen3-Embedding-0.6B.json)
- [test_questions_20260316_172310_Qwen-Qwen3-Embedding-0.6B.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/test_questions_20260316_172310_Qwen-Qwen3-Embedding-0.6B.csv)

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **0.0%** | ≥90% |
| Escalation precision | **0.0%** | ≥90% |
| Escalation recall | **0.0%** | 100% |
| Avg keyword match | **0.0%** | ≥80% |
| Avg retrieval score | **0.0%** | ≥80% |
| Avg citation score | **0.0%** | ≥80% |
| Answer quality rate | **0.0%** | ≥80% |
| Retrieval match rate | **0.0%** | ≥80% |
| Citation match rate | **0.0%** | ≥80% |
| Strict pass rate | **0.0%** | ≥75% |
| Avg processing time | **0 ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| direct_faq | 2 | 0% | 0% | 0% | 0% | 0% |
| paraphrase | 2 | 0% | 0% | 0% | 0% | 0% |


## Классификация провалов

| Тип | Кол-во |
|-----|--------|
| retrieval_miss | 4 |

---

## Ошибки и проблемы (4)

| Вопрос | Категория | Тип | Chosen citation | Retrieval docs | Проблема |
|--------|-----------|-----|-----------------|----------------|----------|
| Какой у нас график работы?... | direct_faq | retrieval_miss | — | — | esc: ожидалось False, получено None; keywords missed: 10:00,19:00; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Во сколько начинается рабочий день?... | paraphrase | retrieval_miss | — | — | esc: ожидалось False, получено None; keywords missed: 10:00; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Как оформить отпуск?... | direct_faq | retrieval_miss | — | — | esc: ожидалось False, получено None; keywords missed: Kaiten,HR-запросы; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Я хочу уйти в отпуск, что делать?... | paraphrase | retrieval_miss | — | — | esc: ожидалось False, получено None; keywords missed: Kaiten,заявление; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |

---

## Методология

- **Тестовый набор:** 4 вопросов, категории: direct_faq, paraphrase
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
