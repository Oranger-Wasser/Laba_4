from schedule_client import ScheduleClient
from schedule_service import ScheduleService


DAY_NAMES = (
    "Понедельник",
    "Вторник",
    "Среда",
    "Четверг",
    "Пятница",
    "Суббота",
    "Воскресенье",
)


def main() -> None:
    group_number = "5353"
    week = "1"

    client = ScheduleClient()
    service = ScheduleService()

    lessons = client.get_schedule(group_number)
    week_schedule = service.get_week_schedule(lessons, week)

    print(f"Группа {group_number} — учебная неделя {week}")

    for weekday, day_lessons in week_schedule.items():
        print(f"\n{DAY_NAMES[weekday]}")

        if not day_lessons:
            print("Занятий нет")
            continue

        for lesson in day_lessons:
            print(f"{lesson.start_time}–{lesson.end_time} — {lesson.name}")


if __name__ == "__main__":
    main()