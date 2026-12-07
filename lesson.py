from dataclasses import dataclass


@dataclass
class Lesson:
    weekday: int
    name: str
    week: str
    start_time: str
    end_time: str
    room: str
    subject_type: str