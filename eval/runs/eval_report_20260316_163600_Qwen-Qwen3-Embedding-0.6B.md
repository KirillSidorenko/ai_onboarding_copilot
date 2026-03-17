# Evaluation Report: AI Onboarding Copilot

**Дата:** 2026-03-16 16:50
**Тестовых вопросов:** 87
**Test file:** eval/test_questions.csv
**Модель:** deepseek-chat
**Embedding:** Qwen/Qwen3-Embedding-0.6B
**Vector Store:** ChromaDB (cosine similarity)
**Settings SHA-256:** `96e84cf193ed...`
**Source config SHA-256:** `63c91f8df5f5...`
**Test set SHA-256:** `8266275a1874...`

---

## Snapshot Files

- [run_metadata_20260316_163600_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260316_163600_Qwen-Qwen3-Embedding-0.6B.json)
- [settings_20260316_163600_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/settings_20260316_163600_Qwen-Qwen3-Embedding-0.6B.json)
- [source_config_20260316_163600_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/source_config_20260316_163600_Qwen-Qwen3-Embedding-0.6B.json)
- [test_questions_20260316_163600_Qwen-Qwen3-Embedding-0.6B.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/test_questions_20260316_163600_Qwen-Qwen3-Embedding-0.6B.csv)

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **95.4%** | ≥90% |
| Escalation precision | **66.7%** | ≥90% |
| Escalation recall | **100.0%** | 100% |
| Avg keyword match | **90.9%** | ≥80% |
| Avg retrieval score | **89.7%** | ≥80% |
| Avg citation score | **83.9%** | ≥80% |
| Answer quality rate | **92.4%** | ≥80% |
| Retrieval match rate | **89.9%** | ≥80% |
| Citation match rate | **83.5%** | ≥80% |
| Strict pass rate | **82.3%** | ≥75% |
| Avg processing time | **10259 ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| cross_doc | 2 | 100% | 100% | 50% | 50% | 100% |
| direct_faq | 20 | 100% | 99% | 95% | 90% | 90% |
| glossary | 8 | 88% | 88% | 75% | 38% | 38% |
| kaiten_onboarding | 6 | 100% | 79% | 83% | 83% | 83% |
| kaiten_support | 6 | 100% | 96% | 100% | 100% | 100% |
| out_of_scope | 8 | 100% | 100% | 100% | 100% | 0% |
| paraphrase | 4 | 100% | 92% | 75% | 75% | 75% |
| term_alias | 22 | 86% | 84% | 86% | 82% | 82% |
| typo_alias | 1 | 100% | 100% | 100% | 100% | 100% |
| wiki_customer_onboarding | 2 | 100% | 100% | 100% | 100% | 100% |
| wiki_handoffs | 2 | 100% | 83% | 100% | 100% | 100% |
| wiki_incident | 2 | 100% | 100% | 100% | 100% | 100% |
| wiki_kb | 2 | 100% | 50% | 100% | 100% | 50% |
| wiki_quality | 2 | 100% | 100% | 100% | 100% | 100% |


## Классификация провалов

| Тип | Кол-во |
|-----|--------|
| citation_drift | 5 |
| retrieval_miss | 8 |
| strict_keyword_miss | 1 |

---

## Ошибки и проблемы (14)

| Вопрос | Категория | Тип | Chosen citation | Retrieval docs | Проблема |
|--------|-----------|-----|-----------------|----------------|----------|
| Что делать когда пришёл тикет от клиента?... | paraphrase | retrieval_miss | Handoff между сменами и владельцами кейсов; Quality review клиентских ответов | Handoff между сменами и владельцами кейсов; Quality review клиентских ответов; Политики и стандарты работы CS/Ops | retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Что такое SLA?... | glossary | citation_drift | SLA, severity и эскалации; Настройка инструментов — гайд для новых сотрудников | SLA, severity и эскалации; Настройка инструментов — гайд для новых сотрудников; Глоссарий — термины CS/Ops команды | citation missed: Глоссарий |
| Что такое FRT?... | glossary | retrieval_miss | SLA, severity и эскалации; Настройка инструментов — гайд для новых сотрудников | SLA, severity и эскалации; Настройка инструментов — гайд для новых сотрудников; Onboarding FAQ — CS/Ops команда; Регламенты и правила — CS/Ops команда | retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое CSAT?... | glossary | retrieval_miss | Настройка инструментов — гайд для новых сотрудников; Регламенты и правила — CS/Ops команда | Настройка инструментов — гайд для новых сотрудников; Регламенты и правила — CS/Ops команда; SLA, severity и эскалации | esc: ожидалось False, получено True; keywords missed: Customer Satisfaction; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Расскажи про эскалацию... | glossary | citation_drift | Поддержка и развитие базы знаний; Регламенты и правила — CS/Ops команда | Поддержка и развитие базы знаний; Регламенты и правила — CS/Ops команда; Глоссарий — термины CS/Ops команды | citation missed: Глоссарий |
| Что такое CDP?... | glossary | citation_drift | SLA, severity и эскалации; Настройка инструментов — гайд для новых сотрудников | SLA, severity и эскалации; Настройка инструментов — гайд для новых сотрудников; Глоссарий — термины CS/Ops команды | citation missed: Глоссарий |
| Какой SLA на ответ клиенту?... | direct_faq | retrieval_miss | SLA, severity и эскалации; Quality review клиентских ответов | SLA, severity и эскалации; Quality review клиентских ответов; Глоссарий — термины CS/Ops команды | retrieval missed: Регламенты; citation missed: Регламенты |
| Как настроить VPN?... | direct_faq | citation_drift | Onboarding FAQ — CS/Ops команда; Операционные процедуры онбординга и поддержки | Onboarding FAQ — CS/Ops команда; Операционные процедуры онбординга и поддержки; Настройка инструментов — гайд для новых сотрудников | citation missed: Настройка инструментов |
| Что такое севирити?... | term_alias | retrieval_miss | — | — | esc: ожидалось False, получено True; keywords missed: critical; high; medium; low; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое API?... | term_alias | citation_drift | SLA, severity и эскалации; Настройка инструментов — гайд для новых сотрудников | SLA, severity и эскалации; Настройка инструментов — гайд для новых сотрудников; Глоссарий — термины CS/Ops команды | citation missed: Глоссарий |
| Что такое эйпиай?... | term_alias | retrieval_miss | — | — | esc: ожидалось False, получено True; keywords missed: интерфейс; систем; REST API; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое чарн?... | term_alias | retrieval_miss | — | — | esc: ожидалось False, получено True; keywords missed: отток клиентов; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что обязательно включить в handoff после onboardin... | kaiten_onboarding | retrieval_miss | Handoff между сменами и владельцами кейсов; Playbook онбординга клиента | Handoff между сменами и владельцами кейсов; Playbook онбординга клиента; Коммуникация с клиентом во время инцидента | keywords missed: critical integrations; decision makers; Customer Handoff; тот же день; retrieval missed: Что должно быть в handoff после онбординга клиента; citation missed: Что должно быть в handoff после онбординга клиента |
| Когда статью в базе знаний нужно обновлять, а не о... | wiki_kb | strict_keyword_miss | Поддержка и развитие базы знаний | Поддержка и развитие базы знаний; Onboarding FAQ — CS/Ops команда; Коммуникация с клиентом во время инцидента | keywords missed: после эскалации; после инцидента; изменения |

---

## Методология

- **Тестовый набор:** 87 вопросов, категории: cross_doc, direct_faq, glossary, kaiten_onboarding, kaiten_support, out_of_scope, paraphrase, term_alias, typo_alias, wiki_customer_onboarding, wiki_handoffs, wiki_incident, wiki_kb, wiki_quality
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
