from datetime import date, timedelta

from lesson import Lesson


class ScheduleService:
    def get_day_schedule(
        self, lessons: list[Lesson], weekday: int, week: str
    ) -> list[Lesson]:
        day_lessons = []

        for lesson in lessons:
            if lesson.weekday == weekday and lesson.week in (week, "3"):
                day_lessons.append(lesson)

        return sorted(day_lessons, key=lambda lesson: lesson.start_time)

    def get_week_schedule(
        self, lessons: list[Lesson], week: str
    ) -> dict[int, list[Lesson]]:
        week_schedule = {}

        for weekday in range(7):
            week_schedule[weekday] = self.get_day_schedule(lessons, weekday, week)

        return week_schedule

    def get_tomorrow_date(self, today: date) -> date:
        tomorrow = today + timedelta(days=1)

        if tomorrow.weekday() == 6:
            tomorrow += timedelta(days=1)

        return tomorrow

    def get_week_number(
        self, target: date, semester_start: date, semester_end: date
    ) -> str:
        if not semester_start <= target <= semester_end:
            raise ValueError("На эту дату нет опубликованного расписания семестра.")

        first_monday = semester_start - timedelta(days=semester_start.weekday())
        weeks_passed = (target - first_monday).days // 7
        return str(weeks_passed % 2 + 1)