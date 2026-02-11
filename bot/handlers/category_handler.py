import telebot
from telebot.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from db.session import get_db
from bot.services.category_service import CategoryService

def setup_category_handler(bot: telebot.TeleBot):

    # ------------------- Kategoriyalar ro‘yxatini ko‘rsatish ------------------
    @bot.message_handler(func=lambda message: message.text == "📁 Kategoriyalar")
    def show_categories(message: Message):
        db = next(get_db())
        categories = CategoryService.get_all_categories(db)
        
        markup = InlineKeyboardMarkup(row_width=1)
        for cat in categories:
            markup.add(InlineKeyboardButton(cat.name, callback_data=f"cat_view_{cat.id}"))
        
        markup.add(InlineKeyboardButton("➕ Yangi kategoriya", callback_data="cat_add"))
        
        bot.send_message(
            message.chat.id,
            "📂 *Kategoriyalar ro‘yxati:*\n\nQuyidagi tugmalardan birini tanlang.",
            reply_markup=markup,
            parse_mode="Markdown"
        )

    # ------------------- Kategoriya tanlanganda uning boshqaruv menyusi ------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("cat_view_"))
    def handle_category_view(call: CallbackQuery):
        # ID ni olish: "cat_view_123" -> split -> ["cat", "view", "123"]
        try:
            category_id = int(call.data.split("_")[2])
        except (IndexError, ValueError):
            bot.answer_callback_query(call.id, "❌ Noto‘g‘ri ma'lumot")
            return
        
        db = next(get_db())
        category = CategoryService.get_category_by_id(db, category_id)
        if not category:
            bot.answer_callback_query(call.id, "❌ Kategoriya topilmadi")
            return
        
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("✏️ Nomini o'zgartirish", callback_data=f"cat_edit_{category.id}"),
            InlineKeyboardButton("🗑 O'chirish", callback_data=f"cat_del_{category.id}"),
            InlineKeyboardButton("🔙 Orqaga", callback_data="cat_back_to_list")
        )
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"📌 *{category.name}*\n\nTanlangan kategoriya uchun amalni belgilang:",
            reply_markup=markup,
            parse_mode="Markdown"
        )
        bot.answer_callback_query(call.id)

    # ------------------- Yangi kategoriya qo‘shish ------------------
    @bot.callback_query_handler(func=lambda call: call.data == "cat_add")
    def handle_category_add(call: CallbackQuery):
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="✏️ Yangi kategoriya nomini kiriting:",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 Bekor qilish", callback_data="cat_back_to_list")
            )
        )
        bot.register_next_step_handler(call.message, process_category_name)
        bot.answer_callback_query(call.id)

    def process_category_name(message: Message):
        db = next(get_db())
        name = message.text.strip()
        if not name:
            bot.send_message(message.chat.id, "❌ Kategoriya nomi bo‘sh bo‘lishi mumkin emas.")
            return
        
        CategoryService.create_category(db, name)
        bot.send_message(message.chat.id, f"✅ Kategoriya «{name}» qo‘shildi.")
        # Ro‘yxatni yangilash
        show_categories(message)

    # ------------------- Kategoriya nomini o‘zgartirish ------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("cat_edit_"))
    def handle_category_edit(call: CallbackQuery):
        try:
            category_id = int(call.data.split("_")[2])
        except (IndexError, ValueError):
            bot.answer_callback_query(call.id, "❌ Noto‘g‘ri ma'lumot")
            return
        
        db = next(get_db())
        category = CategoryService.get_category_by_id(db, category_id)
        if not category:
            bot.answer_callback_query(call.id, "❌ Kategoriya topilmadi")
            return
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"✏️ *{category.name}* nomini o‘zgartirish uchun yangi nom kiriting:",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 Bekor qilish", callback_data=f"cat_view_{category.id}")
            ),
            parse_mode="Markdown"
        )
        bot.register_next_step_handler(call.message, process_edit_category_name, category_id)
        bot.answer_callback_query(call.id)

    def process_edit_category_name(message: Message, category_id: int):
        db = next(get_db())
        new_name = message.text.strip()
        if not new_name:
            bot.send_message(message.chat.id, "❌ Kategoriya nomi bo‘sh bo‘lishi mumkin emas.")
            return
        
        updated = CategoryService.update_category(db, category_id, new_name)
        if updated:
            bot.send_message(message.chat.id, f"✅ Kategoriya nomi «{new_name}» ga o‘zgartirildi.")
        else:
            bot.send_message(message.chat.id, "❌ Kategoriya topilmadi.")
        # Kategoriyalar ro‘yxatiga qaytish
        show_categories(message)

    # ------------------- Kategoriyani o‘chirish (tasdiqlash) ------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("cat_del_"))
    def handle_category_delete_confirm(call: CallbackQuery):
        # Bu yerda ikkala holat: "cat_del_123" va "cat_del_confirm_123" kelishi mumkin.
        # Farqlash uchun qismlar soniga qarab ishlaymiz.
        parts = call.data.split("_")
        
        # "cat_del_confirm_123" formati
        if len(parts) == 4 and parts[2] == "confirm":
            category_id = int(parts[3])
            # Tasdiqlash callbackini boshqa handlerda ishlaymiz
            handle_category_delete(call, category_id)
            return
        
        # "cat_del_123" formati
        elif len(parts) == 3:
            try:
                category_id = int(parts[2])
            except ValueError:
                bot.answer_callback_query(call.id, "❌ Noto‘g‘ri ID")
                return
            
            db = next(get_db())
            category = CategoryService.get_category_by_id(db, category_id)
            if not category:
                bot.answer_callback_query(call.id, "❌ Kategoriya topilmadi")
                return
            
            markup = InlineKeyboardMarkup(row_width=2)
            markup.add(
                InlineKeyboardButton("✅ Ha, o‘chirish", callback_data=f"cat_del_confirm_{category.id}"),
                InlineKeyboardButton("❌ Bekor qilish", callback_data=f"cat_view_{category.id}")
            )
            
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=f"⚠️ *{category.name}* kategoriyasini o‘chirishni xohlaysizmi?\n\n"
                     f"(Ushbu kategoriyaga biriktirilgan mahsulotlar o‘chmaydi, faqat bog‘lanishlar o‘chadi)",
                reply_markup=markup,
                parse_mode="Markdown"
            )
            bot.answer_callback_query(call.id)
        else:
            bot.answer_callback_query(call.id, "❌ Noto‘g‘ri so‘rov")

    # ------------------- Kategoriyani o‘chirish (tasdiqlangan) ------------------
    def handle_category_delete(call: CallbackQuery, category_id: int):
        db = next(get_db())
        success = CategoryService.delete_category(db, category_id)
        if success:
            bot.answer_callback_query(call.id, "✅ Kategoriya o‘chirildi")
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text="✅ Kategoriya muvaffaqiyatli o‘chirildi.",
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 Kategoriyalar ro‘yxati", callback_data="cat_back_to_list")
                )
            )
        else:
            bot.answer_callback_query(call.id, "❌ Xatolik yuz berdi")

    # ------------------- Orqaga – kategoriyalar ro‘yxatiga qaytish ------------------
    @bot.callback_query_handler(func=lambda call: call.data == "cat_back_to_list")
    def handle_back_to_list(call: CallbackQuery):
        bot.answer_callback_query(call.id)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        # Ro‘yxatni qayta ko‘rsatish
        fake_message = Message(
            message_id=call.message.message_id,
            from_user=call.from_user,
            chat=call.message.chat,
            date=call.message.date,
            content_type='text',
            options={},
            json_string=''
        )
        fake_message.text = "📁 Kategoriyalar"
        show_categories(fake_message)