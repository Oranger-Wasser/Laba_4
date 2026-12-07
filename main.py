from schedule_client import ScheduleClient
from schedule_service import ScheduleService


def main() -> None:
    client = ScheduleClient()
    service = ScheduleService()

    lessons = client.get_schedule("5353")
    day_lessons = service.get_day_schedule(lessons, weekday=1, week="1")

    print("Группа 5353 — понедельник первой недели")

    if not day_lessons:
        print("Занятий нет.")
        return

    for lesson in day_lessons:
        print(f"{lesson.start_time}–{lesson.end_time} — {lesson.name}")


if __name__ == "__main__":
    main()