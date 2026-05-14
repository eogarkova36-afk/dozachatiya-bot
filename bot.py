import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN")
OWNER_ID = int(os.environ.get("OWNER_ID", "1022180973"))
PDF_PATH = "leadmagnet.pdf"

WELCOME_TEXT = """Привет! 👋

Я бот проекта *Дозачатия* — авторская методика определения пола малыша.

Выберите что вас интересует:

📋 /order — Заказать расчёт пола (699 ₽)
🎁 /gift — Получить бесплатную статью
❓ /help — Как это работает"""

GIFT_TEXT = """🎁 *Ваш подарок уже здесь!*

Отправляю вам бесплатную статью:

_«Как принять пол ребёнка, если ожидала другого»_

5 советов перинатального психолога 🌸"""

ORDER_TEXT = """📋 *Заказ расчёта пола*

Стоимость: *699 ₽*

Напишите мне напрямую — @dozachatiya
Я пришлю реквизиты и отвечу на все вопросы 🤍"""

HELP_TEXT = """❓ *Как работает расчёт?*

Никакой магии — только математический алгоритм по вашим персональным данным:

• Ваша дата рождения
• Данные о детях (если есть)
• История менструального цикла
• Параметры текущего цикла

Результат: *мальчик или девочка* — плюс анимация для вашего gender party 🎉

Заказать: /order"""


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        WELCOME_TEXT,
        parse_mode="Markdown"
    )


async def gift(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(GIFT_TEXT, parse_mode="Markdown")
    # Send PDF
    if os.path.exists(PDF_PATH):
        with open(PDF_PATH, "rb") as f:
            await update.message.reply_document(
                document=f,
                filename="Дозачатия_как_принять_пол_ребенка.pdf",
                caption="Читайте и делитесь с подругами 🌸 @dozachatiya"
            )
    else:
        await update.message.reply_text(
            "Статья временно недоступна. Напишите мне напрямую — @dozachatiya и я пришлю её вам 🤍"
        )


async def order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(ORDER_TEXT, parse_mode="Markdown")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(HELP_TEXT, parse_mode="Markdown")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()

    if any(w in text for w in ["статья", "статью", "подарок", "бесплатно"]):
        await gift(update, context)
    elif any(w in text for w in ["заказ", "расчет", "расчёт", "цена", "стоимость"]):
        await order(update, context)
    else:
        await update.message.reply_text(
            "Привет! 🌸 Выберите команду:\n\n/order — Заказать расчёт\n/gift — Бесплатная статья\n/help — Как это работает"
        )


async def notify_owner(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Forward new users to owner"""
    user = update.message.from_user
    msg = (
        f"👤 Новый пользователь бота!\n\n"
        f"Имя: {user.first_name} {user.last_name or ''}\n"
        f"Username: @{user.username or 'нет'}\n"
        f"ID: {user.id}"
    )
    try:
        await context.bot.send_message(chat_id=OWNER_ID, text=msg)
    except Exception as e:
        logger.error(f"Failed to notify owner: {e}")


async def start_with_notify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await notify_owner(update, context)
    await start(update, context)


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start_with_notify))
    app.add_handler(CommandHandler("gift", gift))
    app.add_handler(CommandHandler("order", order))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logger.info("Bot started!")
    app.run_polling()


if __name__ == "__main__":
    main()
