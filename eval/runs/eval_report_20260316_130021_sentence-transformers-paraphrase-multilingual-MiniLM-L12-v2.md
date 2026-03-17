# Evaluation Report: AI Onboarding Copilot

**Дата:** 2026-03-16 13:13
**Тестовых вопросов:** 87
**Модель:** deepseek-chat
**Embedding:** sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
**Vector Store:** ChromaDB (cosine similarity)
**Settings SHA-256:** `eb2105c04435...`
**Source config SHA-256:** `63c91f8df5f5...`
**Test set SHA-256:** `8266275a1874...`

---

## Snapshot Files

- [run_metadata_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/run_metadata_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json)
- [settings_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/settings_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json)
- [source_config_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/source_config_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.json)
- [test_questions_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.csv](/Users/sidorenko/Documents/ai_onboarding_copilot/eval/runs/test_questions_20260316_130021_sentence-transformers-paraphrase-multilingual-MiniLM-L12-v2.csv)

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **77.0%** | ≥90% |
| Escalation precision | **28.6%** | ≥90% |
| Escalation recall | **100.0%** | 100% |
| Avg keyword match | **66.9%** | ≥80% |
| Avg retrieval score | **75.3%** | ≥80% |
| Avg citation score | **73.0%** | ≥80% |
| Answer quality rate | **63.3%** | ≥80% |
| Retrieval match rate | **73.4%** | ≥80% |
| Citation match rate | **70.9%** | ≥80% |
| Strict pass rate | **58.2%** | ≥75% |
| Avg processing time | **9024 ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| cross_doc | 2 | 100% | 75% | 25% | 25% | 50% |
| direct_faq | 20 | 75% | 69% | 90% | 80% | 65% |
| glossary | 8 | 75% | 54% | 38% | 38% | 25% |
| kaiten_onboarding | 6 | 100% | 96% | 100% | 100% | 100% |
| kaiten_support | 6 | 100% | 92% | 100% | 100% | 100% |
| out_of_scope | 8 | 100% | 100% | 100% | 100% | 0% |
| paraphrase | 4 | 75% | 58% | 50% | 50% | 50% |
| term_alias | 22 | 45% | 45% | 50% | 50% | 45% |
| typo_alias | 1 | 100% | 100% | 100% | 100% | 100% |
| wiki_customer_onboarding | 2 | 100% | 100% | 100% | 100% | 100% |
| wiki_handoffs | 2 | 100% | 0% | 100% | 100% | 0% |
| wiki_incident | 2 | 100% | 100% | 100% | 100% | 100% |
| wiki_kb | 2 | 100% | 33% | 100% | 100% | 0% |
| wiki_quality | 2 | 100% | 67% | 100% | 100% | 50% |

---

## Ошибки и проблемы (33)

| Вопрос | Категория | Проблема |
|--------|-----------|----------|
| Я хочу уйти в отпуск, что делать?... | paraphrase | esc: ожидалось False, получено True; keywords missed: Kaiten; заявление; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Что делать когда пришёл тикет от клиента?... | paraphrase | keywords missed: категори; эскалируйте; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Что такое SLA?... | glossary | retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое FRT?... | glossary | retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое CSAT?... | glossary | esc: ожидалось False, получено True; keywords missed: Customer Satisfaction; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое churn rate?... | glossary | keywords missed: отток клиентов |
| Расскажи про эскалацию... | glossary | esc: ожидалось False, получено True; keywords missed: передача обращения; L1; L2; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что значит онбординг клиента?... | glossary | keywords missed: настройк; 2–4 недели; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Каковы правила общения с клиентами?... | direct_faq | esc: ожидалось False, получено True; keywords missed: по имени; дружелюбн; не выдумывайте |
| Какой SLA на ответ клиенту?... | direct_faq | esc: ожидалось False, получено True; keywords missed: 2 часа; 30 минут; critical |
| Когда нужно эскалировать обращение?... | direct_faq | esc: ожидалось False, получено True; keywords missed: 2 часов; потеря данных; безопасност; retrieval missed: Регламенты; citation missed: Регламенты |
| Какие правила работы с данными клиентов?... | direct_faq | esc: ожидалось False, получено True; keywords missed: конфиденциальн; не передавайте; пароли; citation missed: Регламенты |
| Как настроить VPN?... | direct_faq | keywords missed: WireGuard; .conf; citation missed: Настройка инструментов |
| Как подключиться к рабочим чатам в Telegram?... | direct_faq | retrieval missed: Настройка инструментов; citation missed: Настройка инструментов |
| Как начать работать в Kaiten?... | direct_faq | esc: ожидалось False, получено True; keywords missed: kaiten.ru; Google-почт; Онбординг новичков |
| Что такое беклог?... | term_alias | esc: ожидалось False, получено True; keywords missed: список задач; ожидающих выполнения; retrieval missed: Глоссарий; citation missed: Глоссарий |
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
| Что обязательно должно быть в handoff между сменам... | wiki_handoffs | keywords missed: следующий шаг; обещали клиенту; владелец |
| В каких случаях handoff нельзя откладывать до завт... | wiki_handoffs | keywords missed: конце смены; SLA; эскалац |
| Что проверить перед отправкой клиентского ответа?... | wiki_quality | keywords missed: историю взаимодействий; владелец |
| Когда статью в базе знаний нужно обновлять, а не о... | wiki_kb | keywords missed: после эскалации; после инцидента |
| Как команда должна работать с пробелами в базе зна... | wiki_kb | keywords missed: обновляем существующую; создаём новую |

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
