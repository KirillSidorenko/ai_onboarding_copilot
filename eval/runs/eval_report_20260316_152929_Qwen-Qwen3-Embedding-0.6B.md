# Evaluation Report: AI Onboarding Copilot

**Дата:** 2026-03-16 15:44
**Тестовых вопросов:** 87
**Модель:** deepseek-chat
**Embedding:** Qwen/Qwen3-Embedding-0.6B
**Vector Store:** ChromaDB (cosine similarity)
**Settings SHA-256:** `f51d18654012...`
**Source config SHA-256:** `63c91f8df5f5...`
**Test set SHA-256:** `8266275a1874...`

---

## Snapshot Files

- [run_metadata_20260316_152929_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260316_152929_Qwen-Qwen3-Embedding-0.6B.json)
- [settings_20260316_152929_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/settings_20260316_152929_Qwen-Qwen3-Embedding-0.6B.json)
- [source_config_20260316_152929_Qwen-Qwen3-Embedding-0.6B.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/source_config_20260316_152929_Qwen-Qwen3-Embedding-0.6B.json)
- [test_questions_20260316_152929_Qwen-Qwen3-Embedding-0.6B.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/test_questions_20260316_152929_Qwen-Qwen3-Embedding-0.6B.csv)

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **94.3%** | ≥90% |
| Escalation precision | **61.5%** | ≥90% |
| Escalation recall | **100.0%** | 100% |
| Avg keyword match | **76.4%** | ≥80% |
| Avg retrieval score | **88.5%** | ≥80% |
| Avg citation score | **81.6%** | ≥80% |
| Answer quality rate | **74.7%** | ≥80% |
| Retrieval match rate | **88.6%** | ≥80% |
| Citation match rate | **81.0%** | ≥80% |
| Strict pass rate | **69.6%** | ≥75% |
| Avg processing time | **9971 ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| cross_doc | 2 | 100% | 100% | 50% | 50% | 100% |
| direct_faq | 20 | 100% | 87% | 95% | 90% | 85% |
| glossary | 8 | 100% | 79% | 62% | 62% | 50% |
| kaiten_onboarding | 6 | 100% | 96% | 100% | 100% | 100% |
| kaiten_support | 6 | 100% | 92% | 100% | 100% | 100% |
| out_of_scope | 8 | 100% | 100% | 100% | 100% | 0% |
| paraphrase | 4 | 100% | 71% | 75% | 75% | 75% |
| term_alias | 22 | 82% | 64% | 86% | 73% | 59% |
| typo_alias | 1 | 100% | 100% | 100% | 100% | 100% |
| wiki_customer_onboarding | 2 | 50% | 17% | 50% | 50% | 0% |
| wiki_handoffs | 2 | 100% | 0% | 100% | 50% | 0% |
| wiki_incident | 2 | 100% | 100% | 100% | 100% | 100% |
| wiki_kb | 2 | 100% | 17% | 100% | 100% | 0% |
| wiki_quality | 2 | 100% | 50% | 100% | 50% | 50% |

---

## Ошибки и проблемы (24)

| Вопрос | Категория | Проблема |
|--------|-----------|----------|
| Что делать когда пришёл тикет от клиента?... | paraphrase | keywords missed: решение; эскалируйте; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Что такое FRT?... | glossary | retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое CSAT?... | glossary | retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое churn rate?... | glossary | keywords missed: отток клиентов |
| Что значит онбординг клиента?... | glossary | keywords missed: настройк; 2–4 недели; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Какой SLA на ответ клиенту?... | direct_faq | retrieval missed: Регламенты; citation missed: Регламенты |
| Какие правила работы с данными клиентов?... | direct_faq | keywords missed: не передавайте; пароли |
| Как создать задачу в Kaiten?... | direct_faq | keywords missed: +; Новые; название; citation missed: Настройка инструментов |
| Что такое ретеншн?... | term_alias | keywords missed: удержание клиентов |
| Что такое севирити?... | term_alias | esc: ожидалось False, получено True; keywords missed: critical; high; medium; low; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое эйпиай?... | term_alias | esc: ожидалось False, получено True; keywords missed: интерфейс; систем; REST API; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое churn?... | term_alias | keywords missed: отток клиентов |
| Что такое чарн?... | term_alias | esc: ожидалось False, получено True; keywords missed: отток клиентов; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Как попасть в кайтен?... | term_alias | keywords missed: kaiten.ru; пространство команды; citation missed: Настройка инструментов |
| Как зайти в кайтен?... | term_alias | citation missed: Настройка инструментов |
| Как создать задачу в кайтене?... | term_alias | keywords missed: +; Новые; название; citation missed: Настройка инструментов |
| Как создать тикет в кайтене?... | term_alias | esc: ожидалось False, получено True; keywords missed: доску; +; Новые; название |
| Что обязательно должно быть в handoff между сменам... | wiki_handoffs | keywords missed: следующий шаг; обещали клиенту; владелец |
| В каких случаях handoff нельзя откладывать до завт... | wiki_handoffs | keywords missed: конце смены; SLA; эскалац; citation missed: Handoff между сменами и владельцами кейсов |
| Что проверить перед отправкой клиентского ответа?... | wiki_quality | keywords missed: историю взаимодействий; следующий шаг; владелец; citation missed: Quality review клиентских ответов |
| Когда статью в базе знаний нужно обновлять, а не о... | wiki_kb | keywords missed: после эскалации; после инцидента; изменения |
| Как команда должна работать с пробелами в базе зна... | wiki_kb | keywords missed: обновляем существующую; создаём новую |
| Какие этапы входят в онбординг клиента?... | wiki_customer_onboarding | esc: ожидалось False, получено True; keywords missed: Kickoff; Подготовка; Реализация; steady state; retrieval missed: Playbook онбординга клиента; citation missed: Playbook онбординга клиента |
| Какие красные флаги бывают в онбординге клиента?... | wiki_customer_onboarding | keywords missed: нет владельца проекта; нет единого определения |

---

## Методология

- **Тестовый набор:** 87 вопросов, категории: cross_doc, direct_faq, glossary, kaiten_onboarding, kaiten_support, out_of_scope, paraphrase, term_alias, typo_alias, wiki_customer_onboarding, wiki_handoffs, wiki_incident, wiki_kb, wiki_quality
- **Keyword matching:** проверка наличия ожидаемых ключевых слов в ответе (case-insensitive)
- **Escalation check:** бинарное сравнение expected vs actual needs_escalation
- **Retrieval coverage:** проверка, нашёлся ли ожидаемый документ в retrieval results
- **Citation coverage:** проверка, сослался ли финальный ответ на ожидаемый документ
- **Strict pass:** для answerable-вопросов требует keyword match + retrieval match + citation match + корректную escalation

## Ограничения

- Синтетический тестовый набор (не реальные вопросы пользователей)
- Keyword matching — грубая метрика; не учитывает синонимы и перефразирования
- Нет ручной проверки hallucination (требует human review)
- Результаты зависят от качества KB контента в Google Docs
