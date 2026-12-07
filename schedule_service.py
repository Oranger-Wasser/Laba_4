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