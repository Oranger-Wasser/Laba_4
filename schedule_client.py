from datetime import date, time

import requests

from lesson import Lesson


class ScheduleClient:
    API_URL = "https://digital.etu.ru/api/mobile/schedule"
    SEMESTER_URL = "https://digital.etu.ru/api/mobile/semester"

    def get_semester_dates(self) -> tuple[date, date]:
        semester = self._get_json(self.SEMESTER_URL, {"scheduleId": "publicated"})

        try:
            start = date.fromisoformat(semester["startDate"][:10])
            end = date.fromisoformat(semester["endDate"][:10])
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError("Не удалось прочитать даты семестра ЛЭТИ.") from error

        if start > end:
            raise ValueError("Не удалось прочитать даты семестра ЛЭТИ.")
        return start, end

    def get_schedule(self, group_number: str) -> list[Lesson]:
        data = self._get_json(
            self.API_URL,
            {"groupNumber": group_number, "joinWeeks": "false"},
        )

        if group_number not in data:
            raise ValueError(f"Расписание группы {group_number} не найдено.")

        lessons = []

        try:
            for day_number, day in data[group_number]["days"].items():
                for record in day["lessons"]:
                    start_time = record["start_time"]
                    time.fromisoformat(start_time)
                    lesson = Lesson(
                        weekday=int(day_number),
                        name=record["name"],
                        week=record["week"],
                        start_time=start_time,
                        end_time=record["end_time"],
                        room=record["room"],
                        subject_type=record["subjectType"],
                    )
                    lessons.append(lesson)
        except (AttributeError, KeyError, TypeError, ValueError) as error:
            raise ValueError("ЛЭТИ вернуло расписание в неожиданном формате.") from error

        return lessons

    def _get_json(self, url: str, params: dict[str, str]) -> dict:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        try:
            data = response.json()
        except ValueError as error:
            raise ValueError("ЛЭТИ вернуло ответ в неожиданном формате.") from error

        if not isinstance(data, dict):
            raise ValueError("ЛЭТИ вернуло ответ в неожиданном формате.")
        return data