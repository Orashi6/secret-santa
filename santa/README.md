# 🎅 Secret Santa (Maxfiy Santa) Telegram Bot

Do‘stlar, oila yoki hamkasblar bilan **Secret Santa** o‘yinini tashkil qilish uchun Telegram bot (`aiogram 3` + `SQLite`).

## Imkoniyatlar

- **O‘yin yaratish (`/newgame`):** O‘yin nomi, taxminiy byudjet, topshirish sanasi va maxsus taklif havolasi (`t.me/<bot>?start=join_<KOD>`).
- **Oson qo‘shilish (`/join` yoki havola):** Ishtirokchilar ko‘rinadigan ismini va **wishlist** (istaklar ro‘yxati) yozib qoldiradi. Istalgan vaqtda tahrirlash mumkin (qur’adan keyin o‘zgartirilsa, Maxfiy Santaga xabar boradi).
- **Tasodifiy qur’a tashlash:** Hech kim o‘ziga o‘zi tushmaydi; 3+ ishtirokchida ikki kishi faqat bir-biriga tushib qolmaydi. Natija barchaga shaxsiy xabarda yuboriladi.
- **Anonim chat:** Maxfiy Santa o‘z oluvchisiga anonim savol bera oladi, oluvchi esa to‘g‘ridan-to‘g‘ri javob qaytara oladi.
- **Sovg‘a holati:** Ishtirokchilar «✅ Sovg‘ani oldim» deb belgilaydi; tashkilotchi juftliklarni ko‘rmasdan kimlar tayyorligini kuzatib boradi.
- **Avtomatik eslatmalar:** Sovg‘a topshirish kuniga 3 kun va 1 kun qolganda bot barchaga eslatma yuboradi.
- **O‘yinni yakunlash:** O‘yin tugagach tashkilotchi uni sirni ochgan holda yoki ochmasdan yakunlashi mumkin.
- **Admin panel va Broadcast (`/admin`):** Bot statistikasi, so‘nggi o‘yinlar/foydalanuvchilar hamda auditoriyani tanlab (barcha, faol o‘yinlardagilar yoki til bo‘yicha) matn/rasm/video xabar tarqatish (`ADMIN_IDS` orqali).
- **3 ta til:** O‘zbekcha, Ruscha va Inglizcha (`/lang`).
- **Maxfiylik:** Faqat shaxsiy chatda ishlaydi.

## Ishga tushirish

1. Telegramda [@BotFather](https://t.me/BotFather) orqali yangi bot oching va token oling.
2. `.env.example` faylidan `.env` nusxa olib, `BOT_TOKEN` qiymatini kiriting (Render’da esa **Environment Variables** bo‘limiga qo‘shing):

```bash
cp .env.example .env
```

- **Neon PostgreSQL ulash (tavsiya etiladi, ayniqsa Render’da):** Neon’dan olingan ulanish havolasini `DATABASE_URL=postgresql://...` qilib `.env` yoki Render Environment Variables ga kiriting. `DATABASE_URL` bo‘sh bo‘lsa, bot avtomatik local SQLite (`data/secret_santa.db`) da ishlaydi.

3. Kutubxonalarni o‘rnating va botni ishga tushiring:

**`uv` orqali (tavsiya etiladi):**
```bash
uv venv
uv pip install -r requirements.txt
uv run python -m bot.main
```

**Oddiy `venv` + `pip` orqali:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m bot.main
```

## Loyiha tuzilmasi

```text
bot/
├── main.py                  # Botni ishga tushirish nuqtasi
├── config.py                # .env sozlamalari
├── database.py              # SQLite (aiosqlite) ma'lumotlar bazasi
├── draw.py                  # Qur'a tashlash (Sattolo derangement) va taklif kodi
├── i18n.py                  # O'zbek / Rus / Ingliz tarjimalari
├── keyboards.py             # Reply va Inline tugmalar
├── states.py                # FSM holatlari
├── scheduler.py             # 3 kun va 1 kun oldingi avtomatik eslatmalar
└── handlers/
    ├── start.py             # /start, /lang, /cancel va guruh himoyasi
    ├── game_create.py       # Yangi o'yin yaratish
    ├── game_join.py         # Taklif havolasi yoki kod bilan qo'shilish
    ├── game_manage.py       # O'yin xonasi, qur'a, sovg'a holati, yakunlash
    └── anonymous_chat.py    # Santa <-> Oluvchi anonim chati
tests/                       # Avtomatik testlar
```
