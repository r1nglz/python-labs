import os
import sqlite3
from pathlib import Path

import httpx
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import TelegramError
from telegram.ext import (
    Application, CallbackQueryHandler, CommandHandler, MessageHandler, filters,
)

DB = Path(__file__).with_name("settings.sqlite")
HELP = (
    "Пришли название песни или имя исполнителя.\n"
    "Например, Have a Nice Life Bloodhail\n\n"
    "/search — поиск\n"
    "/artist — поиск по исполнителю\n"
    "/settings — число результатов и регион каталога\n"
    "/help — помощь"
)


def settings(user_id, change=""):
    # Для каждого пользователя хранится одна строка с его настройками.
    db = sqlite3.connect(DB)
    try:
        with db:
            db.execute("CREATE TABLE IF NOT EXISTS prefs "
                       "(uid INTEGER PRIMARY KEY, amount INTEGER DEFAULT 3, "
                       "country TEXT DEFAULT 'US')")
            db.execute("INSERT OR IGNORE INTO prefs(uid) VALUES (?)", (user_id,))
            if change in ("1", "3", "5"):
                db.execute("UPDATE prefs SET amount=? WHERE uid=?",
                           (int(change), user_id))
            elif change in ("US", "GB", "DE"):
                db.execute("UPDATE prefs SET country=? WHERE uid=?",
                           (change, user_id))
            return db.execute("SELECT amount, country FROM prefs WHERE uid=?",
                              (user_id,)).fetchone()
    finally:
        db.close()


async def preferences(update, context):
    button = update.callback_query
    if button:
        await button.answer()
    amount, country = settings(update.effective_user.id,
                               button.data if button else "")
    rows = []
    for options, current in [(("1", "3", "5"), str(amount)),
                             (("US", "GB", "DE"), country)]:
        rows.append([InlineKeyboardButton(
            ("✓ " if item == current else "") + item, callback_data=item
        ) for item in options])
    text = (f"Результатов поиска — {amount}\nРегион каталога — {country}\n"
            "US — США, GB — Великобритания, DE — Германия")
    keyboard = InlineKeyboardMarkup(rows)
    if not button:
        await update.message.reply_text(text, reply_markup=keyboard)
    elif button.message.text != text:
        await button.edit_message_text(text, reply_markup=keyboard)


async def lookup(term, amount, country, artist=False):
    params = dict(term=term, country=country, entity="song",
                  media="music", limit=amount)
    if artist:
        params["attribute"] = "artistTerm"
    async with httpx.AsyncClient(timeout=10, follow_redirects=True) as client:
        response = await client.get("https://itunes.apple.com/search",
                                    params=params)
        response.raise_for_status()
        data = response.json()
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise ValueError("Неверный формат ответа")
    return [s for s in data["results"] if isinstance(s, dict)
            and s.get("trackName") and s.get("artistName")][:amount]


def card(song):
    ms = song.get("trackTimeMillis")
    duration = "—"
    if isinstance(ms, int) and ms > 0:
        minutes, seconds = divmod(ms // 1000, 60)
        duration = f"{minutes}:{seconds:02}"
    year = (song.get("releaseDate") or "—")[:4]
    return (f"{song['artistName']} — {song['trackName']}\n"
            f"Альбом: {song.get('collectionName') or '—'}\n"
            f"Жанр: {song.get('primaryGenreName') or '—'}\n"
            f"Год: {year}  ·  Длительность: {duration}")


async def search(update, context):
    message = update.message
    term = message.text.strip()
    artist = False
    if term.startswith("/"):
        artist = term.split("@")[0].split()[0].lower() == "/artist"
        term = " ".join(context.args)
    if not 1 <= len(term) <= 150:
        await message.reply_text("Введи от 1 до 150 символов. Пример /search Creep")
        return
    try:
        songs = await lookup(term, *settings(update.effective_user.id), artist)
    except (httpx.HTTPError, ValueError):
        await message.reply_text("Каталог недоступен. Повтори запрос позже.")
        return
    if not songs:
        await message.reply_text("Ничего не найдено. Уточни запрос или смени регион.")
    for song in songs:
        links = []
        for field, label in [("trackViewUrl", "В Apple Music"),
                             ("previewUrl", "Фрагмент")]:
            url = song.get(field)
            if isinstance(url, str) and url.startswith("https://"):
                links.append(InlineKeyboardButton(label, url=url))
        keyboard = InlineKeyboardMarkup([links]) if links else None
        await message.reply_text(card(song), reply_markup=keyboard)


async def help_message(update, context):
    await update.message.reply_text(HELP)


async def error(update, context):
    print("Ошибка обработки:", type(context.error).__name__)
    if update and update.effective_message:
        try:
            await update.effective_message.reply_text("Ошибка. Попробуй ещё раз.")
        except TelegramError:
            pass


def build(token):
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler(["start", "help"], help_message))
    app.add_handler(CommandHandler("settings", preferences))
    app.add_handler(CallbackQueryHandler(preferences))
    app.add_handler(CommandHandler(["search", "artist"], search))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search))
    app.add_handler(MessageHandler(filters.COMMAND, help_message))
    app.add_error_handler(error)
    return app


if __name__ == "__main__":
    token = os.getenv("BOT_TOKEN") or input("Введи токен от @BotFather: ")
    try:
        build(token.strip()).run_polling(allowed_updates=["message", "callback_query"])
    except (TelegramError, ValueError):
        print("Проверь токен и подключение к Telegram.")
