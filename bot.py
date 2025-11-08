# bot.py
from aiogram import Bot, Dispatcher, types, executor
import random
import json

API_TOKEN = "8588465280:AAGm-8QNwHyu9xHuJ87FBBhsZ6X3mL7-QzE"  # вставь свой токен

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

# --- Хранилище пользователей ---
users = {}  # {user_id: {'name': str, 'score': int}}

# --- Загрузка словаря из JSON ---
with open("words.json", "r", encoding="utf-8") as f:
    kazakh_words = json.load(f)

# --- Генерация вопроса ---
def generate_quiz():
    word = random.choice(kazakh_words)
    correct = word['ru']
    options = [w['ru'] for w in random.sample([w for w in kazakh_words if w != word], 3)]
    options.append(correct)
    random.shuffle(options)
    return {"q": f"\"{word['kk']}\" деген не білдіреді?", "opts": options, "a": options.index(correct)}

# --- Старт ---
@dp.message_handler(commands=['start'])
async def start_cmd(message: types.Message):
    users.setdefault(message.from_user.id, {'name': message.from_user.full_name, 'score': 0})
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("Сабақтар", "Таблица лидеров")
    await message.answer(f"Сәлем, {message.from_user.full_name}! TilMaster ботқа қош келдіңіз!", reply_markup=kb)

# --- Меню уроков ---
@dp.message_handler(lambda m: m.text == "Сабақтар")
async def show_lesson(message: types.Message):
    quiz = generate_quiz()
    kb = types.InlineKeyboardMarkup()
    for idx, opt in enumerate(quiz['opts']):
        kb.add(types.InlineKeyboardButton(opt, callback_data=f"quiz_{idx}_{quiz['a']}"))
    await message.answer(quiz['q'], reply_markup=kb)

# --- Таблица лидеров ---
@dp.message_handler(lambda m: m.text == "Таблица лидеров")
async def show_leaderboard(message: types.Message):
    sorted_users = sorted(users.items(), key=lambda x: x[1]['score'], reverse=True)
    text = "🏆 Көшбасшылар тақтасы:\n"
    for i, (uid, info) in enumerate(sorted_users[:10], 1):
        text += f"{i}. {info['name']}: {info['score']} ұпай\n"
    await message.answer(text)

# --- Обработка ответов ---
@dp.callback_query_handler(lambda c: c.data.startswith("quiz_"))
async def quiz_answer(c: types.CallbackQuery):
    _, selected, correct = c.data.split("_")
    selected = int(selected)
    correct = int(correct)
    if selected == correct:
        users[c.from_user.id]['score'] += 10
        await bot.send_message(c.from_user.id, "✅ Дұрыс! 10 ұпай.")
    else:
        await bot.send_message(c.from_user.id, "❌ Дұрыс емес.")
    # Генерируем следующий вопрос
    quiz = generate_quiz()
    kb = types.InlineKeyboardMarkup()
    for idx, opt in enumerate(quiz['opts']):
        kb.add(types.InlineKeyboardButton(opt, callback_data=f"quiz_{idx}_{quiz['a']}"))
    await bot.send_message(c.from_user.id, quiz['q'], reply_markup=kb)

# --- Запуск бота ---
if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
