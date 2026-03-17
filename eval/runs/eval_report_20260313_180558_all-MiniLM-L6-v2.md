# Evaluation Report: AI Onboarding Copilot

**Дата:** 2026-03-13 18:28
**Тестовых вопросов:** 77
**Модель:** deepseek-chat
**Embedding:** all-MiniLM-L6-v2
**Vector Store:** ChromaDB (cosine similarity)

---

## Сводка метрик

| Метрика | Результат | Цель (PRD) |
|---------|-----------|------------|
| Escalation accuracy | **58.4%** | ≥90% |
| Escalation precision | **20.0%** | ≥90% |
| Escalation recall | **100.0%** | 100% |
| Avg keyword match | **51.5%** | ≥80% |
| Avg retrieval score | **70.8%** | ≥80% |
| Avg citation score | **65.6%** | ≥80% |
| Answer quality rate | **46.4%** | ≥80% |
| Retrieval match rate | **68.1%** | ≥80% |
| Citation match rate | **62.3%** | ≥80% |
| Strict pass rate | **42.0%** | ≥75% |
| Avg processing time | **17759 ms** | <10,000 ms |

---

## Результаты по категориям

| Категория | Кол-во | Escalation acc. | Avg keyword score | Avg retrieval score | Avg citation score | Strict pass |
|-----------|--------|----------------|-------------------|---------------------|--------------------|-------------|
| cross_doc | 2 | 50% | 100% | 25% | 25% | 50% |
| direct_faq | 20 | 65% | 48% | 75% | 70% | 40% |
| glossary | 8 | 50% | 25% | 62% | 62% | 25% |
| kaiten_onboarding | 6 | 83% | 83% | 83% | 83% | 83% |
| kaiten_support | 6 | 67% | 58% | 67% | 67% | 67% |
| out_of_scope | 8 | 100% | 100% | 100% | 100% | 0% |
| paraphrase | 4 | 25% | 38% | 50% | 50% | 25% |
| term_alias | 22 | 36% | 32% | 64% | 50% | 32% |
| typo_alias | 1 | 100% | 100% | 100% | 100% | 100% |

---

## Ошибки и проблемы (40)

| Вопрос | Категория | Проблема |
|--------|-----------|----------|
| Во сколько начинается рабочий день?... | paraphrase | esc: ожидалось False, получено True; keywords missed: 10:00; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Я хочу уйти в отпуск, что делать?... | paraphrase | esc: ожидалось False, получено True |
| Что делать когда пришёл тикет от клиента?... | paraphrase | esc: ожидалось False, получено True; keywords missed: категори; решение; эскалируйте; retrieval missed: Onboarding FAQ; citation missed: Onboarding FAQ |
| Что такое SLA?... | glossary | esc: ожидалось False, получено True; keywords missed: соглашение об уровне обслуживания; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое FRT?... | glossary | esc: ожидалось False, получено True; keywords missed: First Response Time; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое CSAT?... | glossary | esc: ожидалось False, получено True; keywords missed: Customer Satisfaction; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое churn rate?... | glossary | keywords missed: отток клиентов |
| Расскажи про эскалацию... | glossary | esc: ожидалось False, получено True; keywords missed: передача обращения; L1; L2 |
| Что значит онбординг клиента?... | glossary | keywords missed: настройк; запуск; 2–4 недели |
| Каковы правила общения с клиентами?... | direct_faq | esc: ожидалось False, получено True; keywords missed: по имени; дружелюбн; не выдумывайте; retrieval missed: Регламенты; citation missed: Регламенты |
| Какой SLA на ответ клиенту?... | direct_faq | retrieval missed: Регламенты; citation missed: Регламенты |
| Когда нужно эскалировать обращение?... | direct_faq | keywords missed: 2 часов; потеря данных; безопасност; retrieval missed: Регламенты; citation missed: Регламенты |
| Какие правила работы с данными клиентов?... | direct_faq | keywords missed: конфиденциальн; не передавайте; пароли |
| Как часто проходят встречи CS-команды?... | direct_faq | esc: ожидалось False, получено True; keywords missed: понедельник; пятниц; standup; review; retrieval missed: Регламенты; citation missed: Регламенты |
| Какие критерии прохождения испытательного срока?... | direct_faq | esc: ожидалось False, получено True; keywords missed: CSAT; 4.0; FRT; 3 месяца; retrieval missed: Регламенты; citation missed: Регламенты |
| Как настроить VPN?... | direct_faq | keywords missed: WireGuard; .conf; citation missed: Настройка инструментов |
| Как подключиться к рабочим чатам в Telegram?... | direct_faq | keywords missed: general; cs-team |
| Как начать работать в Kaiten?... | direct_faq | esc: ожидалось False, получено True; keywords missed: kaiten.ru; Google-почт; Онбординг новичков |
| Как создать задачу в Kaiten?... | direct_faq | esc: ожидалось False, получено True; keywords missed: доску; +; Новые; название |
| Как настроить рабочую почту?... | direct_faq | esc: ожидалось False, получено True; keywords missed: mail.google.com; подпись |
| Где найти структуру папок в Google Docs?... | direct_faq | esc: ожидалось False, получено True; keywords missed: CS Team; Шаблоны; Обучение |
| Что такое беклог?... | term_alias | esc: ожидалось False, получено True; keywords missed: список задач; ожидающих выполнения; citation missed: Глоссарий |
| Что такое бэклог?... | term_alias | esc: ожидалось False, получено True; keywords missed: список задач; ожидающих выполнения; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое вебхук?... | term_alias | esc: ожидалось False, получено True; keywords missed: уведомления; событи; CRM; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое ретеншн?... | term_alias | esc: ожидалось False, получено True; keywords missed: удержание клиентов; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое севирити?... | term_alias | esc: ожидалось False, получено True; keywords missed: critical; high; medium; low |
| Что такое сэндбокс?... | term_alias | esc: ожидалось False, получено True; keywords missed: тестовая среда; sandbox.example.com; citation missed: Глоссарий |
| Что такое эйпиай?... | term_alias | esc: ожидалось False, получено True; keywords missed: интерфейс; систем; REST API; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое churn?... | term_alias | keywords missed: отток клиентов |
| Что такое чарн?... | term_alias | esc: ожидалось False, получено True; keywords missed: отток клиентов; retrieval missed: Глоссарий; citation missed: Глоссарий |
| Что такое Kaiten?... | term_alias | esc: ожидалось False, получено True; keywords missed: платформ; задач |
| Что такое кайтен?... | term_alias | esc: ожидалось False, получено True; keywords missed: платформ; задач |
| Как попасть в кайтен?... | term_alias | esc: ожидалось False, получено True; keywords missed: kaiten.ru; Google-почт; пространство команды; citation missed: Настройка инструментов |
| Как зайти в кайтен?... | term_alias | esc: ожидалось False, получено True; keywords missed: kaiten.ru; Google-почт; retrieval missed: Настройка инструментов; citation missed: Настройка инструментов |
| Как создать задачу в кайтене?... | term_alias | esc: ожидалось False, получено True; keywords missed: доску; +; Новые; название; retrieval missed: Настройка инструментов; citation missed: Настройка инструментов |
| Как создать тикет в кайтене?... | term_alias | esc: ожидалось False, получено True; keywords missed: доску; +; Новые; название; retrieval missed: Настройка инструментов; citation missed: Настройка инструментов |
| Как проверить интеграцию и кому эскалировать баг?... | cross_doc | esc: ожидалось False, получено True; retrieval missed: Onboarding FAQ; Регламенты; citation missed: Onboarding FAQ; Регламенты |
| После импорта CSV задублировались лиды. Что делать... | kaiten_support | esc: ожидалось False, получено True; keywords missed: external_id; Dry run; 100 строк; merge_duplicates; retrieval missed: После импорта CSV появились дубли лидов; citation missed: После импорта CSV появились дубли лидов |
| Клиент хочет перенести onboarding-сессию. Какой у ... | kaiten_support | esc: ожидалось False, получено True; keywords missed: 3 рабочих дня; Google Calendar; #cs-handoffs; account owner; retrieval missed: Клиент просит перенести onboarding-сессию; citation missed: Клиент просит перенести onboarding-сессию |
| Куда заносить новый пробел в базе знаний?... | kaiten_onboarding | esc: ожидалось False, получено True; keywords missed: Полезные заметки; Gap:; проверенные источники; средам; retrieval missed: Как зафиксировать новый пробел в базе знаний; citation missed: Как зафиксировать новый пробел в базе знаний |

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
