import os

from bot import run_bot


def main() -> None:
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise RuntimeError("Укажи BOT_TOKEN в настройках запуска PyCharm.")

    run_bot(token)


if __name__ == "__main__":
    main()