from datetime import date, datetime, time, timedelta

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

    def get_near_lessons(
        self,
        lessons: list[Lesson],
        now: datetime,
        semester_start: date,
        semester_end: date,
    ) -> tuple[datetime, list[Lesson]] | None:
        day = max(now.date(), semester_start)

        while day <= semester_end:
            week = self.get_week_number(day, semester_start, semester_end)
            day_lessons = self.get_day_schedule(lessons, day.weekday(), week)

            for lesson in day_lessons:
                starts_at = datetime.combine(
                    day, time.fromisoformat(lesson.start_time), tzinfo=now.tzinfo
                )

                if starts_at > now:
                    simultaneous = [
                        item for item in day_lessons
                        if item.start_time == lesson.start_time
                    ]
                    return starts_at, simultaneous

            day += timedelta(days=1)

        return None