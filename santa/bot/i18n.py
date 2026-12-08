from __future__ import annotations

from typing import Dict

SUPPORTED_LANGS = ("uz", "ru", "en")

TEXTS: Dict[str, Dict[str, str]] = {
    "uz": {
        "private_only": (
            "🎅 Maxfiylikni saqlash uchun Secret Santa boti faqat shaxsiy chatda ishlaydi.\n"
            "Menga shaxsiy xabarda yozing!"
        ),
        "welcome": (
            "🎅 <b>Secret Santa</b> botiga xush kelibsiz!\n\n"
            "Do‘stlaringiz, oilangiz yoki hamkasblaringiz bilan oson va qiziqarli "
            "Maxfiy Santa o‘yinini tashkil qiling:\n"
            "• Yangi o‘yin oching va taklif havolasini ulashing\n"
            "• Wishlist (istaklar ro‘yxati) qoldiring\n"
            "• Tasodifiy qur’a tashlang\n"
            "• Anonim chat orqali suhbatlashing\n"
            "• Sovg‘a tayyorligini va eslatmalarni kuzating"
        ),
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "lang_saved": "✅ Til o‘zbekchaga o‘zgartirildi.",
        "btn_new_game": "🎄 Yangi o‘yin yaratish",
        "btn_join_game": "🎟 Kod bilan qo‘shilish",
        "btn_my_games": "🎁 Mening o‘yinlarim",
        "btn_lang": "🌐 Til / Language",
        "btn_cancel": "❌ Bekor qilish",
        "btn_skip": "⏭ O‘tkazib yuborish",
        "btn_use_tg_name": "👤 Telegram ismimdan foydalanish",
        "btn_back": "⬅️ Orqaga",
        "btn_refresh": "🔄 Yangilash",
        "cancelled": "❌ Amal bekor qilindi.",
        "not_specified": "Ko‘rsatilmagan",
        "no_wishlist": "Yozilmagan",
        # Game status
        "status_open": "🟡 Yig‘ilmoqda",
        "status_started": "🟢 Boshlangan",
        "status_finished": "🏁 Yakunlangan",
        # Create game flow
        "create_ask_title": (
            "🎄 <b>Yangi o‘yin yaratish</b>\n\n"
            "1/4. O‘yin nomini kiriting (masalan: <i>Jamoa Yangi yil 2027</i>):"
        ),
        "create_title_invalid": "⚠️ O‘yin nomi 2 dan 80 tagacha belgidan iborat bo‘lishi kerak. Qaytadan kiriting:",
        "create_ask_budget": (
            "💰 2/4. Sovg‘a uchun taxminiy byudjetni kiriting "
            "(masalan: <i>150 000 so‘m</i>) yoki o‘tkazib yuboring:"
        ),
        "create_ask_date": (
            "📅 3/4. Sovg‘a topshirish sanasini <code>KK.OO.YYYY</code> formatida kiriting "
            "(masalan: <code>31.12.2026</code>) — 3 kun va 1 kun qolganda avtomatik eslatma yuboriladi.\n"
            "Yoki o‘tkazib yuboring:"
        ),
        "create_date_invalid": (
            "⚠️ Sana noto‘g‘ri formatda yoki o‘tib ketgan.\n"
            "Iltimos, kelajakdagi sanani <code>KK.OO.YYYY</code> formatida kiriting (masalan: <code>31.12.2026</code>) "
            "yoki o‘tkazib yuboring:"
        ),
        "create_ask_name": (
            "👤 4/4. O‘yinda ko‘rinadigan ismingizni kiriting "
            "(yoki Telegram ismingizdan foydalaning):"
        ),
        "create_ask_wishlist": (
            "📝 <b>Wishlist</b> (qanday sovg‘a xohlaysiz yoki nimani yoqtirmaysiz?)\n"
            "Matn yozing yoki <b>rasm (izoh bilan yoki izohsiz)</b> yuboring.\n"
            "Masalan: <i>Kitoblar, qahva, qora rang yoqadi. Shirinlik yemayman.</i>\n"
            "Yoki o‘tkazib yuboring:"
        ),
        "game_created": (
            "🎉 <b>O‘yin muvaffaqiyatli yaratildi!</b>\n\n"
            "🎄 Nomi: <b>{title}</b>\n"
            "💰 Byudjet: {budget}\n"
            "📅 Topshirish sanasi: {exchange_date}\n"
            "🔑 Taklif kodi: <code>{code}</code>\n\n"
            "🔗 <b>Do‘stlaringizni taklif qilish havolasi:</b>\n"
            "{invite_link}\n\n"
            "Hamma qo‘shilgach, o‘yin sahifasidan <b>«🎲 Qur’a tashlash»</b> tugmasini bosing."
        ),
        # Join game flow
        "join_ask_code": "🎟 O‘yinning 6 belgili taklif kodini kiriting:",
        "game_not_found": "❌ Bunday kodli o‘yin topilmadi. Kodni tekshirib qayta urinib ko‘ring.",
        "game_already_started": "⚠️ Bu o‘yinda qur’a allaqachon tashlangan, yangi ishtirokchi qo‘shib bo‘lmaydi.",
        "game_already_finished": "⚠️ Bu o‘yin allaqachon yakunlangan.",
        "already_joined": "ℹ️ Siz <b>{title}</b> o‘yiniga allaqachon qo‘shilgansiz.",
        "join_intro": (
            "🎄 <b>{title}</b> o‘yiniga qo‘shilish\n"
            "💰 Byudjet: {budget}\n"
            "📅 Topshirish sanasi: {exchange_date}\n\n"
            "👤 O‘yinda ko‘rinadigan ismingizni kiriting:"
        ),
        "name_invalid": "⚠️ Ism 2 dan 60 tagacha belgidan iborat bo‘lishi kerak. Qaytadan kiriting:",
        "join_ask_wishlist": (
            "📝 <b>Wishlist</b> yozib qoldiring (nima yoqadi / nima yoqmaydi?)\n"
            "Matn yoki <b>rasm (izoh bilan yoki izohsiz)</b> yuborishingiz mumkin.\n"
            "Bu ma’lumot faqat sizning Maxfiy Santangizga ko‘rinadi:"
        ),
        "joined_success": (
            "✅ Siz <b>{title}</b> o‘yiniga muvaffaqiyatli qo‘shildingiz!\n"
            "Tashkilotchi qur’a tashlaganida sizga shaxsiy xabar keladi."
        ),
        "notify_organizer_joined": (
            "👋 <b>{title}</b> o‘yiniga yangi ishtirokchi qo‘shildi: <b>{name}</b> "
            "(Jami: {count} kishi)"
        ),
        # My games & dashboard
        "no_games": (
            "📭 Sizda hozircha birorta ham o‘yin yo‘q.\n"
            "Yangi o‘yin yarating yoki taklif kodi orqali qo‘shiling!"
        ),
        "my_games_header": "🎁 <b>Mening o‘yinlarim</b>\nBatafsil ko‘rish uchun o‘yinni tanlang:",
        "game_details": (
            "🎄 <b>{title}</b>\n"
            "Holat: {status}\n"
            "💰 Byudjet: {budget}\n"
            "📅 Topshirish sanasi: {exchange_date}\n"
            "👥 Ishtirokchilar: {count} kishi\n"
            "{invite_block}\n"
            "👤 Sizning ismingiz: <b>{my_name}</b>\n"
            "📝 Sizning wishlistingiz: {my_wishlist}\n"
            "{gift_status_line}"
        ),
        "invite_block": "🔑 Kod: <code>{code}</code>\n🔗 Havola: {invite_link}\n",
        "gift_status_ready": "🎁 Sovg‘a holatingiz: <b>✅ Tayyor (olindi)</b>",
        "gift_status_pending": "🎁 Sovg‘a holatingiz: <b>⏳ Hali olinmagan</b>",
        "participants_list_header": "👥 <b>{title} — Ishtirokchilar ({count})</b>\n\n{lines}",
        "organizer_badge": " (tashkilotchi)",
        # Buttons inside game
        "btn_participants": "👥 Ishtirokchilar ({count})",
        "btn_edit_wishlist": "📝 Wishlistni tahrirlash",
        "btn_edit_name": "✏️ Ismni o‘zgartirish",
        "btn_start_draw": "🎲 Qur’a tashlash",
        "btn_confirm_draw": "✅ Ha, qur’ani boshlash",
        "btn_delete_game": "🗑 O‘yinni o‘chirish",
        "btn_confirm_delete": "🗑 Ha, o‘chirilsin",
        "btn_leave_game": "🚪 O‘yindan chiqish",
        "btn_my_recipient": "🎁 Mening oluvchim",
        "btn_mark_ready": "✅ Sovg‘ani oldim",
        "btn_unmark_ready": "⏳ Hali olmadim (bekor qilish)",
        "btn_msg_recipient": "🕵️ Oluvchiga anonim yozish",
        "btn_msg_santa": "🎅 Santamga javob yozish",
        "btn_gift_progress": "📊 Tayyorgarlik holati",
        "btn_finish_game": "🏁 O‘yinni yakunlash",
        "btn_finish_reveal": "🎉 Yakunlash va barchaga ochish",
        "btn_finish_quiet": "🏁 Sirni ochmasdan yakunlash",
        # Edit profile
        "ask_new_wishlist": (
            "📝 Yangi wishlist matnini yoki <b>rasmini</b> (izoh bilan/izohsiz) yuboring "
            "(yoki bo‘shatish uchun «O‘tkazib yuborish» ni bosing):"
        ),
        "wish_invalid_input": "⚠️ Iltimos, matn yoki rasm yuboring (yoki «O‘tkazib yuborish» / «Bekor qilish» ni bosing).",
        "photo_attached": "📷 Rasm biriktirilgan",
        "btn_view_wish_photo": "🖼 Wishlist rasmini ko‘rish",
        "wish_photo_caption": "🖼 <b>{name}</b> — wishlist rasmi ({title})",
        "wishlist_updated": "✅ Wishlistingiz yangilandi!",
        "wishlist_updated_notify_santa": (
            "🔔 <b>{title}</b> o‘yinidagi oluvchingiz <b>{name}</b> o‘z wishlistini yangiladi:\n\n"
            "📝 {wishlist}"
        ),
        "ask_new_name": "✏️ Yangi ismingizni kiriting:",
        "name_updated": "✅ Ismingiz yangilandi: <b>{name}</b>",
        # Leave / Delete
        "left_game": "🚪 Siz <b>{title}</b> o‘yinidan chiqdingiz.",
        "creator_cannot_leave": "⚠️ Tashkilotchi o‘yindan chiqa olmaydi — faqat o‘yinni o‘chirishi mumkin.",
        "confirm_delete_text": (
            "⚠️ <b>{title}</b> o‘yinini butunlay o‘chirishga ishonchingiz komilmi?\n"
            "Barcha ishtirokchilar ma’lumotlari ham o‘chadi."
        ),
        "game_deleted": "🗑 <b>{title}</b> o‘yini o‘chirildi.",
        # Draw
        "draw_need_more": "⚠️ Qur’a tashlash uchun kamida 2 nafar ishtirokchi kerak (hozir: {count}). Tavsiya: 3+ kishi.",
        "draw_confirm_text": (
            "🎲 <b>{title}</b> o‘yini uchun qur’a tashlashni tasdiqlaysizmi?\n\n"
            "👥 Ishtirokchilar soni: <b>{count}</b>\n"
            "{two_player_note}"
            "Qur’adan so‘ng yangi ishtirokchilar qo‘shila olmaydi va hammaga shaxsiy xabarda oluvchisi yuboriladi."
        ),
        "two_player_note": "ℹ️ Hozir 2 kishi bor — sizlar bir-biringizga tushasiz. Qiziqarliroq bo‘lishi uchun 3+ kishi tavsiya etiladi.\n\n",
        "draw_done_organizer": (
            "🎉 <b>Qur’a muvaffaqiyatli tashlandi!</b>\n"
            "Xabar yuborildi: {sent}/{total} ishtirokchiga."
        ),
        "draw_failed_some": (
            "\n\n⚠️ Quyidagi ishtirokchilarga xabar bormadi (botni bloklagan bo‘lishi mumkin): {names}.\n"
            "Ular botga kirib «🎁 Mening oluvchim» tugmasi orqali ko‘rishlari mumkin."
        ),
        "assignment_message": (
            "🎅 <b>Secret Santa qur’asi tashlandi!</b>\n\n"
            "🎄 O‘yin: <b>{title}</b>\n"
            "🎁 Siz sovg‘a oladigan inson: <b>{recipient_name}</b>\n"
            "📝 Wishlist: {recipient_wishlist}\n"
            "💰 Byudjet: {budget}\n"
            "📅 Topshirish sanasi: {exchange_date}\n\n"
            "🤫 Buni sir saqlang! Pastdagi tugmalar orqali anonim savol berishingiz "
            "yoki sovg‘a tayyorligini belgilashingiz mumkin."
        ),
        "recipient_card": (
            "🎁 <b>Sizning oluvchingiz ({title})</b>\n\n"
            "👤 Ismi: <b>{recipient_name}</b>\n"
            "📝 Wishlist: {recipient_wishlist}\n"
            "💰 Byudjet: {budget}\n"
            "📅 Topshirish sanasi: {exchange_date}\n"
            "{gift_status_line}"
        ),
        # Gift status & progress
        "gift_marked_ready": "✅ Ajoyib! Sovg‘angiz tayyor deb belgilandi.",
        "gift_marked_pending": "⏳ Sovg‘a holati «hali olinmagan» qilib o‘zgartirildi.",
        "gift_progress_report": (
            "📊 <b>{title} — Sovg‘a tayyorgarligi</b>\n"
            "Tayyor: <b>{ready}/{total}</b>\n\n"
            "{lines}\n\n"
            "<i>🔒 Kimga kim tushgani sir saqlanmoqda.</i>"
        ),
        # Finish & Reveal
        "finish_confirm_text": (
            "🏁 <b>{title}</b> o‘yinini qanday yakunlaysiz?\n\n"
            "• <b>Yakunlash va barchaga ochish</b> — o‘yin yopiladi va hamma ishtirokchilarga kim kimga Santa bo‘lgani yuboriladi.\n"
            "• <b>Sirni ochmasdan yakunlash</b> — o‘yin shunchaki yopiladi."
        ),
        "game_finished_quiet": "🏁 <b>{title}</b> o‘yini yakunlandi!",
        "reveal_broadcast": (
            "🎉 <b>{title} — Secret Santa yakunlandi!</b>\n\n"
            "🕵️ Kim kimga Maxfiy Santa bo‘lgani:\n\n"
            "{lines}\n\n"
            "Ishtirok etganingiz uchun rahmat! 🎄"
        ),
        # Anonymous chat
        "anon_prompt_to_recipient": (
            "🕵️ <b>{title}</b> — Oluvchingizga (<b>{recipient_name}</b>) anonim xabar yozing.\n"
            "U sizning ismingizni ko‘rmaydi, faqat «Maxfiy Santangizdan» degan xabar boradi:"
        ),
        "anon_prompt_to_santa": (
            "🎅 <b>{title}</b> — Maxfiy Santangizga xabar yozing.\n"
            "Xabar sizning ismingiz bilan Maxfiy Santangizga yetkaziladi:"
        ),
        "anon_text_only": "⚠️ Iltimos, matn ko‘rinishida xabar yuboring (yoki «Bekor qilish» ni bosing).",
        "anon_sent": "✅ Xabaringiz yuborildi!",
        "anon_delivery_failed": "⚠️ Xabarni yetkazib bo‘lmadi (foydalanuvchi botni bloklagan bo‘lishi mumkin).",
        "anon_from_santa": (
            "🎅 <b>Maxfiy Santangizdan xabar</b>\n"
            "🎄 O‘yin: <b>{title}</b>\n\n"
            "💬 {text}"
        ),
        "anon_from_recipient": (
            "🎁 <b>Oluvchingiz ({sender_name}) dan javob</b>\n"
            "🎄 O‘yin: <b>{title}</b>\n\n"
            "💬 {text}"
        ),
        "btn_reply_santa": "💬 Santaga javob berish",
        "btn_reply_recipient": "🕵️ Oluvchiga javob qaytarish",
        # Reminders
        "reminder_3d_pending": (
            "⏰ <b>Eslatma!</b>\n\n"
            "🎄 <b>{title}</b> o‘yinida sovg‘a topshirishga <b>3 kun</b> qoldi ({exchange_date})!\n"
            "🎁 Oluvchingiz: <b>{recipient_name}</b>\n"
            "Sovg‘ani olganingizda botda «✅ Sovg‘ani oldim» tugmasini bosishni unutmang."
        ),
        "reminder_3d_ready": (
            "⏰ <b>Eslatma!</b>\n\n"
            "🎄 <b>{title}</b> o‘yinida sovg‘a topshirishga <b>3 kun</b> qoldi ({exchange_date})!\n"
            "✅ Siz sovg‘angizni tayyor deb belgilagansiz — ajoyib!"
        ),
        "reminder_1d_pending": (
            "🔔 <b>Ertaga sovg‘a topshirish kuni!</b>\n\n"
            "🎄 O‘yin: <b>{title}</b> ({exchange_date})\n"
            "🎁 Oluvchingiz: <b>{recipient_name}</b>\n"
            "Sovg‘angiz tayyor bo‘lsa, «✅ Sovg‘ani oldim» tugmasini bosing!"
        ),
        "reminder_1d_ready": (
            "🔔 <b>Ertaga sovg‘a topshirish kuni!</b>\n\n"
            "🎄 O‘yin: <b>{title}</b> ({exchange_date})\n"
            "✅ Sovg‘angiz tayyor — bayramona kayfiyat tilaymiz! 🎅"
        ),
        "only_organizer": "⚠️ Bu amal faqat o‘yin tashkilotchisi uchun.",
        "game_not_open": "⚠️ Bu amal faqat yig‘ilayotgan o‘yinda ishlaydi.",
        "game_not_started": "⚠️ Qur’a hali tashlanmagan.",
        # Admin panel & broadcast
        "admin_denied": "⛔ Sizda admin huquqi yo‘q.",
        "admin_title": (
            "🛡 <b>Admin panel</b>\n\n"
            "Kerakli bo‘limni tanlang:"
        ),
        "admin_btn_stats": "📊 Statistika",
        "admin_btn_broadcast": "📢 Broadcast",
        "admin_btn_games": "🎄 So‘nggi o‘yinlar",
        "admin_btn_users": "👥 Foydalanuvchilar",
        "admin_btn_send_now": "✅ Yuborishni boshlash",
        "admin_stats_text": (
            "📊 <b>Bot statistikasi</b>\n\n"
            "👥 Jami foydalanuvchilar: <b>{total_users}</b>\n"
            "   🇺🇿 UZ: <b>{uz}</b> | 🇷🇺 RU: <b>{ru}</b> | 🇬🇧 EN: <b>{en}</b>\n\n"
            "🎄 Jami o‘yinlar: <b>{total_games}</b>\n"
            "   🟡 Yig‘ilmoqda: <b>{open_games}</b>\n"
            "   🟢 Boshlangan: <b>{started_games}</b>\n"
            "   🏁 Yakunlangan: <b>{finished_games}</b>\n\n"
            "🎁 Jami ishtirokchilar: <b>{total_participants}</b>\n"
            "💬 Anonim xabarlar: <b>{total_anon_messages}</b>\n"
            "🗄 Baza: <code>{db_backend}</code>"
        ),
        "admin_games_header": (
            "🎄 <b>So‘nggi {count} ta o‘yin</b>\n"
            "<i>O‘chirish uchun o‘yin ustiga bosing:</i>"
        ),
        "admin_games_empty": "📭 Hozircha birorta ham o‘yin yaratilmagan.",
        "admin_game_del_confirm": (
            "⚠️ <b>Admin:</b> <b>{title}</b> (kod: <code>{code}</code>, {count} ishtirokchi) "
            "o‘yinini o‘chirasizmi?"
        ),
        "admin_users_header": "👥 <b>So‘nggi {count} ta foydalanuvchi</b>\n\n{lines}",
        "admin_users_empty": "📭 Hozircha foydalanuvchilar yo‘q.",
        "admin_bc_choose_aud": (
            "📢 <b>Broadcast (Xabar tarqatish)</b>\n\n"
            "Xabar kimlarga yuborilsin?"
        ),
        "admin_aud_all": "👥 Barcha foydalanuvchilar",
        "admin_aud_active": "🎮 Faol o‘yinlardagilar",
        "admin_aud_uz": "🇺🇿 O‘zbek tili",
        "admin_aud_ru": "🇷🇺 Rus tili",
        "admin_aud_en": "🇬🇧 Ingliz tili",
        "admin_bc_no_targets": "⚠️ Tanlangan auditoriyada foydalanuvchi topilmadi.",
        "admin_bc_ask_content": (
            "📢 Auditoriya: <b>{audience}</b> (<b>{count}</b> kishi)\n\n"
            "Tarqatmoqchi bo‘lgan xabaringizni yuboring — matn, rasm, video, GIF yoki hujjat bo‘lishi mumkin:"
        ),
        "admin_bc_confirm": (
            "👆 Yuqoridagi xabar <b>{audience}</b> auditoriyasiga — jami <b>{count}</b> nafar "
            "foydalanuvchiga yuboriladi.\n\nTasdiqlaysizmi?"
        ),
        "admin_bc_already_running": "⏳ Hozir boshqa broadcast ketmoqda. Tugashini kuting.",
        "admin_bc_started": "🚀 Broadcast boshlandi ({count} kishiga yuborilmoqda)...",
        "admin_bc_done": (
            "✅ <b>Broadcast yakunlandi!</b>\n\n"
            "🎯 Jami: <b>{total}</b>\n"
            "📨 Yetkazildi: <b>{sent}</b>\n"
            "🚫 Bloklagan / topilmadi: <b>{blocked}</b>\n"
            "⚠️ Boshqa xatolar: <b>{failed}</b>\n"
            "⏱ Vaqt: <b>{elapsed:.1f} s</b>"
        ),
    },
    "ru": {
        "private_only": (
            "🎅 Для сохранения тайны бот Secret Santa работает только в личном чате.\n"
            "Напишите мне в личные сообщения!"
        ),
        "welcome": (
            "🎅 Добро пожаловать в бот <b>Secret Santa</b>!\n\n"
            "Организуйте игру Тайный Санта с друзьями, семьёй или коллегами:\n"
            "• Создайте игру и поделитесь ссылкой-приглашением\n"
            "• Оставьте wishlist (список пожеланий)\n"
            "• Проведите случайную жеребьёвку\n"
            "• Общайтесь в анонимном чате\n"
            "• Отслеживайте готовность подарков и получайте напоминания"
        ),
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "lang_saved": "✅ Язык изменён на русский.",
        "btn_new_game": "🎄 Создать игру",
        "btn_join_game": "🎟 Войти по коду",
        "btn_my_games": "🎁 Мои игры",
        "btn_lang": "🌐 Язык / Language",
        "btn_cancel": "❌ Отмена",
        "btn_skip": "⏭ Пропустить",
        "btn_use_tg_name": "👤 Использовать имя из Telegram",
        "btn_back": "⬅️ Назад",
        "btn_refresh": "🔄 Обновить",
        "cancelled": "❌ Действие отменено.",
        "not_specified": "Не указано",
        "no_wishlist": "Не указан",
        "status_open": "🟡 Набор участников",
        "status_started": "🟢 Идёт игра",
        "status_finished": "🏁 Завершена",
        "create_ask_title": (
            "🎄 <b>Создание новой игры</b>\n\n"
            "1/4. Введите название игры (например: <i>Команда Новый год 2027</i>):"
        ),
        "create_title_invalid": "⚠️ Название должно содержать от 2 до 80 символов. Попробуйте ещё раз:",
        "create_ask_budget": (
            "💰 2/4. Укажите примерный бюджет подарка "
            "(например: <i>150 000 сум</i>) или пропустите:"
        ),
        "create_ask_date": (
            "📅 3/4. Введите дату вручения подарков в формате <code>ДД.ММ.ГГГГ</code> "
            "(например: <code>31.12.2026</code>) — бот пришлёт напоминания за 3 дня и за 1 день.\n"
            "Или пропустите:"
        ),
        "create_date_invalid": (
            "⚠️ Неверный формат даты или дата уже прошла.\n"
            "Введите будущую дату в формате <code>ДД.ММ.ГГГГ</code> (например: <code>31.12.2026</code>) "
            "или пропустите:"
        ),
        "create_ask_name": "👤 4/4. Введите ваше имя для игры (или используйте имя из Telegram):",
        "create_ask_wishlist": (
            "📝 <b>Wishlist</b> (что вы хотите получить или чего лучше не дарить?)\n"
            "Отправьте текст или <b>фото (с подписью или без)</b>.\n"
            "Например: <i>Книги, кофе, люблю чёрный цвет. Сладкое не ем.</i>\n"
            "Или пропустите:"
        ),
        "game_created": (
            "🎉 <b>Игра успешно создана!</b>\n\n"
            "🎄 Название: <b>{title}</b>\n"
            "💰 Бюджет: {budget}\n"
            "📅 Дата вручения: {exchange_date}\n"
            "🔑 Код приглашения: <code>{code}</code>\n\n"
            "🔗 <b>Ссылка для приглашения друзей:</b>\n"
            "{invite_link}\n\n"
            "Когда все соберутся, нажмите <b>«🎲 Провести жеребьёвку»</b> на странице игры."
        ),
        "join_ask_code": "🎟 Введите 6-значный код приглашения:",
        "game_not_found": "❌ Игра с таким кодом не найдена. Проверьте код и попробуйте снова.",
        "game_already_started": "⚠️ В этой игре жеребьёвка уже проведена, присоединиться нельзя.",
        "game_already_finished": "⚠️ Эта игра уже завершена.",
        "already_joined": "ℹ️ Вы уже участвуете в игре <b>{title}</b>.",
        "join_intro": (
            "🎄 Присоединение к игре <b>{title}</b>\n"
            "💰 Бюджет: {budget}\n"
            "📅 Дата вручения: {exchange_date}\n\n"
            "👤 Введите ваше имя для игры:"
        ),
        "name_invalid": "⚠️ Имя должно содержать от 2 до 60 символов. Попробуйте снова:",
        "join_ask_wishlist": (
            "📝 Напишите ваш <b>Wishlist</b> (что нравится / что не дарить?)\n"
            "Можно отправить текст или <b>фото (с подписью или без)</b>.\n"
            "Это увидит только ваш Тайный Санта:"
        ),
        "joined_success": (
            "✅ Вы успешно присоединились к игре <b>{title}</b>!\n"
            "Как только организатор проведёт жеребьёвку, вам придёт личное сообщение."
        ),
        "notify_organizer_joined": (
            "👋 К игре <b>{title}</b> присоединился новый участник: <b>{name}</b> "
            "(Всего: {count})"
        ),
        "no_games": (
            "📭 У вас пока нет игр.\n"
            "Создайте новую игру или присоединитесь по коду!"
        ),
        "my_games_header": "🎁 <b>Мои игры</b>\nВыберите игру для подробностей:",
        "game_details": (
            "🎄 <b>{title}</b>\n"
            "Статус: {status}\n"
            "💰 Бюджет: {budget}\n"
            "📅 Дата вручения: {exchange_date}\n"
            "👥 Участников: {count}\n"
            "{invite_block}\n"
            "👤 Ваше имя: <b>{my_name}</b>\n"
            "📝 Ваш wishlist: {my_wishlist}\n"
            "{gift_status_line}"
        ),
        "invite_block": "🔑 Код: <code>{code}</code>\n🔗 Ссылка: {invite_link}\n",
        "gift_status_ready": "🎁 Статус подарка: <b>✅ Готов (куплен)</b>",
        "gift_status_pending": "🎁 Статус подарка: <b>⏳ Ещё не готов</b>",
        "participants_list_header": "👥 <b>{title} — Участники ({count})</b>\n\n{lines}",
        "organizer_badge": " (организатор)",
        "btn_participants": "👥 Участники ({count})",
        "btn_edit_wishlist": "📝 Изменить wishlist",
        "btn_edit_name": "✏️ Изменить имя",
        "btn_start_draw": "🎲 Провести жеребьёвку",
        "btn_confirm_draw": "✅ Да, начать жеребьёвку",
        "btn_delete_game": "🗑 Удалить игру",
        "btn_confirm_delete": "🗑 Да, удалить",
        "btn_leave_game": "🚪 Выйти из игры",
        "btn_my_recipient": "🎁 Мой получатель",
        "btn_mark_ready": "✅ Подарок куплен",
        "btn_unmark_ready": "⏳ Отменить статус готовности",
        "btn_msg_recipient": "🕵️ Написать получателю анонимно",
        "btn_msg_santa": "🎅 Ответить моему Санте",
        "btn_gift_progress": "📊 Статус готовности",
        "btn_finish_game": "🏁 Завершить игру",
        "btn_finish_reveal": "🎉 Завершить и раскрыть всех",
        "btn_finish_quiet": "🏁 Завершить без раскрытия",
        "ask_new_wishlist": (
            "📝 Отправьте новый текст или <b>фото</b> для wishlist (с подписью или без), "
            "либо нажмите «Пропустить» для очистки:"
        ),
        "wish_invalid_input": "⚠️ Пожалуйста, отправьте текст или фото (либо нажмите «Пропустить» / «Отмена»).",
        "photo_attached": "📷 Прикреплено фото",
        "btn_view_wish_photo": "🖼 Посмотреть фото wishlist",
        "wish_photo_caption": "🖼 <b>{name}</b> — фото wishlist ({title})",
        "wishlist_updated": "✅ Ваш wishlist обновлён!",
        "wishlist_updated_notify_santa": (
            "🔔 Ваш получатель <b>{name}</b> в игре <b>{title}</b> обновил(а) wishlist:\n\n"
            "📝 {wishlist}"
        ),
        "ask_new_name": "✏️ Введите новое имя:",
        "name_updated": "✅ Имя обновлено: <b>{name}</b>",
        "left_game": "🚪 Вы вышли из игры <b>{title}</b>.",
        "creator_cannot_leave": "⚠️ Организатор не может выйти из игры — только удалить её.",
        "confirm_delete_text": (
            "⚠️ Вы уверены, что хотите удалить игру <b>{title}</b>?\n"
            "Все данные участников будут удалены."
        ),
        "game_deleted": "🗑 Игра <b>{title}</b> удалена.",
        "draw_need_more": "⚠️ Для жеребьёвки нужно минимум 2 участника (сейчас: {count}). Рекомендуется 3+.",
        "draw_confirm_text": (
            "🎲 Подтверждаете проведение жеребьёвки для игры <b>{title}</b>?\n\n"
            "👥 Участников: <b>{count}</b>\n"
            "{two_player_note}"
            "После старта новые участники не смогут войти, а каждый получит имя своего получателя в личку."
        ),
        "two_player_note": "ℹ️ Сейчас 2 участника — вы выпадете друг другу. Для интриги лучше 3+.\n\n",
        "draw_done_organizer": (
            "🎉 <b>Жеребьёвка успешно проведена!</b>\n"
            "Отправлено сообщений: {sent}/{total}."
        ),
        "draw_failed_some": (
            "\n\n⚠️ Не удалось отправить сообщение: {names} (возможно, бот заблокирован).\n"
            "Они смогут посмотреть результат в меню «🎁 Мой получатель»."
        ),
        "assignment_message": (
            "🎅 <b>Жеребьёвка Secret Santa состоялась!</b>\n\n"
            "🎄 Игра: <b>{title}</b>\n"
            "🎁 Вы дарите подарок: <b>{recipient_name}</b>\n"
            "📝 Wishlist: {recipient_wishlist}\n"
            "💰 Бюджет: {budget}\n"
            "📅 Дата вручения: {exchange_date}\n\n"
            "🤫 Сохраните это в тайне! Используйте кнопки ниже для анонимного чата "
            "или отметки готовности подарка."
        ),
        "recipient_card": (
            "🎁 <b>Ваш получатель ({title})</b>\n\n"
            "👤 Имя: <b>{recipient_name}</b>\n"
            "📝 Wishlist: {recipient_wishlist}\n"
            "💰 Бюджет: {budget}\n"
            "📅 Дата вручения: {exchange_date}\n"
            "{gift_status_line}"
        ),
        "gift_marked_ready": "✅ Отлично! Подарок отмечен как готовый.",
        "gift_marked_pending": "⏳ Статус подарка изменён на «ещё не готов».",
        "gift_progress_report": (
            "📊 <b>{title} — Готовность подарков</b>\n"
            "Готово: <b>{ready}/{total}</b>\n\n"
            "{lines}\n\n"
            "<i>🔒 Кто кому дарит — остаётся в тайне.</i>"
        ),
        "finish_confirm_text": (
            "🏁 Как вы хотите завершить игру <b>{title}</b>?\n\n"
            "• <b>Завершить и раскрыть всех</b> — игра закроется, а все участники увидят, кто был чьим Сантой.\n"
            "• <b>Завершить без раскрытия</b> — игра просто закроется."
        ),
        "game_finished_quiet": "🏁 Игра <b>{title}</b> завершена!",
        "reveal_broadcast": (
            "🎉 <b>{title} — Secret Santa завершён!</b>\n\n"
            "🕵️ Кто был чьим Тайным Сантой:\n\n"
            "{lines}\n\n"
            "Спасибо за участие! 🎄"
        ),
        "anon_prompt_to_recipient": (
            "🕵️ <b>{title}</b> — Напишите анонимное сообщение вашему получателю (<b>{recipient_name}</b>).\n"
            "Он(а) не узнает ваше имя — придёт сообщение «От Тайного Санты»:"
        ),
        "anon_prompt_to_santa": (
            "🎅 <b>{title}</b> — Напишите сообщение вашему Тайному Санте.\n"
            "Оно будет доставлено вашему Санте от вашего имени:"
        ),
        "anon_text_only": "⚠️ Пожалуйста, отправьте текстовое сообщение (или нажмите «Отмена»).",
        "anon_sent": "✅ Сообщение отправлено!",
        "anon_delivery_failed": "⚠️ Не удалось доставить сообщение (возможно, пользователь заблокировал бота).",
        "anon_from_santa": (
            "🎅 <b>Сообщение от вашего Тайного Санты</b>\n"
            "🎄 Игра: <b>{title}</b>\n\n"
            "💬 {text}"
        ),
        "anon_from_recipient": (
            "🎁 <b>Ответ от вашего получателя ({sender_name})</b>\n"
            "🎄 Игра: <b>{title}</b>\n\n"
            "💬 {text}"
        ),
        "btn_reply_santa": "💬 Ответить Санте",
        "btn_reply_recipient": "🕵️ Ответить получателю",
        "reminder_3d_pending": (
            "⏰ <b>Напоминание!</b>\n\n"
            "🎄 До вручения подарков в игре <b>{title}</b> осталось <b>3 дня</b> ({exchange_date})!\n"
            "🎁 Ваш получатель: <b>{recipient_name}</b>\n"
            "Когда подготовите подарок, отметьте «✅ Подарок куплен»."
        ),
        "reminder_3d_ready": (
            "⏰ <b>Напоминание!</b>\n\n"
            "🎄 До вручения подарков в игре <b>{title}</b> осталось <b>3 дня</b> ({exchange_date})!\n"
            "✅ Вы уже отметили подарок как готовый — супер!"
        ),
        "reminder_1d_pending": (
            "🔔 <b>Завтра день вручения подарков!</b>\n\n"
            "🎄 Игра: <b>{title}</b> ({exchange_date})\n"
            "🎁 Ваш получатель: <b>{recipient_name}</b>\n"
            "Если подарок готов, нажмите «✅ Подарок куплен»!"
        ),
        "reminder_1d_ready": (
            "🔔 <b>Завтра день вручения подарков!</b>\n\n"
            "🎄 Игра: <b>{title}</b> ({exchange_date})\n"
            "✅ Ваш подарок уже готов — отличного праздника! 🎅"
        ),
        "only_organizer": "⚠️ Это действие доступно только организатору игры.",
        "game_not_open": "⚠️ Это действие доступно только пока идёт набор участников.",
        "game_not_started": "⚠️ Жеребьёвка ещё не проведена.",
        # Admin panel & broadcast
        "admin_denied": "⛔ У вас нет прав администратора.",
        "admin_title": (
            "🛡 <b>Админ-панель</b>\n\n"
            "Выберите нужный раздел:"
        ),
        "admin_btn_stats": "📊 Статистика",
        "admin_btn_broadcast": "📢 Рассылка",
        "admin_btn_games": "🎄 Последние игры",
        "admin_btn_users": "👥 Пользователи",
        "admin_btn_send_now": "✅ Начать рассылку",
        "admin_stats_text": (
            "📊 <b>Статистика бота</b>\n\n"
            "👥 Всего пользователей: <b>{total_users}</b>\n"
            "   🇺🇿 UZ: <b>{uz}</b> | 🇷🇺 RU: <b>{ru}</b> | 🇬🇧 EN: <b>{en}</b>\n\n"
            "🎄 Всего игр: <b>{total_games}</b>\n"
            "   🟡 Набор: <b>{open_games}</b>\n"
            "   🟢 Идут: <b>{started_games}</b>\n"
            "   🏁 Завершены: <b>{finished_games}</b>\n\n"
            "🎁 Всего участий: <b>{total_participants}</b>\n"
            "💬 Анонимных сообщений: <b>{total_anon_messages}</b>\n"
            "🗄 База данных: <code>{db_backend}</code>"
        ),
        "admin_games_header": (
            "🎄 <b>Последние {count} игр</b>\n"
            "<i>Нажмите на игру, чтобы удалить её:</i>"
        ),
        "admin_games_empty": "📭 Игр пока нет.",
        "admin_game_del_confirm": (
            "⚠️ <b>Админ:</b> удалить игру <b>{title}</b> (код: <code>{code}</code>, {count} уч.)?"
        ),
        "admin_users_header": "👥 <b>Последние {count} пользователей</b>\n\n{lines}",
        "admin_users_empty": "📭 Пользователей пока нет.",
        "admin_bc_choose_aud": (
            "📢 <b>Рассылка (Broadcast)</b>\n\n"
            "Выберите аудиторию:"
        ),
        "admin_aud_all": "👥 Все пользователи",
        "admin_aud_active": "🎮 В активных играх",
        "admin_aud_uz": "🇺🇿 Узбекский язык",
        "admin_aud_ru": "🇷🇺 Русский язык",
        "admin_aud_en": "🇬🇧 Английский язык",
        "admin_bc_no_targets": "⚠️ В выбранной аудитории нет пользователей.",
        "admin_bc_ask_content": (
            "📢 Аудитория: <b>{audience}</b> (<b>{count}</b> чел.)\n\n"
            "Отправьте сообщение для рассылки — текст, фото, видео, GIF или файл:"
        ),
        "admin_bc_confirm": (
            "👆 Сообщение выше будет отправлено аудитории <b>{audience}</b> — всего <b>{count}</b> чел.\n\n"
            "Подтверждаете отправку?"
        ),
        "admin_bc_already_running": "⏳ Другая рассылка уже выполняется. Дождитесь завершения.",
        "admin_bc_started": "🚀 Рассылка запущена (получателей: {count})...",
        "admin_bc_done": (
            "✅ <b>Рассылка завершена!</b>\n\n"
            "🎯 Всего: <b>{total}</b>\n"
            "📨 Доставлено: <b>{sent}</b>\n"
            "🚫 Заблокировали / не найдены: <b>{blocked}</b>\n"
            "⚠️ Прочие ошибки: <b>{failed}</b>\n"
            "⏱ Время: <b>{elapsed:.1f} с</b>"
        ),
    },
    "en": {
        "private_only": (
            "🎅 To keep pairings secret, the Secret Santa bot only works in private chat.\n"
            "Please message me directly!"
        ),
        "welcome": (
            "🎅 Welcome to the <b>Secret Santa</b> bot!\n\n"
            "Organize a Secret Santa gift exchange with friends, family, or coworkers:\n"
            "• Create a room and share the invite link\n"
            "• Add your wishlist\n"
            "• Run the random draw\n"
            "• Chat anonymously with your recipient or Santa\n"
            "• Track gift readiness and get automatic reminders"
        ),
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "lang_saved": "✅ Language changed to English.",
        "btn_new_game": "🎄 Create a game",
        "btn_join_game": "🎟 Join with code",
        "btn_my_games": "🎁 My games",
        "btn_lang": "🌐 Language",
        "btn_cancel": "❌ Cancel",
        "btn_skip": "⏭ Skip",
        "btn_use_tg_name": "👤 Use my Telegram name",
        "btn_back": "⬅️ Back",
        "btn_refresh": "🔄 Refresh",
        "cancelled": "❌ Action cancelled.",
        "not_specified": "Not specified",
        "no_wishlist": "None provided",
        "status_open": "🟡 Gathering players",
        "status_started": "🟢 In progress",
        "status_finished": "🏁 Finished",
        "create_ask_title": (
            "🎄 <b>Create a new game</b>\n\n"
            "1/4. Enter a name for the game (e.g. <i>Team New Year 2027</i>):"
        ),
        "create_title_invalid": "⚠️ Game title must be 2 to 80 characters long. Try again:",
        "create_ask_budget": (
            "💰 2/4. Enter a suggested gift budget "
            "(e.g. <i>$20</i>) or skip:"
        ),
        "create_ask_date": (
            "📅 3/4. Enter the gift exchange date as <code>DD.MM.YYYY</code> "
            "(e.g. <code>31.12.2026</code>) — automatic reminders will be sent 3 days and 1 day before.\n"
            "Or skip:"
        ),
        "create_date_invalid": (
            "⚠️ Invalid date format or date is in the past.\n"
            "Please enter a future date as <code>DD.MM.YYYY</code> (e.g. <code>31.12.2026</code>) "
            "or skip:"
        ),
        "create_ask_name": "👤 4/4. Enter your display name for this game (or use your Telegram name):",
        "create_ask_wishlist": (
            "📝 <b>Wishlist</b> (what gifts do you like or prefer to avoid?)\n"
            "Send text or a <b>photo (with or without caption)</b>.\n"
            "Example: <i>Books, specialty coffee, black color. No sweets please.</i>\n"
            "Or skip:"
        ),
        "game_created": (
            "🎉 <b>Game created successfully!</b>\n\n"
            "🎄 Title: <b>{title}</b>\n"
            "💰 Budget: {budget}\n"
            "📅 Exchange date: {exchange_date}\n"
            "🔑 Invite code: <code>{code}</code>\n\n"
            "🔗 <b>Share this link with friends:</b>\n"
            "{invite_link}\n\n"
            "Once everyone joins, open the game room and tap <b>«🎲 Run draw»</b>."
        ),
        "join_ask_code": "🎟 Enter the 6-character invite code:",
        "game_not_found": "❌ No game found with that code. Please double-check and try again.",
        "game_already_started": "⚠️ The draw has already happened for this game.",
        "game_already_finished": "⚠️ This game is already finished.",
        "already_joined": "ℹ️ You have already joined <b>{title}</b>.",
        "join_intro": (
            "🎄 Joining <b>{title}</b>\n"
            "💰 Budget: {budget}\n"
            "📅 Exchange date: {exchange_date}\n\n"
            "👤 Enter your display name for this game:"
        ),
        "name_invalid": "⚠️ Name must be 2 to 60 characters long. Please try again:",
        "join_ask_wishlist": (
            "📝 Enter your <b>Wishlist</b> (likes / dislikes).\n"
            "You can send text or a <b>photo (with or without caption)</b>.\n"
            "Only your Secret Santa will see this:"
        ),
        "joined_success": (
            "✅ You joined <b>{title}</b>!\n"
            "You'll receive a private message as soon as the organizer runs the draw."
        ),
        "notify_organizer_joined": (
            "👋 <b>{name}</b> joined <b>{title}</b> (Total: {count} participants)"
        ),
        "no_games": (
            "📭 You don't have any games yet.\n"
            "Create a new one or join using an invite code!"
        ),
        "my_games_header": "🎁 <b>My games</b>\nSelect a game for details:",
        "game_details": (
            "🎄 <b>{title}</b>\n"
            "Status: {status}\n"
            "💰 Budget: {budget}\n"
            "📅 Exchange date: {exchange_date}\n"
            "👥 Participants: {count}\n"
            "{invite_block}\n"
            "👤 Your name: <b>{my_name}</b>\n"
            "📝 Your wishlist: {my_wishlist}\n"
            "{gift_status_line}"
        ),
        "invite_block": "🔑 Code: <code>{code}</code>\n🔗 Link: {invite_link}\n",
        "gift_status_ready": "🎁 Your gift status: <b>✅ Ready (purchased)</b>",
        "gift_status_pending": "🎁 Your gift status: <b>⏳ Not ready yet</b>",
        "participants_list_header": "👥 <b>{title} — Participants ({count})</b>\n\n{lines}",
        "organizer_badge": " (organizer)",
        "btn_participants": "👥 Participants ({count})",
        "btn_edit_wishlist": "📝 Edit wishlist",
        "btn_edit_name": "✏️ Change name",
        "btn_start_draw": "🎲 Run draw",
        "btn_confirm_draw": "✅ Yes, run the draw",
        "btn_delete_game": "🗑 Delete game",
        "btn_confirm_delete": "🗑 Yes, delete",
        "btn_leave_game": "🚪 Leave game",
        "btn_my_recipient": "🎁 My recipient",
        "btn_mark_ready": "✅ Gift is ready",
        "btn_unmark_ready": "⏳ Mark as not ready",
        "btn_msg_recipient": "🕵️ Message recipient anonymously",
        "btn_msg_santa": "🎅 Reply to my Santa",
        "btn_gift_progress": "📊 Gift progress",
        "btn_finish_game": "🏁 Finish game",
        "btn_finish_reveal": "🎉 Finish & reveal Santas",
        "btn_finish_quiet": "🏁 Finish without reveal",
        "ask_new_wishlist": (
            "📝 Send your updated wishlist as text or a <b>photo</b> (with or without caption), "
            "or tap Skip to clear it:"
        ),
        "wish_invalid_input": "⚠️ Please send text or a photo (or tap Skip / Cancel).",
        "photo_attached": "📷 Photo attached",
        "btn_view_wish_photo": "🖼 View wishlist photo",
        "wish_photo_caption": "🖼 <b>{name}</b> — wishlist photo ({title})",
        "wishlist_updated": "✅ Your wishlist has been updated!",
        "wishlist_updated_notify_santa": (
            "🔔 Your recipient <b>{name}</b> in <b>{title}</b> updated their wishlist:\n\n"
            "📝 {wishlist}"
        ),
        "ask_new_name": "✏️ Send your new display name:",
        "name_updated": "✅ Your display name is now: <b>{name}</b>",
        "left_game": "🚪 You left <b>{title}</b>.",
        "creator_cannot_leave": "⚠️ The organizer cannot leave the game — only delete it.",
        "confirm_delete_text": (
            "⚠️ Are you sure you want to permanently delete <b>{title}</b>?\n"
            "All participant data will be lost."
        ),
        "game_deleted": "🗑 Game <b>{title}</b> was deleted.",
        "draw_need_more": "⚠️ At least 2 participants are needed for the draw (currently: {count}). 3+ recommended.",
        "draw_confirm_text": (
            "🎲 Ready to run the Secret Santa draw for <b>{title}</b>?\n\n"
            "👥 Participants: <b>{count}</b>\n"
            "{two_player_note}"
            "Once started, no new players can join and everyone will get their recipient via private message."
        ),
        "two_player_note": "ℹ️ With 2 players, you will simply be matched with each other. 3+ is more fun!\n\n",
        "draw_done_organizer": (
            "🎉 <b>Draw complete!</b>\n"
            "Notifications sent: {sent}/{total}."
        ),
        "draw_failed_some": (
            "\n\n⚠️ Could not message: {names} (they may have blocked the bot).\n"
            "They can still check their match via «🎁 My recipient»."
        ),
        "assignment_message": (
            "🎅 <b>Secret Santa draw is complete!</b>\n\n"
            "🎄 Game: <b>{title}</b>\n"
            "🎁 You are buying a gift for: <b>{recipient_name}</b>\n"
            "📝 Wishlist: {recipient_wishlist}\n"
            "💰 Budget: {budget}\n"
            "📅 Exchange date: {exchange_date}\n\n"
            "🤫 Keep it secret! Use the buttons below to chat anonymously "
            "or mark your gift as ready."
        ),
        "recipient_card": (
            "🎁 <b>Your recipient ({title})</b>\n\n"
            "👤 Name: <b>{recipient_name}</b>\n"
            "📝 Wishlist: {recipient_wishlist}\n"
            "💰 Budget: {budget}\n"
            "📅 Exchange date: {exchange_date}\n"
            "{gift_status_line}"
        ),
        "gift_marked_ready": "✅ Awesome! Your gift is marked as ready.",
        "gift_marked_pending": "⏳ Gift status changed back to not ready.",
        "gift_progress_report": (
            "📊 <b>{title} — Gift progress</b>\n"
            "Ready: <b>{ready}/{total}</b>\n\n"
            "{lines}\n\n"
            "<i>🔒 Pairings remain completely secret.</i>"
        ),
        "finish_confirm_text": (
            "🏁 How would you like to finish <b>{title}</b>?\n\n"
            "• <b>Finish &amp; reveal Santas</b> — closes the game and sends the full Santa list to everyone.\n"
            "• <b>Finish without reveal</b> — simply closes the game."
        ),
        "game_finished_quiet": "🏁 Game <b>{title}</b> is now finished!",
        "reveal_broadcast": (
            "🎉 <b>{title} — Secret Santa has ended!</b>\n\n"
            "🕵️ Here is who was whose Secret Santa:\n\n"
            "{lines}\n\n"
            "Thanks for playing! 🎄"
        ),
        "anon_prompt_to_recipient": (
            "🕵️ <b>{title}</b> — Send an anonymous message to your recipient (<b>{recipient_name}</b>).\n"
            "They won't see your name — it will arrive as «From your Secret Santa»:"
        ),
        "anon_prompt_to_santa": (
            "🎅 <b>{title}</b> — Send a message to your Secret Santa.\n"
            "It will be delivered with your name so your Santa knows it's from you:"
        ),
        "anon_text_only": "⚠️ Please send a text message (or tap Cancel).",
        "anon_sent": "✅ Message delivered!",
        "anon_delivery_failed": "⚠️ Could not deliver the message (the user may have blocked the bot).",
        "anon_from_santa": (
            "🎅 <b>Message from your Secret Santa</b>\n"
            "🎄 Game: <b>{title}</b>\n\n"
            "💬 {text}"
        ),
        "anon_from_recipient": (
            "🎁 <b>Reply from your recipient ({sender_name})</b>\n"
            "🎄 Game: <b>{title}</b>\n\n"
            "💬 {text}"
        ),
        "btn_reply_santa": "💬 Reply to Santa",
        "btn_reply_recipient": "🕵️ Reply to recipient",
        "reminder_3d_pending": (
            "⏰ <b>Reminder!</b>\n\n"
            "🎄 Only <b>3 days</b> left until the gift exchange for <b>{title}</b> ({exchange_date})!\n"
            "🎁 Your recipient: <b>{recipient_name}</b>\n"
            "Don't forget to tap «✅ Gift is ready» once you have it."
        ),
        "reminder_3d_ready": (
            "⏰ <b>Reminder!</b>\n\n"
            "🎄 Only <b>3 days</b> left until the gift exchange for <b>{title}</b> ({exchange_date})!\n"
            "✅ You already marked your gift as ready — nice work!"
        ),
        "reminder_1d_pending": (
            "🔔 <b>Gift exchange is tomorrow!</b>\n\n"
            "🎄 Game: <b>{title}</b> ({exchange_date})\n"
            "🎁 Your recipient: <b>{recipient_name}</b>\n"
            "Tap «✅ Gift is ready» once your gift is all set!"
        ),
        "reminder_1d_ready": (
            "🔔 <b>Gift exchange is tomorrow!</b>\n\n"
            "🎄 Game: <b>{title}</b> ({exchange_date})\n"
            "✅ Your gift is ready — have a wonderful exchange! 🎅"
        ),
        "only_organizer": "⚠️ Only the game organizer can do this.",
        "game_not_open": "⚠️ This action is only available while the game is open.",
        "game_not_started": "⚠️ The draw hasn't been run yet.",
        # Admin panel & broadcast
        "admin_denied": "⛔ You do not have admin permissions.",
        "admin_title": (
            "🛡 <b>Admin Panel</b>\n\n"
            "Choose a section:"
        ),
        "admin_btn_stats": "📊 Statistics",
        "admin_btn_broadcast": "📢 Broadcast",
        "admin_btn_games": "🎄 Recent games",
        "admin_btn_users": "👥 Users",
        "admin_btn_send_now": "✅ Start broadcast",
        "admin_stats_text": (
            "📊 <b>Bot Statistics</b>\n\n"
            "👥 Total users: <b>{total_users}</b>\n"
            "   🇺🇿 UZ: <b>{uz}</b> | 🇷🇺 RU: <b>{ru}</b> | 🇬🇧 EN: <b>{en}</b>\n\n"
            "🎄 Total games: <b>{total_games}</b>\n"
            "   🟡 Open: <b>{open_games}</b>\n"
            "   🟢 Started: <b>{started_games}</b>\n"
            "   🏁 Finished: <b>{finished_games}</b>\n\n"
            "🎁 Total participations: <b>{total_participants}</b>\n"
            "💬 Anonymous messages: <b>{total_anon_messages}</b>\n"
            "🗄 Database: <code>{db_backend}</code>"
        ),
        "admin_games_header": (
            "🎄 <b>Last {count} games</b>\n"
            "<i>Tap a game to delete it:</i>"
        ),
        "admin_games_empty": "📭 No games created yet.",
        "admin_game_del_confirm": (
            "⚠️ <b>Admin:</b> delete game <b>{title}</b> (code: <code>{code}</code>, {count} players)?"
        ),
        "admin_users_header": "👥 <b>Last {count} users</b>\n\n{lines}",
        "admin_users_empty": "📭 No users yet.",
        "admin_bc_choose_aud": (
            "📢 <b>Broadcast</b>\n\n"
            "Choose the target audience:"
        ),
        "admin_aud_all": "👥 All users",
        "admin_aud_active": "🎮 Active game players",
        "admin_aud_uz": "🇺🇿 Uzbek users",
        "admin_aud_ru": "🇷🇺 Russian users",
        "admin_aud_en": "🇬🇧 English users",
        "admin_bc_no_targets": "⚠️ No users found in this audience.",
        "admin_bc_ask_content": (
            "📢 Audience: <b>{audience}</b> (<b>{count}</b> users)\n\n"
            "Send the message you want to broadcast — text, photo, video, GIF, or document:"
        ),
        "admin_bc_confirm": (
            "👆 The message above will be sent to <b>{audience}</b> — <b>{count}</b> users total.\n\n"
            "Confirm broadcast?"
        ),
        "admin_bc_already_running": "⏳ Another broadcast is already running. Please wait for it to finish.",
        "admin_bc_started": "🚀 Broadcast started (sending to {count} users)...",
        "admin_bc_done": (
            "✅ <b>Broadcast complete!</b>\n\n"
            "🎯 Total: <b>{total}</b>\n"
            "📨 Delivered: <b>{sent}</b>\n"
            "🚫 Blocked / unavailable: <b>{blocked}</b>\n"
            "⚠️ Other errors: <b>{failed}</b>\n"
            "⏱ Elapsed: <b>{elapsed:.1f} s</b>"
        ),
    },
}


def normalize_lang(lang: str) -> str:
    return lang if lang in SUPPORTED_LANGS else "uz"


def t(lang: str, key: str, **kwargs: object) -> str:
    code = normalize_lang(lang)
    template = TEXTS[code].get(key) or TEXTS["uz"][key]
    if kwargs:
        return template.format(**kwargs)
    return template


def format_date_display(iso_date: str, lang: str) -> str:
    if not iso_date:
        return t(lang, "not_specified")
    parts = iso_date.split("-")
    if len(parts) == 3:
        return f"{parts[2]}.{parts[1]}.{parts[0]}"
    return iso_date
