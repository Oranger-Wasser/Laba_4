import requests


class ScheduleClient:
    API_URL = "https://digital.etu.ru/api/mobile/schedule"

    def get_schedule(self, group_number: str) -> dict:
        response = requests.get(
            self.API_URL,
            params={"groupNumber": group_number, "joinWeeks": "false"},
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()

        if group_number not in data:
            raise ValueError(f"Расписание группы {group_number} не найдено.")

        return data[group_number]


if __name__ == "__main__":
    client = ScheduleClient()
    schedule = client.get_schedule("5353")

    print(f"Группа: {schedule['group']}")
    for day in schedule["days"].values():
        print(f"{day['name']} — записей: {len(day['lessons'])}")