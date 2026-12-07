from datetime import datetime, timedelta, timezone

import requests
import telebot

from lesson import Lesson
from schedule_client import ScheduleClient
from schedule_service import ScheduleService


MOSCOW_TIME = timezone(timedelta(hours=3))

DAYS = {
    "monday": (0, "Понедельник"),
    "tuesday": (1, "Вторник"),
    "wednesday": (2, "Среда"),
    "thursday": (3, "Четверг"),
    "friday": (4, "Пятница"),
    "saturday": (5, "Суббота"),
    "sunday": (6, "Воскресенье"),
}

DAY_NAMES = {weekday: name for weekday, name in DAYS.values()}

RUSSIAN_COMMANDS = {
    day_name.lower(): command
    for command, (_, day_name) in DAYS.items()
}
RUSSIAN_COMMANDS["неделя"] = "all"
RUSSIAN_COMMANDS["старт"] = "start"
RUSSIAN_COMMANDS["помощь"] = "help"
RUSSIAN_COMMANDS["завтра"] = "tomorrow"
RUSSIAN_COMMANDS["ближайшая"] = "near_lesson"

WEEK_ALIASES = {
    "1": "1",
    "нечет": "1",
    "нечетная": "1",
    "odd": "1",
    "2": "2",
    "чет": "2",
    "четная": "2",
    "even": "2",
}

WEEK_LABELS = {
    "1": "нечётная неделя (1)",
    "2": "чётная неделя (2)",
}

START_TEXT = (
    "Привет! Я бот расписания ЛЭТИ. Давай начнём!\n\n"
    "Напиши «понедельник нечёт 5353», чтобы посмотреть пары на день, "
    "или «неделя чёт 5353», чтобы увидеть всю неделю.\n\n"
    "Все команды — /help или «помощь»."
)

DAY_HELP = "\n".join(
    f"/{command} 1 5353 или {day_name.lower()} нечёт 5353"
    for command, (_, day_name) in DAYS.items()
)

HELP_TEXT = (
    "Команды бота\n\n"
    "Пиши по-русски или по-английски.\n\n"
    "Расписание на день\n"
    f"{DAY_HELP}\n\n"
    "Расписание на неделю\n"
    "/all 2 5353 или неделя чёт 5353\n\n"
    "Расписание на завтра\n"
    "/tomorrow 5353 или завтра 5353\n\n"
    "Ближайшая пара\n"
    "/near_lesson 5353 или ближайшая 5353\n\n"
    "Учебная неделя бывает нечётной (1) и чётной (2).\n"
    "Можно написать 1, нечёт, odd или 2, чёт, even.\n"
    "5353 — пример. Подставь номер своей группы.\n\n"
    "/start или старт — приветствие\n"
    "/help или помощь — список команд"
)


def format_day(day_name: str, lessons: list[Lesson]) -> str:
    lines = [day_name]

    if not lessons:
        lines.append("Занятий нет")

    for lesson in lessons:
        line = f"{lesson.start_time}–{lesson.end_time} — {lesson.name}"
        if lesson.room:
            line += f", ауд. {lesson.room}"
        lines.append(line)

    return "\n".join(lines)


def run_bot(token: str) -> None:
    bot = telebot.TeleBot(token)
    client = ScheduleClient()
    service = ScheduleService()

    def handle_tomorrow(message, parts: list[str]) -> None:
        if len(parts) != 2:
            bot.reply_to(message, "Пример — завтра 5353 или /tomorrow 5353.")
            return

        group_number = parts[1]
        today = datetime.now(MOSCOW_TIME).date()
        tomorrow = service.get_tomorrow_date(today)

        try:
            semester_start, semester_end = client.get_semester_dates()
            week = service.get_week_number(tomorrow, semester_start, semester_end)
            lessons = client.get_schedule(group_number)
        except requests.RequestException:
            bot.reply_to(message, "Не удалось получить данные расписания ЛЭТИ.")
            return
        except ValueError as error:
            bot.reply_to(message, str(error))
            return

        weekday = tomorrow.weekday()
        day_lessons = service.get_day_schedule(lessons, weekday, week)
        day_text = format_day(DAY_NAMES[weekday], day_lessons)
        header = f"Группа {group_number} — {tomorrow:%d.%m.%Y}, {WEEK_LABELS[week]}"
        bot.reply_to(message, f"{header}\n\n{day_text}")

    def handle_near_lesson(message, parts: list[str]) -> None:
        if len(parts) != 2:
            bot.reply_to(message, "Пример — ближайшая 5353 или /near_lesson 5353.")
            return

        group_number = parts[1]
        now = datetime.now(MOSCOW_TIME)

        try:
            semester_start, semester_end = client.get_semester_dates()
            lessons = client.get_schedule(group_number)
            nearest = service.get_near_lessons(
                lessons, now, semester_start, semester_end
            )
        except requests.RequestException:
            bot.reply_to(message, "Не удалось получить данные расписания ЛЭТИ.")
            return
        except ValueError as error:
            bot.reply_to(message, str(error))
            return

        if nearest is None:
            bot.reply_to(message, "Ближайшие пары не найдены в опубликованном расписании.")
            return

        starts_at, near_lessons = nearest
        title = "Ближайшая пара" if len(near_lessons) == 1 else "Ближайшие пары"
        day_text = format_day(DAY_NAMES[starts_at.weekday()], near_lessons)
        header = f"{title} группы {group_number} — {starts_at:%d.%m.%Y}"
        bot.reply_to(message, f"{header}\n\n{day_text}")

    @bot.message_handler(content_types=["text"], func=lambda message: True)
    def handle_message(message) -> None:
        parts = message.text.split()
        if not parts:
            return

        command = parts[0].removeprefix("/").split("@", 1)[0].lower()
        command = RUSSIAN_COMMANDS.get(command, command)

        if command == "start":
            bot.reply_to(message, START_TEXT)
            return

        if command == "help":
            bot.reply_to(message, HELP_TEXT)
            return

        if command == "tomorrow":
            handle_tomorrow(message, parts)
            return

        if command == "near_lesson":
            handle_near_lesson(message, parts)
            return

        if command not in DAYS and command != "all":
            return

        if len(parts) != 3:
            bot.reply_to(message, "Пример — понедельник нечёт 5353. Список команд — /help.")
            return

        week_input, group_number = parts[1:]
        week = WEEK_ALIASES.get(week_input.lower().replace("ё", "е"))

        if week is None:
            bot.reply_to(message, "Укажи неделю: нечётная (1) или чётная (2).")
            return

        try:
            lessons = client.get_schedule(group_number)
        except requests.RequestException:
            bot.reply_to(message, "Не удалось получить расписание ЛЭТИ.")
            return
        except ValueError as error:
            bot.reply_to(message, str(error))
            return

        sections = [f"Группа {group_number} — {WEEK_LABELS[week]}"]

        if command == "all":
            week_schedule = service.get_week_schedule(lessons, week)
            for weekday, day_name in DAYS.values():
                sections.append(format_day(day_name, week_schedule[weekday]))
        else:
            weekday, day_name = DAYS[command]
            day_lessons = service.get_day_schedule(lessons, weekday, week)
            sections.append(format_day(day_name, day_lessons))

        bot.reply_to(message, "\n\n".join(sections))

    bot.infinity_polling()