import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Это нужно, чтобы видеть в консоли, что делает бот и какие есть ошибки
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# ▼▼▼ САМОЕ ВАЖНОЕ МЕСТО! ▼▼▼
# Вместо "СЮДА_ВСТАВИТЬ_ВАШ_ТОКЕН" вставь тот ключ, который ты получил от @BotFather
TELEGRAM_TOKEN = "8560788691:AAGy33lB-6jmNu9iQjFqz9VZMbLbm8MpVH8"

# Эта функция будет отправлять само напоминание, когда придет время
async def alarm(context: ContextTypes.DEFAULT_TYPE) -> None:
    job = context.job
    # Бот отправляет сообщение тому пользователю, который ставил напоминание
    await context.bot.send_message(job.chat_id, text=f"⏰ Напоминаю: {job.data}")

# Эта функция нужна, чтобы бот не путался, если вы поставите новое напоминание, не дождавшись старого
def remove_job_if_exists(name: str, context: ContextTypes.DEFAULT_TYPE) -> bool:
    current_jobs = context.job_queue.get_jobs_by_name(name)
    if not current_jobs:
        return False
    for job in current_jobs:
        job.schedule_removal()
    return True

# Эта функция срабатывает, когда пользователь пишет боту /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    # Бот отправляет приветствие и инструкцию
    await update.message.reply_html(
        f"Привет, {user.mention_html()}!\n\n"
        f"Я бот-напоминатор. Используй команду:\n"
        f"<code>/remind [время] [текст]</code>\n\n"
        f"Например: <code>/remind 10s проверить почту</code>\n"
        f"Единицы времени: s (секунды), m (минуты), h (часы), d (дни)."
    )

# Эта функция срабатывает на команду /remind
async def set_timer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_message.chat_id
    try:
        # Бот "вытаскивает" из сообщения время и текст
        args = context.args
        if len(args) < 2:
            await update.effective_message.reply_text("Нужно указать время и текст напоминания!")
            return

        time_str = args[0]  # Например, "10s"
        text = " ".join(args[1:]) # Например, "проверить почту"
        
        # Превращаем время в секунды
        unit = time_str[-1].lower()
        value = int(time_str[:-1])

        if unit == 's':
            delay = value
        elif unit == 'm':
            delay = value * 60
        elif unit == 'h':
            delay = value * 3600
        elif unit == 'd':
            delay = value * 86400
        else:
            await update.effective_message.reply_text("Неверная единица времени! Используйте s, m, h или d.")
            return
        
        # Ставим задачу в очередь
        context.job_queue.run_once(alarm, delay, chat_id=chat_id, name=str(chat_id), data=text)

        await update.effective_message.reply_text(f"Отлично! Я напомню вам через {time_str}.")

    except (IndexError, ValueError):
        await update.effective_message.reply_text("Неверный формат. Пример: /remind 10m выпить воды")

# Главная функция, которая запускает всего бота
def main() -> None:
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    # "Регистрируем" наши команды
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("remind", set_timer))

    # Запускаем бота (он будет работать, пока мы его не остановим)
    application.run_polling()

if __name__ == "__main__":
    main()