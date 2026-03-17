# Evaluation Report: AI Onboarding Copilot

**Дата:** 2026-03-13 17:38
**Тестовых вопросов:** 65
**Модель:** deepseek-chat
**Embedding:** all-MiniLM-L6-v2
**Vector Store:** ChromaDB (cosine similarity)

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **61.5%** | ≥90% |
| Escalation precision | **24.2%** | ≥90% |
| Escalation recall | **100.0%** | 100% |
| Avg keyword match | **54.4%** | ≥80% |
| Avg retrieval score | **79.2%** | ≥80% |
| Avg citation score | **77.7%** | ≥80% |
| Answer quality rate | **47.4%** | ≥80% |
| Retrieval match rate | **77.2%** | ≥80% |
| Citation match rate | **75.4%** | ≥80% |
| Strict pass rate | **43.9%** | ≥75% |
| Avg processing time | **7367 ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| cross_doc | 2 | 50% | 100% | 25% | 25% | 50% |
| direct_faq | 20 | 75% | 55% | 75% | 75% | 50% |
| glossary | 8 | 50% | 42% | 88% | 88% | 38% |
| out_of_scope | 8 | 100% | 100% | 100% | 100% | 0% |
| paraphrase | 4 | 25% | 25% | 50% | 50% | 25% |
| term_alias | 22 | 45% | 41% | 82% | 77% | 41% |
| typo_alias | 1 | 100% | 100% | 100% | 100% | 100% |

---

## Ошибки и проблемы (32)

| Вопрос | Категория | Проблема |
|--------|-----------|----------|
| Во сколько начинается рабочий день?... | paraphrase | esc: ожидалось False, получено True; keywords missed: 10:00; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Я хочу уйти в отпуск, что делать?... | paraphrase | esc: ожидалось False, получено True; keywords missed: Kaiten; заявление |
| Что делать когда пришёл тикет от клиента?... | paraphrase | esc: ожидалось False, получено True; keywords missed: категори; решение; эскалируйте; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Что такое FRT?... | glossary | esc: ожидалось False, получено True; keywords missed: First Response Time |
| Что такое CSAT?... | glossary | esc: ожидалось False, получено True; keywords missed: Customer Satisfaction; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое churn rate?... | glossary | keywords missed: отток клиентов |
| Расскажи про эскалацию... | glossary | esc: ожидалось False, получено True; keywords missed: передача обращения; L1; L2 |
| Что значит онбординг клиента?... | glossary | esc: ожидалось False, получено True; keywords missed: запуск; 2–4 недели |
| Каковы правила общения с клиентами?... | direct_faq | esc: ожидалось False, получено True; keywords missed: по имени; дружелюбн; не выдумывайте; retrieval missed: Регламенты; citation missed: Регламенты |
| Какой SLA на ответ клиенту?... | direct_faq | retrieval missed: Регламенты; citation missed: Регламенты |
| Когда нужно эскалировать обращение?... | direct_faq | keywords missed: 2 часов; потеря данных; безопасност; retrieval missed: Регламенты; citation missed: Регламенты |
| Какие правила работы с данными клиентов?... | direct_faq | keywords missed: конфиденциальн; не передавайте; пароли |
| Как часто проходят встречи CS-команды?... | direct_faq | esc: ожидалось False, получено True; keywords missed: понедельник; пятниц; standup; review; retrieval missed: Регламенты; citation missed: Регламенты |
| Какие критерии прохождения испытательного срока?... | direct_faq | esc: ожидалось False, получено True; keywords missed: CSAT; 4.0; FRT; 3 месяца; retrieval missed: Регламенты; citation missed: Регламенты |
| Как подключиться к рабочим чатам в Telegram?... | direct_faq | keywords missed: general; cs-team |
| Как начать работать в Kaiten?... | direct_faq | keywords missed: kaiten.ru; Google-почт; Онбординг новичков |
| Как настроить рабочую почту?... | direct_faq | esc: ожидалось False, получено True; keywords missed: mail.google.com; подпись |
| Где найти структуру папок в Google Docs?... | direct_faq | esc: ожидалось False, получено True; keywords missed: CS Team; Шаблоны; Обучение |
| Что такое беклог?... | term_alias | esc: ожидалось False, получено True; keywords missed: список задач; ожидающих выполнения |
| Что такое вебхук?... | term_alias | esc: ожидалось False, получено True; keywords missed: уведомления; событи; CRM; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое ретеншн?... | term_alias | esc: ожидалось False, получено True; keywords missed: удержание клиентов |
| Что такое севирити?... | term_alias | esc: ожидалось False, получено True; keywords missed: critical; high; medium; low |
| Что такое сэндбокс?... | term_alias | esc: ожидалось False, получено True; keywords missed: тестовая среда; sandbox.example.com |
| Что такое эйпиай?... | term_alias | esc: ожидалось False, получено True; keywords missed: интерфейс; систем; REST API; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое churn?... | term_alias | keywords missed: отток клиентов |
| Что такое чарн?... | term_alias | esc: ожидалось False, получено True; keywords missed: отток клиентов; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое кайтен?... | term_alias | esc: ожидалось False, получено True; keywords missed: платформ; задач |
| Как попасть в кайтен?... | term_alias | esc: ожидалось False, получено True; keywords missed: kaiten.ru; Google-почт; пространство команды |
| Как зайти в кайтен?... | term_alias | esc: ожидалось False, получено True; keywords missed: kaiten.ru; Google-почт; retrieval missed: Настройка инструментов; citation missed: Настройка инструментов |
| Как создать задачу в кайтене?... | term_alias | esc: ожидалось False, получено True; keywords missed: доску; +; Новые; название |
| Как создать тикет в кайтене?... | term_alias | esc: ожидалось False, получено True; keywords missed: доску; +; Новые; название; citation missed: Настройка инструментов |
| Как проверить интеграцию и кому эскалировать баг?... | cross_doc | esc: ожидалось False, получено True; retrieval missed: Onboarding FAQ; Регламенты; citation missed: Onboarding FAQ; Регламенты |

---

## Методология

- **Тестовый набор:** 65 вопросов, категории: cross_doc, direct_faq, glossary, out_of_scope, paraphrase, term_alias, typo_alias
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
