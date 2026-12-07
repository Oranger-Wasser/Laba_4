from datetime import date

import requests

from lesson import Lesson


class ScheduleClient:
    API_URL = "https://digital.etu.ru/api/mobile/schedule"
    SEMESTER_URL = "https://digital.etu.ru/api/mobile/semester"

    def get_semester_dates(self) -> tuple[date, date]:
        response = requests.get(
            self.SEMESTER_URL,
            params={"scheduleId": "publicated"},
            timeout=10,
        )
        response.raise_for_status()
        semester = response.json()

        start = date.fromisoformat(semester["startDate"][:10])
        end = date.fromisoformat(semester["endDate"][:10])
        return start, end

    def get_schedule(self, group_number: str) -> list[Lesson]:
        response = requests.get(
            self.API_URL,
            params={"groupNumber": group_number, "joinWeeks": "false"},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        if group_number not in data:
            raise ValueError(f"Расписание группы {group_number} не найдено.")

        lessons = []

        for day_number, day in data[group_number]["days"].items():
            for record in day["lessons"]:
                lesson = Lesson(
                    weekday=int(day_number),
                    name=record["name"],
                    week=record["week"],
                    start_time=record["start_time"],
                    end_time=record["end_time"],
                    room=record["room"],
                    subject_type=record["subjectType"],
                )
                lessons.append(lesson)

        return lessons


if __name__ == "__main__":
    client = ScheduleClient()
    lessons = client.get_schedule("5353")

    print(f"Получено занятий: {len(lessons)}")

    for lesson in lessons[:20]:
        print(f"{lesson.start_time} — {lesson.name}, неделя {lesson.week}")