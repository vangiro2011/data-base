#!/usr/bin/env python3
"""
Telegram Bot - Простой бот с базовой функциональностью
"""

import logging
import os
from typing import Dict, Any
from telegram import Update, BotCommand
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Токен бота из переменных окружения
BOT_TOKEN = os.getenv('BOT_TOKEN')

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в переменных окружения!")

# Хранилище данных пользователей
user_data: Dict[int, Dict[str, Any]] = {}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start"""
    user = update.effective_user
    user_id = user.id
    
    # Инициализируем данные пользователя
    if user_id not in user_data:
        user_data[user_id] = {
            'name': user.first_name,
            'username': user.username,
            'message_count': 0
        }
    
    welcome_message = f"""
🤖 Привет, {user.first_name}!

Я простой Telegram бот. Вот что я умею:

📋 /help - показать список команд
📊 /stats - показать вашу статистику
🎲 /random - случайное число от 1 до 100
💬 /echo [текст] - повторить ваш текст
👤 /profile - показать ваш профиль

Просто напишите мне любое сообщение, и я отвечу!
"""
    
    await update.message.reply_text(welcome_message)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help"""
    help_text = """
🆘 Список доступных команд:

/start - начать работу с ботом
/help - показать это сообщение
/stats - показать статистику использования
/random - получить случайное число
/echo [текст] - повторить текст
/profile - показать информацию о профиле

Вы также можете просто писать мне сообщения, и я буду отвечать!
"""
    await update.message.reply_text(help_text)


async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показать статистику пользователя"""
    user_id = update.effective_user.id
    
    if user_id not in user_data:
        user_data[user_id] = {
            'name': update.effective_user.first_name,
            'username': update.effective_user.username,
            'message_count': 0
        }
    
    data = user_data[user_id]
    stats_text = f"""
📊 Ваша статистика:

👤 Имя: {data['name']}
📝 Сообщений отправлено: {data['message_count']}
🔗 Username: @{data['username'] if data['username'] else 'не указан'}
"""
    
    await update.message.reply_text(stats_text)


async def random_number(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Отправить случайное число"""
    import random
    number = random.randint(1, 100)
    await update.message.reply_text(f"🎲 Ваше случайное число: {number}")


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Повторить текст пользователя"""
    if context.args:
        text = ' '.join(context.args)
        await update.message.reply_text(f"🔄 Вы сказали: {text}")
    else:
        await update.message.reply_text("💬 Используйте: /echo [ваш текст]")


async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Показать профиль пользователя"""
    user = update.effective_user
    user_id = user.id
    
    if user_id not in user_data:
        user_data[user_id] = {
            'name': user.first_name,
            'username': user.username,
            'message_count': 0
        }
    
    profile_text = f"""
👤 Ваш профиль:

🏷 ID: {user.id}
📛 Имя: {user.first_name}
📝 Фамилия: {user.last_name if user.last_name else 'не указана'}
🔗 Username: @{user.username if user.username else 'не указан'}
🌐 Язык: {user.language_code if user.language_code else 'не указан'}
💬 Сообщений: {user_data[user_id]['message_count']}
"""
    
    await update.message.reply_text(profile_text)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик обычных сообщений"""
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    # Инициализируем данные пользователя если их нет
    if user_id not in user_data:
        user_data[user_id] = {
            'name': user_name,
            'username': update.effective_user.username,
            'message_count': 0
        }
    
    # Увеличиваем счетчик сообщений
    user_data[user_id]['message_count'] += 1
    
    # Получаем текст сообщения
    message_text = update.message.text.lower()
    
    # Простые ответы на популярные фразы
    responses = {
        'привет': f'Привет, {user_name}! 👋',
        'как дела': 'У меня всё отлично! А у вас как? 😊',
        'спасибо': 'Пожалуйста! Рад помочь! 🤗',
        'пока': 'До свидания! Приходите ещё! 👋',
        'что умеешь': 'Я умею отвечать на сообщения и выполнять команды! Напишите /help для списка команд.',
        'время': 'Для проверки времени используйте команду /time',
    }
    
    # Проверяем на ключевые слова
    for keyword, response in responses.items():
        if keyword in message_text:
            await update.message.reply_text(response)
            return
    
    # Если ключевых слов нет, отправляем общий ответ
    default_responses = [
        f"Понял вас, {user_name}! 👍",
        f"Интересно, {user_name}! Расскажите подробнее.",
        f"Спасибо за сообщение, {user_name}! 😊",
        f"Хороший вопрос, {user_name}! 🤔",
        f"Записал, {user_name}! ✍️",
    ]
    
    import random
    response = random.choice(default_responses)
    await update.message.reply_text(response)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик ошибок"""
    logger.error(f"Exception while handling an update: {context.error}")


async def post_init(application: Application) -> None:
    """Настройка команд бота"""
    commands = [
        BotCommand("start", "Начать работу с ботом"),
        BotCommand("help", "Показать список команд"),
        BotCommand("stats", "Показать статистику"),
        BotCommand("random", "Случайное число"),
        BotCommand("echo", "Повторить текст"),
        BotCommand("profile", "Показать профиль"),
    ]
    await application.bot.set_my_commands(commands)


def main() -> None:
    """Запуск бота"""
    logger.info("Запускаем Telegram бота...")
    
    # Создаем приложение
    application = Application.builder().token(BOT_TOKEN).post_init(post_init).build()
    
    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("stats", stats))
    application.add_handler(CommandHandler("random", random_number))
    application.add_handler(CommandHandler("echo", echo))
    application.add_handler(CommandHandler("profile", profile))
    
    # Обработчик текстовых сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Обработчик ошибок
    application.add_error_handler(error_handler)
    
    # Запускаем бота
    logger.info("Бот запущен! Нажмите Ctrl+C для остановки.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()