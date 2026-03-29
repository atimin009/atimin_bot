import asyncio
import sqlite3
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

# --- SOZLAMALAR ---
API_TOKEN = '8481131188:AAF3IkJk49yfcgyHn2ccb79yllCYcF9ZX9w' # @BotFather'dan olingan token
ADMIN_ID = 12345678              # @userinfobot orqali olingan ID
CH_ID = '@ani_atimin'  # Kanal yuzernami (masalan: @ani_atimin)

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()

# --- BAZA FUNKSIYALARI ---
def init_db():
    conn = sqlite3.connect('atimin.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS anime (kod TEXT, nomi TEXT, link TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY)')
    conn.commit()
    conn.close()

# --- OBUNANI TEKSHIRISH ---
async def check_sub(user_id):
    try:
        member = await bot.get_chat_member(chat_id=CH_ID, user_id=user_id)
        return member.status in ['member', 'administrator', 'creator']
    except:
        return False

# --- START BUYRUG'I ---
@dp.message(Command("start"))
async def start(msg: types.Message):
    conn = sqlite3.connect('atimin.db')
    c = conn.cursor()
    c.execute("INSERT OR IGNORE INTO users VALUES (?)", (msg.from_user.id,))
    conn.commit()
    conn.close()

    if await check_sub(msg.from_user.id):
        await msg.answer(f"Xush kelibsiz! Anime kodini yuboring.")
    else:
        builder = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Obuna bo'lish", url=f"https://t.me{CH_ID[1:]}")],
            [InlineKeyboardButton(text="Tekshirish", callback_data="check")]
        ])
        await msg.answer(f"Botdan foydalanish uchun {CH_ID} kanaliga a'zo bo'ling!", reply_markup=builder)

# --- TEKSHIRISH TUGMASI ---
@dp.callback_query(F.data == "check")
async def check_callback(call: types.CallbackQuery):
    if await check_sub(call.from_user.id):
        await call.message.edit_text("Rahmat! Endi anime kodini yuborishingiz mumkin.")
    else:
        await call.answer("Siz hali a'zo bo'lmadingiz!", show_alert=True)

# --- ADMIN: ANIME QO'SHISH (/add kod|nomi|link) ---
@dp.message(Command("add"))
async def add_anime(msg: types.Message):
    if msg.from_user.id == ADMIN_ID:
        try:
            # "/add " qismini olib tashlab, qolganini bo'lish
            parts = msg.text.split(maxsplit=1)[1].split('|')
            conn = sqlite3.connect('atimin.db')
            c = conn.cursor()
            c.execute("INSERT INTO anime VALUES (?,?,?)", (parts[0], parts[1], parts[2]))
            conn.commit()
            conn.close()
            await msg.answer("✅ Bazaga qo'shildi!")
        except:
            await msg.answer("Xato! Format: `/add 1|Naruto|link`")

# --- KOD YOKI NOM ORQALI QIDIRISH ---
@dp.message()
async def search(msg: types.Message):
    if not await check_sub(msg.from_user.id):
        return await start(msg)
    
    conn = sqlite3.connect('atimin.db')
    c = conn.cursor()
    # Kod yoki nomi bo'yicha qidirish
    res = c.execute("SELECT * FROM anime WHERE kod=? OR nomi LIKE ?", (msg.text, f"%{msg.text}%")).fetchone()
    conn.close()

    if res:
        await msg.answer(f"🎬 **Nomi:** {res[1]}\n🔢 **Kodi:** {res[0]}\n🔗 [Yuklab olish]({res[2]})", parse_mode="Markdown")
    else:
        await msg.answer("😔 Topilmadi. Iltimos kodni tekshiring yoki zakaz bering.")

# --- BOTNI ISHGA TUSHIRISH ---
async def main():
    init_db()
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())