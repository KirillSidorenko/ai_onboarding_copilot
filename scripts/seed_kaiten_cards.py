"""
Seed resolved Kaiten cards for onboarding KB.

By default prints the planned changes. Use --apply to create or update cards.
"""

import argparse
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

from src.source_registry import load_source_tree_from_path

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / "sources" / "source_config.json"

KAITEN_API_TOKEN = os.getenv("KAITEN_API_TOKEN", "")
KAITEN_BASE_URL = os.getenv("KAITEN_BASE_URL", "").rstrip("/")

SEED_DATA = {
    "Тикеты поддержки": [
        {
            "title": "Не приходит код подтверждения для входа в CRM",
            "question": "Не могу зайти в CRM: код подтверждения не приходит на рабочую почту.",
            "answer_steps": [
                "Проверьте папки Spam и Promotions на корпоративной почте.",
                "Нажмите `Send code again` и подождите до 5 минут.",
                "Если код не пришёл, создайте карточку в `IT-поддержка` с темой `CRM access` и приложите email сотрудника.",
                "Если вход нужен перед клиентским звонком в ближайшие 30 минут, эскалируйте в чат `#it-help`.",
            ],
            "resolution_note": "Кейс считается закрытым, когда пользователь зашёл в CRM и подтвердил, что 2FA работает.",
        },
        {
            "title": "Клиент не видит обновления после импорта CSV в sandbox",
            "question": "После импорта CSV в sandbox данные не появились в сегментах клиента.",
            "answer_steps": [
                "Проверьте, что импорт завершился статусом `Completed`.",
                "Запустите пересчёт через кнопку `Rebuild segments`.",
                "Учитывайте лаг до 20 минут на обновление витрин в sandbox.",
                "Если после 20 минут данных всё ещё нет, эскалируйте в L2 и приложите `job id` импорта.",
            ],
            "resolution_note": "В ответе клиенту указываем, что sandbox обновляется не мгновенно и просим дождаться завершения пересчёта.",
        },
        {
            "title": "Webhook из sandbox не доходит до CRM клиента",
            "question": "События из sandbox не прилетают в CRM клиента по webhook.",
            "answer_steps": [
                "Проверьте, что endpoint клиента отвечает `200` не дольше чем за 5 секунд.",
                "Сверьте `secret` в настройках интеграции и на стороне CRM.",
                "Откройте delivery log и нажмите `Replay last event`.",
                "Если подряд накопилось больше 10 неуспешных доставок, эскалируйте в `integrations-oncall`.",
            ],
            "resolution_note": "До эскалации обязательно приложить screenshot delivery log и URL endpoint.",
        },
        {
            "title": "После импорта CSV появились дубли лидов",
            "question": "После массового импорта CSV в системе появились дубли карточек лида.",
            "answer_steps": [
                "Проверьте, что в файле заполнено поле `external_id`.",
                "Перед полным импортом запускайте `Dry run` на первых 100 строках.",
                "Для уже созданных дублей используйте задачу `merge_duplicates`.",
                "Если дубли успели уйти в продажи, зафиксируйте количество и эскалируйте в Ops.",
            ],
            "resolution_note": "В разборе кейса отдельно фиксируем причину появления дублей и статус очистки базы.",
        },
        {
            "title": "Клиент просит перенести onboarding-сессию",
            "question": "Клиент попросил сдвинуть onboarding-сессию на другую дату.",
            "answer_steps": [
                "Предложите два ближайших слота в течение 3 рабочих дней.",
                "Перенесите событие в `Google Calendar` и переименуйте встречу в `Onboarding rescheduled`.",
                "Обновите комментарий в карточке и предупредите AE в чате `#cs-handoffs`.",
                "Если клиент переносит встречу больше двух раз, передайте кейс `account owner`.",
            ],
            "resolution_note": "В карточке должно остаться новое время встречи и причина переноса.",
        },
        {
            "title": "В usage-отчёте нули после подключения интеграции",
            "question": "Интеграция подключена, но в usage-отчёте у клиента везде нули.",
            "answer_steps": [
                "Проверьте, что статус интеграции `Active`.",
                "Сверьте таймзону клиента с настройками проекта.",
                "Usage-отчёты пересчитываются каждый час, поэтому дождитесь следующего цикла.",
                "Если нули сохраняются после следующего пересчёта, создайте bug с `project_id` и приложите скриншот отчёта.",
            ],
            "resolution_note": "Клиенту отвечаем только после проверки таймзоны и статуса интеграции.",
        },
    ],
    "Онбоардинг новичков": [
        {
            "title": "Как запросить доступ к BI-дашборду CS Health",
            "question": "Мне нужен доступ к BI-дашборду CS Health для ежедневной работы.",
            "answer_steps": [
                "Создайте карточку на доске `Тикеты поддержки` с темой `BI access`.",
                "Укажите название дашборда `CS Health` и зачем он нужен в вашей роли.",
                "Согласующий по доступу: Мария Петрова, Head of CS Ops.",
                "Обычно доступ выдают за 1 рабочий день на корпоративную Google-почту.",
            ],
            "resolution_note": "Если доступ нужен срочно к ревью, отмечаем это в описании карточки отдельной строкой.",
        },
        {
            "title": "Где взять шаблон weekly update для тимлида",
            "question": "Нужен шаблон weekly update и правила его заполнения.",
            "answer_steps": [
                "Откройте путь `Google Drive -> CS Team -> Templates -> Weekly updates`.",
                "Используйте файл `Weekly Update - CS/Ops`.",
                "Заполняйте четыре блока: `wins`, `risks`, `asks`, `next week`.",
                "Ссылку на документ отправляйте в `#team-cs` до пятницы 17:00.",
            ],
            "resolution_note": "Weekly update не дублируем текстом в чат, отправляем только ссылку на актуальный документ.",
        },
        {
            "title": "Как подготовиться к первому shadowing-звонку",
            "question": "Готовлюсь к первому shadowing-звонку с клиентом и не понимаю чек-лист.",
            "answer_steps": [
                "Прочитайте клиентский brief и последние 3 тикета по аккаунту.",
                "Откройте call script и `objection sheet` перед созвоном.",
                "На первом shadowing не ведите разговор, а только фиксируйте заметки.",
                "В течение 30 минут после звонка отправьте summary наставнику.",
            ],
            "resolution_note": "После второго shadowing можно брать один блок разговора на себя по согласованию с наставником.",
        },
        {
            "title": "Что должно быть в handoff после онбординга клиента",
            "question": "Нужно оформить handoff после завершения клиентского onboarding.",
            "answer_steps": [
                "Зафиксируйте цель проекта, `critical integrations`, `decision makers`, открытые риски и следующий milestone.",
                "Сохраните итог в шаблоне `Customer Handoff`.",
                "Добавьте ссылку на документ в Kaiten-карточку и назначьте ответственного CSM.",
                "Handoff нужно отправить в тот же день, когда прошла финальная onboarding-сессия.",
            ],
            "resolution_note": "Без заполненного handoff кейс нельзя переводить в steady-state сопровождение.",
        },
        {
            "title": "Как зафиксировать новый пробел в базе знаний",
            "question": "При онбординге возник вопрос, на который не было ответа в текущей KB.",
            "answer_steps": [
                "Создайте карточку на доске `Полезные заметки`.",
                "Начните заголовок с префикса `Gap:`.",
                "В описании добавьте точный вопрос, проверенные источники и предложенного владельца темы.",
                "Разбор новых gaps проходит по средам на enablement sync.",
            ],
            "resolution_note": "Если gap блокирует работу новичка сегодня, дублируем ссылку на карточку тимлиду в личку.",
        },
        {
            "title": "Что проверить перед первым самостоятельным ответом клиенту",
            "question": "Перед первым самостоятельным ответом клиенту хочу пройти короткий self-check.",
            "answer_steps": [
                "Проверьте, что ответ соответствует тону команды и не содержит неподтверждённых обещаний.",
                "Уточните `SLA` и `severity` по кейсу.",
                "Добавьте ссылку на статью, тикет или документ, на который опираетесь.",
                "Если не уверены в причине проблемы, запросите peer review в `#cs-qa`.",
            ],
            "resolution_note": "Первые три самостоятельных ответа лучше отправлять после быстрой проверки у buddy или тимлида.",
        },
    ],
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed Kaiten cards for onboarding KB.")
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Create or update cards in Kaiten. Without this flag the script only prints a dry run.",
    )
    return parser.parse_args()


def get_headers() -> dict:
    return {
        "Authorization": f"Bearer {KAITEN_API_TOKEN}",
        "Content-Type": "application/json",
    }


def load_config() -> dict:
    return load_source_tree_from_path(str(CONFIG_PATH), mode="active")


def build_description(card: dict) -> str:
    lines = [
        "Запрос пользователя:",
        card["question"],
        "",
        "Готовый ответ:",
    ]

    for idx, step in enumerate(card["answer_steps"], 1):
        lines.append(f"{idx}. {step}")

    lines.extend([
        "",
        "Примечание для базы знаний:",
        card["resolution_note"],
    ])
    return "\n".join(lines)


def get_space_boards(space_id: str) -> list[dict]:
    response = requests.get(
        f"{KAITEN_BASE_URL}/spaces/{space_id}/boards",
        headers=get_headers(),
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def get_board_cards(board_id: int) -> list[dict]:
    response = requests.get(
        f"{KAITEN_BASE_URL}/cards",
        headers=get_headers(),
        params={"board_id": board_id},
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def get_card_details(card_id: int) -> dict:
    response = requests.get(
        f"{KAITEN_BASE_URL}/cards/{card_id}",
        headers=get_headers(),
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def create_card(payload: dict) -> dict:
    response = requests.post(
        f"{KAITEN_BASE_URL}/cards",
        headers=get_headers(),
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def update_card(card_id: int, payload: dict) -> dict:
    response = requests.patch(
        f"{KAITEN_BASE_URL}/cards/{card_id}",
        headers=get_headers(),
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    return response.json()


def main():
    args = parse_args()

    if not KAITEN_API_TOKEN or not KAITEN_BASE_URL:
        raise RuntimeError("KAITEN_API_TOKEN и KAITEN_BASE_URL должны быть заданы в .env")

    config = load_config()
    space_id = config.get("kaiten", {}).get("space_id")
    if not space_id or str(space_id).startswith("PLACEHOLDER"):
        raise RuntimeError("В sources/source_config.json должен быть настроен kaiten.space_id")

    boards = get_space_boards(space_id)
    boards_by_title = {board["title"]: board for board in boards}

    created = 0
    updated = 0
    skipped = 0

    for board_title, cards in SEED_DATA.items():
        board = boards_by_title.get(board_title)
        if not board:
            raise RuntimeError(f"Доска '{board_title}' не найдена в пространстве {space_id}")

        target_column_id = None
        for column in board.get("columns", []):
            if column.get("title") == "Готово":
                target_column_id = column["id"]
                break
        if target_column_id is None:
            raise RuntimeError(f"На доске '{board_title}' нет колонки 'Готово'")

        lanes = board.get("lanes", [])
        if not lanes:
            raise RuntimeError(f"На доске '{board_title}' нет lane для размещения карточек")
        target_lane_id = lanes[0]["id"]

        existing_cards = [
            card for card in get_board_cards(board["id"])
            if not card.get("archived")
        ]
        existing_by_title = {}
        for card in existing_cards:
            existing_by_title[card["title"]] = get_card_details(card["id"])

        print(f"\n=== {board_title} ===")
        for card in cards:
            description = build_description(card)
            payload = {
                "title": card["title"],
                "description": description,
                "board_id": board["id"],
                "column_id": target_column_id,
                "lane_id": target_lane_id,
            }

            existing = existing_by_title.get(card["title"])
            if existing:
                needs_update = (
                    existing.get("description") != description
                    or existing.get("column_id") != target_column_id
                    or existing.get("lane_id") != target_lane_id
                )
                if needs_update:
                    print(f"update  {card['title']}")
                    if args.apply:
                        update_card(existing["id"], payload)
                    updated += 1
                else:
                    print(f"skip    {card['title']}")
                    skipped += 1
                continue

            print(f"create  {card['title']}")
            if args.apply:
                create_card(payload)
            created += 1

    mode = "APPLY" if args.apply else "DRY RUN"
    print(f"\n[{mode}] created={created}, updated={updated}, skipped={skipped}")


if __name__ == "__main__":
    main()
