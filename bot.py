import telebot


def run_bot(token: str) -> None:
    bot = telebot.TeleBot(token)

    @bot.message_handler(commands=["start"])
    def handle_start(message) -> None:
        bot.reply_to(message, "Привет! Я бот с расписанием ЛЭТИ.")

    print("Бот запущен. Жду сообщения из Telegram.")
    bot.infinity_polling()