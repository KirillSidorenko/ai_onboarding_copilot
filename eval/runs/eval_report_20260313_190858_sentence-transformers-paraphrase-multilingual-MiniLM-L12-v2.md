# Evaluation Report: AI Onboarding Copilot

**Дата:** 2026-03-13 19:18
**Тестовых вопросов:** 77
**Модель:** deepseek-chat
**Embedding:** sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
**Vector Store:** ChromaDB (cosine similarity)
**Settings SHA-256:** `eb2105c04435...`
**Source config SHA-256:** `10713d4fe3ad...`
**Test set SHA-256:** `f5b950a72abf...`

---

## Snapshot Files

- [run_metadata_20260313_190858_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260313_190858_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json)
- [settings_20260313_190858_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/settings_20260313_190858_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json)
- [source_config_20260313_190858_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/source_config_20260313_190858_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json)
- [test_questions_20260313_190858_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/test_questions_20260313_190858_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.csv)

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **72.7%** | ≥90% |
| Escalation precision | **27.6%** | ≥90% |
| Escalation recall | **100.0%** | 100% |
| Avg keyword match | **66.9%** | ≥80% |
| Avg retrieval score | **79.2%** | ≥80% |
| Avg citation score | **77.3%** | ≥80% |
| Answer quality rate | **65.2%** | ≥80% |
| Retrieval match rate | **76.8%** | ≥80% |
| Citation match rate | **75.4%** | ≥80% |
| Strict pass rate | **62.3%** | ≥75% |
| Avg processing time | **7659 ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| cross_doc | 2 | 100% | 75% | 50% | 25% | 50% |
| direct_faq | 20 | 85% | 74% | 100% | 100% | 75% |
| glossary | 8 | 50% | 38% | 62% | 50% | 25% |
| kaiten_onboarding | 6 | 100% | 100% | 100% | 100% | 100% |
| kaiten_support | 6 | 100% | 88% | 100% | 100% | 100% |
| out_of_scope | 8 | 100% | 100% | 100% | 100% | 0% |
| paraphrase | 4 | 50% | 50% | 50% | 50% | 50% |
| term_alias | 22 | 45% | 45% | 55% | 55% | 45% |
| typo_alias | 1 | 100% | 100% | 100% | 100% | 100% |

---

## Ошибки и проблемы (26)

| Вопрос | Категория | Проблема |
|--------|-----------|----------|
| Я хочу уйти в отпуск, что делать?... | paraphrase | esc: ожидалось False, получено True; keywords missed: Kaiten; заявление; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Что делать когда пришёл тикет от клиента?... | paraphrase | esc: ожидалось False, получено True; keywords missed: категори; решение; эскалируйте; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Что такое SLA?... | glossary | esc: ожидалось False, получено True; keywords missed: соглашение об уровне обслуживания; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое FRT?... | glossary | citation missed: Глоссарий |
| Что такое CSAT?... | glossary | esc: ожидалось False, получено True; keywords missed: Customer Satisfaction; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое churn rate?... | glossary | keywords missed: отток клиентов |
| Расскажи про эскалацию... | glossary | esc: ожидалось False, получено True; keywords missed: передача обращения; L1; L2; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что значит онбординг клиента?... | glossary | esc: ожидалось False, получено True; keywords missed: настройк; запуск; 2–4 недели |
| Какой SLA на ответ клиенту?... | direct_faq | esc: ожидалось False, получено True; keywords missed: 2 часа; 30 минут; critical |
| Когда нужно эскалировать обращение?... | direct_faq | esc: ожидалось False, получено True; keywords missed: 2 часов; потеря данных; безопасност |
| Какие правила работы с данными клиентов?... | direct_faq | keywords missed: конфиденциальн; не передавайте; пароли |
| Как подключиться к рабочим чатам в Telegram?... | direct_faq | keywords missed: general; cs-team |
| Как начать работать в Kaiten?... | direct_faq | esc: ожидалось False, получено True; keywords missed: kaiten.ru; Google-почт; Онбординг новичков |
| Что такое беклог?... | term_alias | esc: ожидалось False, получено True; keywords missed: список задач; ожидающих выполнения |
| Что такое бэклог?... | term_alias | esc: ожидалось False, получено True; keywords missed: список задач; ожидающих выполнения; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое ретеншн?... | term_alias | esc: ожидалось False, получено True; keywords missed: удержание клиентов; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое севирити?... | term_alias | esc: ожидалось False, получено True; keywords missed: critical; high; medium; low; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое сэндбокс?... | term_alias | esc: ожидалось False, получено True; keywords missed: тестовая среда; sandbox.example.com; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое API?... | term_alias | esc: ожидалось False, получено True; keywords missed: интерфейс; систем; REST API; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое эйпиай?... | term_alias | esc: ожидалось False, получено True; keywords missed: интерфейс; систем; REST API; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое churn?... | term_alias | esc: ожидалось False, получено True; keywords missed: отток клиентов; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое чарн?... | term_alias | esc: ожидалось False, получено True; keywords missed: отток клиентов; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Как попасть в кайтен?... | term_alias | esc: ожидалось False, получено True; keywords missed: kaiten.ru; Google-почт; пространство команды; retrieval missed: Настройка инструментов; citation missed: Настройка инструментов |
| Как зайти в кайтен?... | term_alias | esc: ожидалось False, получено True; keywords missed: kaiten.ru; Google-почт; retrieval missed: Настройка инструментов; citation missed: Настройка инструментов |
| Как создать тикет в кайтене?... | term_alias | esc: ожидалось False, получено True; keywords missed: доску; +; Новые; название |
| Как проверить интеграцию и кому эскалировать баг?... | cross_doc | retrieval missed: Onboarding FAQ; Регламенты; citation missed: Onboarding FAQ; Регламенты |

---

## Методология

- **Тестовый набор:** 77 вопросов, категории: cross_doc, direct_faq, glossary, kaiten_onboarding, kaiten_support, out_of_scope, paraphrase, term_alias, typo_alias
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
