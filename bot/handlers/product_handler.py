import telebot
from telebot.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from db.session import get_db
from bot.services.product_service import ProductService
from bot.services.category_service import CategoryService
from db.models.product import UnitType

# -------------------- Holat saqlash uchun (vaqtinchalik) --------------------
user_states = {}  # {chat_id: {'action': 'add_product', 'step': ...}} yoki edit holati

def setup_product_handler(bot: telebot.TeleBot):

    # ------------------- Mahsulotlar ro‘yxatini ko‘rsatish ------------------
    @bot.message_handler(func=lambda message: message.text == "📦 Mahsulotlar")
    def show_products(message: Message):
        db = next(get_db())
        products = ProductService.get_all_products(db)
        
        markup = InlineKeyboardMarkup(row_width=1)
        for prod in products:
            # Kategoriya nomlarini chiroyli qilib ko‘rsatamiz
            cat_names = ", ".join([c.name for c in prod.categories]) if prod.categories else "Kategoriyasiz"
            btn_text = f"{prod.name} ({prod.quantity} {prod.unit.value}) - {cat_names}"
            markup.add(InlineKeyboardButton(btn_text, callback_data=f"prod_view_{prod.id}"))
        
        markup.add(InlineKeyboardButton("➕ Yangi mahsulot", callback_data="prod_add"))
        markup.add(InlineKeyboardButton("🔙 Asosiy menyu", callback_data="main_menu"))
        
        bot.send_message(
            message.chat.id,
            "📦 *Mahsulotlar ro‘yxati:*\n\nQuyidagi mahsulotlardan birini tanlang yoki yangisini qo‘shing.",
            reply_markup=markup,
            parse_mode="Markdown"
        )

    # ------------------- Mahsulot tafsilotlari va amallar ------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("prod_view_"))
    def handle_product_view(call: CallbackQuery):
        try:
            product_id = int(call.data.split("_")[2])
        except:
            bot.answer_callback_query(call.id, "❌ Xatolik yuz berdi")
            return
        
        db = next(get_db())
        product = ProductService.get_product_by_id(db, product_id)
        if not product:
            bot.answer_callback_query(call.id, "❌ Mahsulot topilmadi")
            return
        
        # Kategoriyalarni chiroyli formatda
        cat_list = ", ".join([c.name for c in product.categories]) if product.categories else "Kategoriyasiz"
        
        text = f"""
📌 *{product.name}*

🔹 Sotuv narxi: {product.sell_price} so‘m
🔸 Kelish narxi: {product.cost_price or 'Noma’lum'} so‘m
📦 Miqdori: {product.quantity} {product.unit.value}
⚠️ Ogohlantirish: {product.warn_count} donadan kam bo‘lsa
🏷 Kategoriya(lar): {cat_list}
📅 Qo‘shilgan: {product.created_at.strftime('%d.%m.%Y')}
        """
        
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("✏️ Tahrirlash", callback_data=f"prod_edit_{product.id}"),
            InlineKeyboardButton("🗑 O‘chirish", callback_data=f"prod_del_{product.id}"),
            InlineKeyboardButton("📈 Soni qo‘shish", callback_data=f"prod_add_stock_{product.id}"),
            InlineKeyboardButton("🔙 Orqaga", callback_data="prod_back_to_list")
        )
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=markup,
            parse_mode="Markdown"
        )
        bot.answer_callback_query(call.id)

    # ------------------- Mahsulot qo‘shish – boshlash ------------------
    @bot.callback_query_handler(func=lambda call: call.data == "prod_add")
    def handle_product_add_start(call: CallbackQuery):
        chat_id = call.message.chat.id
        user_states[chat_id] = {'action': 'add_product', 'step': 'name'}
        
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text="✏️ *Yangi mahsulot qo‘shish*\n\n1/6: Mahsulot nomini kiriting:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 Bekor qilish", callback_data="prod_back_to_list")
            )
        )
        bot.answer_callback_query(call.id)

    # ------------------- Nom kiritish ------------------
    @bot.message_handler(func=lambda message: user_states.get(message.chat.id, {}).get('action') == 'add_product' and user_states[message.chat.id]['step'] == 'name')
    def process_product_name(message: Message):
        chat_id = message.chat.id
        name = message.text.strip()
        if not name:
            bot.send_message(chat_id, "❌ Mahsulot nomi bo‘sh bo‘lishi mumkin emas. Qayta kiriting:")
            return
        
        user_states[chat_id]['name'] = name
        user_states[chat_id]['step'] = 'sell_price'
        bot.send_message(chat_id, "2/6: Sotuv narxini kiriting (faqat son, so‘mda):")

    # ------------------- Sotuv narxi ------------------
    @bot.message_handler(func=lambda message: user_states.get(message.chat.id, {}).get('action') == 'add_product' and user_states[message.chat.id]['step'] == 'sell_price')
    def process_sell_price(message: Message):
        chat_id = message.chat.id
        try:
            price = float(message.text.strip())
            if price <= 0:
                raise ValueError
        except:
            bot.send_message(chat_id, "❌ Noto‘g‘ri narx. Iltimos, musbat son kiriting:")
            return
        
        user_states[chat_id]['sell_price'] = price
        user_states[chat_id]['step'] = 'cost_price'
        bot.send_message(chat_id, "3/6: Kelish narxini kiriting (so‘m, agar noma’lum bo‘lsa 0 kiriting):")

    # ------------------- Kelish narxi (ixtiyoriy) ------------------
    @bot.message_handler(func=lambda message: user_states.get(message.chat.id, {}).get('action') == 'add_product' and user_states[message.chat.id]['step'] == 'cost_price')
    def process_cost_price(message: Message):
        chat_id = message.chat.id
        try:
            cost = float(message.text.strip())
            if cost < 0:
                raise ValueError
        except:
            bot.send_message(chat_id, "❌ Noto‘g‘ri narx. Iltimos, 0 yoki musbat son kiriting:")
            return
        
        user_states[chat_id]['cost_price'] = cost if cost > 0 else None
        user_states[chat_id]['step'] = 'quantity'
        bot.send_message(chat_id, "4/6: Boshlang‘ich miqdorini kiriting (dona/...):")

    # ------------------- Miqdor ------------------
    @bot.message_handler(func=lambda message: user_states.get(message.chat.id, {}).get('action') == 'add_product' and user_states[message.chat.id]['step'] == 'quantity')
    def process_quantity(message: Message):
        chat_id = message.chat.id
        try:
            qty = int(message.text.strip())
            if qty < 0:
                raise ValueError
        except:
            bot.send_message(chat_id, "❌ Noto‘g‘ri miqdor. Musbat butun son kiriting:")
            return
        
        user_states[chat_id]['quantity'] = qty
        user_states[chat_id]['step'] = 'unit'
        
        # O‘lchov birligini tanlash uchun inline tugmalar
        markup = InlineKeyboardMarkup(row_width=3)
        units = ProductService.get_units()
        for value, label in units:
            markup.add(InlineKeyboardButton(label.capitalize(), callback_data=f"unit_{value}"))
        
        bot.send_message(chat_id, "5/6: O‘lchov birligini tanlang:", reply_markup=markup)

    # ------------------- O‘lchov birligi (callback) ------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("unit_"))
    def process_unit(call: CallbackQuery):
        chat_id = call.message.chat.id
        unit_value = call.data.split("_")[1]
        
        if chat_id not in user_states or user_states[chat_id].get('action') != 'add_product' or user_states[chat_id]['step'] != 'unit':
            bot.answer_callback_query(call.id, "❌ Xatolik, qaytadan urinib ko‘ring.")
            return
        
        user_states[chat_id]['unit'] = unit_value
        user_states[chat_id]['step'] = 'category'
        user_states[chat_id]['selected_categories'] = []  # tanlangan kategoriya ID lari
        
        db = next(get_db())
        categories = CategoryService.get_all_categories(db)
        
        markup = InlineKeyboardMarkup(row_width=1)
        
        if categories:
            for cat in categories:
                markup.add(InlineKeyboardButton(cat.name, callback_data=f"sel_cat_{cat.id}"))
            markup.add(InlineKeyboardButton("✅ Kategoriya tanlashni tugatish", callback_data="sel_cat_done"))
            markup.add(InlineKeyboardButton("⏭ Kategoriyasiz o‘tkazib yuborish", callback_data="sel_cat_skip"))
            text = "6/6: Mahsulot uchun bir yoki bir nechta kategoriya tanlang:\n(Tanlaganlaringiz belgilanadi, tugatish tugmasini bosing)"
        else:
            # Hech qanday kategoriya yo‘q – to‘g‘ridan-to‘g‘ri o‘tkazib yuborish
            markup.add(InlineKeyboardButton("⏭ Davom etish (kategoriyasiz)", callback_data="sel_cat_skip"))
            text = "6/6: Hozircha hech qanday kategoriya mavjud emas. Davom etishingiz mumkin."
        
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text=text,
            reply_markup=markup
        )
        bot.answer_callback_query(call.id)

    # ------------------- Kategoriya tanlash ------------------
    selected_categories = {}  # {chat_id: [cat_id1, cat_id2]}

    @bot.callback_query_handler(func=lambda call: call.data.startswith("sel_cat_"))
    def handle_category_selection(call: CallbackQuery):
        chat_id = call.message.chat.id
        parts = call.data.split("_")
        action = parts[2]  # cat_id, done, skip
        
        # Holatni tekshirish
        if chat_id not in user_states or user_states[chat_id].get('action') != 'add_product' or user_states[chat_id]['step'] != 'category':
            bot.answer_callback_query(call.id, "❌ Xatolik, qaytadan boshlang.")
            return
        
        # 1. Kategoriya tanlash / bekor qilish
        if action not in ['done', 'skip']:
            try:
                cat_id = int(action)
            except ValueError:
                bot.answer_callback_query(call.id, "❌ Noto‘g‘ri ma'lumot")
                return
            
            selected = user_states[chat_id].get('selected_categories', [])
            if cat_id in selected:
                selected.remove(cat_id)
                bot.answer_callback_query(call.id, "❌ Kategoriya olib tashlandi")
            else:
                selected.append(cat_id)
                bot.answer_callback_query(call.id, "✅ Kategoriya tanlandi")
            user_states[chat_id]['selected_categories'] = selected
            
            # Tugmalarni yangilash (tanlanganlarni belgilash)
            db = next(get_db())
            categories = CategoryService.get_all_categories(db)
            markup = InlineKeyboardMarkup(row_width=1)
            for cat in categories:
                check = "✅ " if cat.id in selected else ""
                markup.add(InlineKeyboardButton(f"{check}{cat.name}", callback_data=f"sel_cat_{cat.id}"))
            markup.add(InlineKeyboardButton("✅ Kategoriya tanlashni tugatish", callback_data="sel_cat_done"))
            markup.add(InlineKeyboardButton("⏭ Kategoriyasiz o‘tkazib yuborish", callback_data="sel_cat_skip"))
            
            bot.edit_message_reply_markup(
                chat_id=chat_id,
                message_id=call.message.message_id,
                reply_markup=markup
            )
            return
        
        # 2. O‘tkazib yuborish (kategoriyasiz)
        if action == 'skip':
            user_states[chat_id]['selected_categories'] = []
            # Done ga o‘xshab mahsulotni yaratamiz
            # Done handleriga yuboramiz
            new_call = call
            new_call.data = "sel_cat_done"
            handle_category_selection(new_call)
            return
        
        # 3. Tanlash tugadi – mahsulotni yaratish
        if action == 'done':
            state = user_states[chat_id]
            cat_ids = state.get('selected_categories', [])
            
            db = next(get_db())
            try:
                product = ProductService.create_product(
                    db=db,
                    name=state['name'],
                    sell_price=state['sell_price'],
                    cost_price=state.get('cost_price'),
                    quantity=state['quantity'],
                    unit=UnitType(state['unit']),
                    warn_count=10,
                    category_ids=cat_ids if cat_ids else None
                )
                
                # Holatni tozalash
                del user_states[chat_id]
                
                bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=call.message.message_id,
                    text=f"✅ Mahsulot «{product.name}» muvaffaqiyatli qo‘shildi!",
                    reply_markup=InlineKeyboardMarkup().add(
                        InlineKeyboardButton("🔙 Mahsulotlar ro‘yxati", callback_data="prod_back_to_list")
                    )
                )
                bot.answer_callback_query(call.id, "✅ Qo‘shildi")
            except Exception as e:
                bot.answer_callback_query(call.id, "❌ Xatolik yuz berdi")
                bot.send_message(chat_id, f"❌ Mahsulot qo‘shishda xatolik: {str(e)}")
    # -------------------- Mahsulotni tahrirlash – boshlash --------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("prod_edit_"))
    def handle_product_edit_start(call: CallbackQuery):
        try:
            product_id = int(call.data.split("_")[2])
        except:
            bot.answer_callback_query(call.id, "❌ Xatolik")
            return

        chat_id = call.message.chat.id
        db = next(get_db())
        product = ProductService.get_product_by_id(db, product_id)
        if not product:
            bot.answer_callback_query(call.id, "❌ Mahsulot topilmadi")
            return

        # Holatni saqlash
        user_states[chat_id] = {
            'action': 'edit_product',
            'product_id': product_id,
            'step': 'name',
            'product': product  # kerakli maʼlumotlar uchun
        }

        markup = InlineKeyboardMarkup(row_width=1)
        markup.add(
            InlineKeyboardButton("⏭ O‘tkazib yuborish", callback_data="edit_skip_name"),
            InlineKeyboardButton("🔙 Bekor qilish", callback_data=f"prod_view_{product_id}")
        )

        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text=f"✏️ *{product.name}* mahsulotini tahrirlash\n\n"
                f"1/6: Yangi nom kiriting:\n"
                f"📌 Hozirgi nom: {product.name}",
            parse_mode="Markdown",
            reply_markup=markup
        )
        bot.answer_callback_query(call.id)


    # -------------------- O‘tkazib yuborish tugmasi uchun handler --------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("edit_skip_"))
    def handle_edit_skip(call: CallbackQuery):
        chat_id = call.message.chat.id
        field = call.data.split("_")[2]  # name, sell_price, cost_price, quantity, unit, category

        state = user_states.get(chat_id)
        if not state or state.get('action') != 'edit_product':
            bot.answer_callback_query(call.id, "❌ Xatolik, qaytadan boshlang")
            return

        # O‘tkazib yuborilgan maydon – hech qanday o‘zgarish yo‘q
        state[field] = None

        # Keyingi qadamga o‘tish
        next_step = get_next_edit_step(state['step'])
        if next_step:
            state['step'] = next_step
            bot.answer_callback_query(call.id, "⏭ O‘tkazib yuborildi")
            send_edit_step_message(bot, chat_id, call.message, state)
        else:
            # Tahrirlash tugadi – saqlash
            bot.answer_callback_query(call.id, "✅ Tahrirlash yakunlandi")
            finish_edit_product(bot, chat_id, call.message, state)


    # -------------------- Keyingi qadamni aniqlash --------------------
    def get_next_edit_step(current_step):
        steps = ['name', 'sell_price', 'cost_price', 'quantity', 'unit', 'category']
        try:
            idx = steps.index(current_step)
            return steps[idx + 1] if idx + 1 < len(steps) else None
        except ValueError:
            return None


    # -------------------- Tahrirlash qadamini yuborish --------------------
    def send_edit_step_message(bot, chat_id, message, state):
        step = state['step']
        product = state['product']
        db = next(get_db())
        product = ProductService.get_product_by_id(db, product.id)  # Yangilangan maʼlumot

        markup = InlineKeyboardMarkup(row_width=1)
        markup.add(InlineKeyboardButton("⏭ O‘tkazib yuborish", callback_data=f"edit_skip_{step}"))
        markup.add(InlineKeyboardButton("🔙 Bekor qilish", callback_data=f"prod_view_{product.id}"))

        if step == 'sell_price':
            text = f"2/6: Yangi sotuv narxini kiriting (so‘m):\n📌 Hozirgi: {product.sell_price}"
        elif step == 'cost_price':
            text = f"3/6: Yangi kelish narxini kiriting (so‘m):\n📌 Hozirgi: {product.cost_price or 'Noma’lum'}"
        elif step == 'quantity':
            text = f"4/6: Yangi miqdorni kiriting:\n📌 Hozirgi: {product.quantity} {product.unit.value}"
        elif step == 'unit':
            # Birlik tanlash uchun tugmalar
            return send_unit_selection(bot, chat_id, message, state, edit_mode=True)
        elif step == 'category':
            # Kategoriya tanlash
            return send_category_selection(bot, chat_id, message, state, edit_mode=True)
        else:
            # Bu yerga kelmasligi kerak
            return

        bot.edit_message_text(
            chat_id=chat_id,
            message_id=message.message_id,
            text=text,
            parse_mode="Markdown",
            reply_markup=markup
        )


    # -------------------- O‘lchov birligini tanlash (tahrirlash) --------------------
    def send_unit_selection(bot, chat_id, message, state, edit_mode=False):
        markup = InlineKeyboardMarkup(row_width=3)
        for value, label in ProductService.get_units():
            callback = f"edit_unit_{value}" if edit_mode else f"unit_{value}"
            markup.add(InlineKeyboardButton(label.capitalize(), callback_data=callback))

        if edit_mode:
            markup.add(InlineKeyboardButton("⏭ O‘tkazib yuborish", callback_data="edit_skip_unit"))
            markup.add(InlineKeyboardButton("🔙 Bekor qilish", callback_data=f"prod_view_{state['product_id']}"))

        bot.edit_message_text(
            chat_id=chat_id,
            message_id=message.message_id,
            text="5/6: Yangi o‘lchov birligini tanlang:",
            reply_markup=markup
        )


    # -------------------- Kategoriya tanlash (tahrirlash) --------------------
    def send_category_selection(bot, chat_id, message, state, edit_mode=False):
        db = next(get_db())
        categories = CategoryService.get_all_categories(db)
        product_id = state['product_id']
        product = ProductService.get_product_by_id(db, product_id)
        current_cat_ids = [c.id for c in product.categories] if product else []

        markup = InlineKeyboardMarkup(row_width=1)
        for cat in categories:
            check = "✅ " if cat.id in current_cat_ids else ""
            callback = f"edit_cat_{cat.id}" if edit_mode else f"sel_cat_{cat.id}"
            markup.add(InlineKeyboardButton(f"{check}{cat.name}", callback_data=callback))

        if edit_mode:
            markup.add(InlineKeyboardButton("✅ Tahrirlashni tugatish", callback_data="edit_cat_done"))
            markup.add(InlineKeyboardButton("⏭ O‘tkazib yuborish", callback_data="edit_skip_category"))
            markup.add(InlineKeyboardButton("🔙 Bekor qilish", callback_data=f"prod_view_{product_id}"))
            text = "6/6: Kategoriyalarni tahrirlang (tanlash/o‘chirish). Tugatish tugmasini bosing."
        else:
            markup.add(InlineKeyboardButton("✅ Kategoriya tanlashni tugatish", callback_data="sel_cat_done"))
            markup.add(InlineKeyboardButton("⏭ Kategoriyasiz o‘tkazib yuborish", callback_data="sel_cat_skip"))
            text = "6/6: Mahsulot uchun kategoriya(lar) tanlang:"

        bot.edit_message_text(
            chat_id=chat_id,
            message_id=message.message_id,
            text=text,
            reply_markup=markup
        )


    # -------------------- Matn kiritish orqali tahrirlash (1-4 qadamlar) --------------------
    @bot.message_handler(func=lambda message: user_states.get(message.chat.id, {}).get('action') == 'edit_product' and
                        user_states[message.chat.id]['step'] in ['name', 'sell_price', 'cost_price', 'quantity'])
    def process_edit_field(message: Message):
        chat_id = message.chat.id
        state = user_states.get(chat_id)
        if not state:
            return

        step = state['step']
        value = message.text.strip()

        # Qiymatni tekshirish va saqlash
        if step == 'name':
            if not value:
                bot.send_message(chat_id, "❌ Nom bo‘sh bo‘lishi mumkin emas. Qayta kiriting:")
                return
            state['name'] = value
        elif step == 'sell_price':
            try:
                price = float(value)
                if price <= 0:
                    raise ValueError
                state['sell_price'] = price
            except:
                bot.send_message(chat_id, "❌ Noto‘g‘ri narx. Musbat son kiriting:")
                return
        elif step == 'cost_price':
            try:
                cost = float(value)
                if cost < 0:
                    raise ValueError
                state['cost_price'] = cost if cost > 0 else None
            except:
                bot.send_message(chat_id, "❌ Noto‘g‘ri narx. 0 yoki musbat son kiriting:")
                return
        elif step == 'quantity':
            try:
                qty = int(value)
                if qty < 0:
                    raise ValueError
                state['quantity'] = qty
            except:
                bot.send_message(chat_id, "❌ Noto‘g‘ri miqdor. 0 yoki musbat butun son kiriting:")
                return

        # Keyingi qadamga o‘tish
        next_step = get_next_edit_step(step)
        if next_step:
            state['step'] = next_step
            # Joriy xabarni yangilash (agar kerak bo‘lsa)
            bot.delete_message(chat_id, message.message_id)
            send_edit_step_message(bot, chat_id, message, state)
        else:
            # Tahrirlash tugadi
            finish_edit_product(bot, chat_id, message, state)


    # -------------------- O‘lchov birligini callback orqali tanlash --------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("edit_unit_"))
    def process_edit_unit(call: CallbackQuery):
        chat_id = call.message.chat.id
        unit_value = call.data.split("_")[2]

        state = user_states.get(chat_id)
        if not state or state.get('action') != 'edit_product' or state['step'] != 'unit':
            bot.answer_callback_query(call.id, "❌ Xatolik")
            return

        state['unit'] = unit_value
        bot.answer_callback_query(call.id, f"✅ {unit_value.capitalize()} tanlandi")

        # Keyingi qadam – kategoriya
        next_step = get_next_edit_step('unit')
        if next_step:
            state['step'] = next_step
            send_category_selection(bot, chat_id, call.message, state, edit_mode=True)
        else:
            finish_edit_product(bot, chat_id, call.message, state)


    # -------------------- Kategoriya tanlash (tahrirlash) --------------------
    selected_edit_categories = {}  # chat_id -> list of category ids (vaqtinchalik)

    @bot.callback_query_handler(func=lambda call: call.data.startswith("edit_cat_"))
    def handle_edit_category(call: CallbackQuery):
        chat_id = call.message.chat.id
        data = call.data
        if data == "edit_cat_done":
            # Kategoriya tahrirlashni tugatish
            state = user_states.get(chat_id)
            if not state or state.get('action') != 'edit_product':
                bot.answer_callback_query(call.id, "❌ Xatolik")
                return

            # Tanlangan kategoriyalarni olish
            cat_ids = selected_edit_categories.get(chat_id, [])
            state['category_ids'] = cat_ids if cat_ids else None

            # Tozalash
            if chat_id in selected_edit_categories:
                del selected_edit_categories[chat_id]

            # Tahrirlashni yakunlash
            finish_edit_product(bot, chat_id, call.message, state)
            bot.answer_callback_query(call.id, "✅ Saqlandi")
            return

        # Kategoriya tanlash / olib tashlash
        try:
            cat_id = int(data.split("_")[2])
        except:
            bot.answer_callback_query(call.id, "❌ Xatolik")
            return

        if chat_id not in selected_edit_categories:
            selected_edit_categories[chat_id] = []

        if cat_id in selected_edit_categories[chat_id]:
            selected_edit_categories[chat_id].remove(cat_id)
            bot.answer_callback_query(call.id, "❌ Kategoriya olib tashlandi")
        else:
            selected_edit_categories[chat_id].append(cat_id)
            bot.answer_callback_query(call.id, "✅ Kategoriya tanlandi")

        # Tugmalarni yangilash
        db = next(get_db())
        categories = CategoryService.get_all_categories(db)
        product_id = user_states[chat_id]['product_id']
        markup = InlineKeyboardMarkup(row_width=1)
        for cat in categories:
            check = "✅ " if cat.id in selected_edit_categories.get(chat_id, []) else ""
            markup.add(InlineKeyboardButton(f"{check}{cat.name}", callback_data=f"edit_cat_{cat.id}"))
        markup.add(InlineKeyboardButton("✅ Tahrirlashni tugatish", callback_data="edit_cat_done"))
        markup.add(InlineKeyboardButton("⏭ O‘tkazib yuborish", callback_data="edit_skip_category"))
        markup.add(InlineKeyboardButton("🔙 Bekor qilish", callback_data=f"prod_view_{product_id}"))

        bot.edit_message_reply_markup(
            chat_id=chat_id,
            message_id=call.message.message_id,
            reply_markup=markup
        )


    # -------------------- Tahrirlashni yakunlash va bazaga yozish --------------------
    def finish_edit_product(bot, chat_id, message, state):
        db = next(get_db())
        update_data = {}
        if state.get('name') is not None:
            update_data['name'] = state['name']
        if state.get('sell_price') is not None:
            update_data['sell_price'] = state['sell_price']
        if state.get('cost_price') is not None:
            update_data['cost_price'] = state['cost_price'] if state['cost_price'] else None
        if state.get('quantity') is not None:
            update_data['quantity'] = state['quantity']
        if state.get('unit') is not None:
            update_data['unit'] = UnitType(state['unit'])
        if state.get('category_ids') is not None:
            update_data['category_ids'] = state['category_ids']

        product = ProductService.update_product(db, state['product_id'], **update_data)

        # Holatni tozalash
        del user_states[chat_id]

        bot.send_message(
            chat_id,
            f"✅ Mahsulot «{product.name}» muvaffaqiyatli tahrirlandi!",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 Mahsulotga qaytish", callback_data=f"prod_view_{product.id}")
            )
        )

    # ------------------- Tahrirlash – nom ------------------
    @bot.message_handler(func=lambda message: user_states.get(message.chat.id, {}).get('action') == 'edit_product' and user_states[message.chat.id]['step'] == 'name')
    def process_edit_name(message: Message):
        chat_id = message.chat.id
        new_name = message.text.strip()
        if new_name == "0":
            user_states[chat_id]['name'] = None
        else:
            user_states[chat_id]['name'] = new_name
        user_states[chat_id]['step'] = 'sell_price'
        bot.send_message(chat_id, "2/6: Yangi sotuv narxi (0 o‘zgartirmaslik):")

    # ------------------- Tahrirlash – sotuv narxi ------------------
    @bot.message_handler(func=lambda message: user_states.get(message.chat.id, {}).get('action') == 'edit_product' and user_states[message.chat.id]['step'] == 'sell_price')
    def process_edit_sell_price(message: Message):
        chat_id = message.chat.id
        val = message.text.strip()
        try:
            price = float(val) if val != "0" else None
            if price is not None and price <= 0:
                raise ValueError
        except:
            bot.send_message(chat_id, "❌ Noto‘g‘ri narx. 0 yoki musbat son kiriting:")
            return
        user_states[chat_id]['sell_price'] = price
        user_states[chat_id]['step'] = 'cost_price'
        bot.send_message(chat_id, "3/6: Yangi kelish narxi (0 o‘zgartirmaslik):")

    # ------------------- Tahrirlash – kelish narxi ------------------
    @bot.message_handler(func=lambda message: user_states.get(message.chat.id, {}).get('action') == 'edit_product' and user_states[message.chat.id]['step'] == 'cost_price')
    def process_edit_cost_price(message: Message):
        chat_id = message.chat.id
        val = message.text.strip()
        try:
            cost = float(val) if val != "0" else None
            if cost is not None and cost < 0:
                raise ValueError
        except:
            bot.send_message(chat_id, "❌ Noto‘g‘ri narx. 0 yoki musbat son kiriting:")
            return
        user_states[chat_id]['cost_price'] = cost
        user_states[chat_id]['step'] = 'quantity'
        bot.send_message(chat_id, "4/6: Yangi miqdor (0 o‘zgartirmaslik):")

    # ------------------- Tahrirlash – miqdor ------------------
    @bot.message_handler(func=lambda message: user_states.get(message.chat.id, {}).get('action') == 'edit_product' and user_states[message.chat.id]['step'] == 'quantity')
    def process_edit_quantity(message: Message):
        chat_id = message.chat.id
        val = message.text.strip()
        try:
            qty = int(val) if val != "0" else None
            if qty is not None and qty < 0:
                raise ValueError
        except:
            bot.send_message(chat_id, "❌ Noto‘g‘ri miqdor. 0 yoki musbat butun son kiriting:")
            return
        user_states[chat_id]['quantity'] = qty
        user_states[chat_id]['step'] = 'unit'
        
        # O‘lchov birligini tanlash
        markup = InlineKeyboardMarkup(row_width=3)
        for value, label in ProductService.get_units():
            markup.add(InlineKeyboardButton(label.capitalize(), callback_data=f"edit_unit_{value}"))
        bot.send_message(chat_id, "5/6: Yangi o‘lchov birligi (yoki o‘zgartirmaslik uchun birini tanlang):", reply_markup=markup)

    @bot.callback_query_handler(func=lambda call: call.data.startswith("edit_skip_"))
    def handle_edit_skip(call: CallbackQuery):
        chat_id = call.message.chat.id
        field = call.data.split("_")[2]  # name, sell_price, cost_price, quantity, unit, category
        state = user_states.get(chat_id)
        if not state or state.get('action') != 'edit_product':
            bot.answer_callback_query(call.id, "❌ Xatolik")
            return
        
        # Set the field to None to indicate no change
        state[field] = None
        # Move to next step
        next_step = get_next_edit_step(state['step'])
        state['step'] = next_step
        bot.answer_callback_query(call.id, "⏭ O‘tkazib yuborildi")
        
        # Trigger the next step message
        send_edit_step_message(bot, chat_id, call.message, state)

    # ------------------- Tahrirlash – kategoriya tanlash ------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("edit_cat_"))
    def handle_edit_category(call: CallbackQuery):
        chat_id = call.message.chat.id
        if call.data == "edit_cat_done":
            # Tahrirlashni yakunlash
            state = user_states.get(chat_id)
            if not state or state['action'] != 'edit_product':
                bot.answer_callback_query(call.id, "❌ Xatolik")
                return
            
            # Tanlangan kategoriyalarni olish
            # Hozirgi tanlanganlarni callback data dan olish qiyin, shuning uchun bazadagi joriy kategoriyalarni o‘zgartirish
            # Bu yerda soddaroq yechim: foydalanuvchi hech qanday kategoriya tanlamasa, avvalgisi saqlanadi.
            # Lekin biz foydalanuvchi tanlagan o‘zgarishlarni qanday bilamiz?
            # Qulaylik uchun, hozircha kategoriyalarni o‘zgartirmaymiz yoki alohida oyna ochamiz.
            # Soddaroq yondashuv: kategoriya tahrirlashni keyingi versiyaga qoldirish.
            # Hozircha kategoriyalarni o‘zgartirmasdan qolgan ma'lumotlarni yangilaymiz.
            
            db = next(get_db())
            update_data = {}
            if state.get('name'):
                update_data['name'] = state['name']
            if state.get('sell_price'):
                update_data['sell_price'] = state['sell_price']
            if state.get('cost_price'):
                update_data['cost_price'] = state['cost_price']
            if state.get('quantity'):
                update_data['quantity'] = state['quantity']
            if state.get('unit'):
                update_data['unit'] = UnitType(state['unit'])
            
            product = ProductService.update_product(db, state['product_id'], **update_data)
            
            # Tozalash
            del user_states[chat_id]
            
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=call.message.message_id,
                text=f"✅ Mahsulot «{product.name}» tahrirlandi!",
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 Mahsulotga qaytish", callback_data=f"prod_view_{product.id}")
                )
            )
            bot.answer_callback_query(call.id, "✅ Saqlandi")
            return
        
        # Kategoriya tanlash – bu yerda oddiy tanlash/o‘chirish logikasi yozilishi mumkin
        # Hozircha o‘tkazib yuboramiz.
        pass

    # ------------------- Mahsulot o‘chirish ------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("prod_del_"))
    def handle_product_delete(call: CallbackQuery):
        try:
            product_id = int(call.data.split("_")[2])
        except:
            bot.answer_callback_query(call.id, "❌ Xatolik")
            return
        
        db = next(get_db())
        product = ProductService.get_product_by_id(db, product_id)
        if not product:
            bot.answer_callback_query(call.id, "❌ Mahsulot topilmadi")
            return
        
        markup = InlineKeyboardMarkup(row_width=2)
        markup.add(
            InlineKeyboardButton("✅ Ha, o‘chirish", callback_data=f"prod_del_confirm_{product.id}"),
            InlineKeyboardButton("❌ Bekor qilish", callback_data=f"prod_view_{product.id}")
        )
        
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=f"⚠️ *{product.name}* mahsulotini o‘chirishni xohlaysizmi?\n\n"
                 f"(Barcha maʼlumotlar arxivlanadi, faqat admin ko‘ra oladi)",
            reply_markup=markup,
            parse_mode="Markdown"
        )
        bot.answer_callback_query(call.id)

    @bot.callback_query_handler(func=lambda call: call.data.startswith("prod_del_confirm_"))
    def handle_product_delete_confirm(call: CallbackQuery):
        try:
            product_id = int(call.data.split("_")[3])
        except:
            bot.answer_callback_query(call.id, "❌ Xatolik")
            return
        
        db = next(get_db())
        success = ProductService.delete_product(db, product_id)
        if success:
            bot.answer_callback_query(call.id, "✅ O‘chirildi")
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text="✅ Mahsulot muvaffaqiyatli o‘chirildi.",
                reply_markup=InlineKeyboardMarkup().add(
                    InlineKeyboardButton("🔙 Mahsulotlar ro‘yxati", callback_data="prod_back_to_list")
                )
            )
        else:
            bot.answer_callback_query(call.id, "❌ Xatolik yuz berdi")

    # ------------------- Soni qo‘shish (qabul qilish) ------------------
    @bot.callback_query_handler(func=lambda call: call.data.startswith("prod_add_stock_"))
    def handle_add_stock(call: CallbackQuery):
        try:
            product_id = int(call.data.split("_")[3])
        except:
            bot.answer_callback_query(call.id, "❌ Xatolik")
            return
        
        chat_id = call.message.chat.id
        user_states[chat_id] = {'action': 'add_stock', 'product_id': product_id}
        
        bot.edit_message_text(
            chat_id=chat_id,
            message_id=call.message.message_id,
            text="📈 Qancha miqdor qo‘shmoqchisiz? (musbat son kiriting):",
            reply_markup=InlineKeyboardMarkup().add(
                InlineKeyboardButton("🔙 Bekor qilish", callback_data=f"prod_view_{product_id}")
            )
        )
        bot.answer_callback_query(call.id)

    @bot.message_handler(func=lambda message: user_states.get(message.chat.id, {}).get('action') == 'add_stock')
    def process_add_stock(message: Message):
        chat_id = message.chat.id
        try:
            qty = int(message.text.strip())
            if qty <= 0:
                raise ValueError
        except:
            bot.send_message(chat_id, "❌ Noto‘g‘ri miqdor. Musbat butun son kiriting:")
            return
        
        state = user_states[chat_id]
        product_id = state['product_id']
        db = next(get_db())
        product = ProductService.get_product_by_id(db, product_id)
        if product:
            new_qty = product.quantity + qty
            ProductService.update_product(db, product_id, quantity=new_qty)
            bot.send_message(chat_id, f"✅ Mahsulot miqdori {qty} ga oshirildi. Hozirgi: {new_qty} {product.unit.value}")
        else:
            bot.send_message(chat_id, "❌ Mahsulot topilmadi.")
        
        del user_states[chat_id]
        # Mahsulotlar ro‘yxatiga qaytish
        show_products(message)

    # ------------------- Orqaga – mahsulotlar ro‘yxatiga qaytish ------------------
    @bot.callback_query_handler(func=lambda call: call.data == "prod_back_to_list")
    def handle_back_to_products(call: CallbackQuery):
        bot.answer_callback_query(call.id)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        fake_message = Message(
            message_id=call.message.message_id,
            from_user=call.from_user,
            chat=call.message.chat,
            date=call.message.date,
            content_type='text',
            options={},
            json_string=''
        )
        fake_message.text = "📦 Mahsulotlar"
        show_products(fake_message)

    # ------------------- Asosiy menyuga qaytish ------------------
    @bot.callback_query_handler(func=lambda call: call.data == "main_menu")
    def handle_main_menu(call: CallbackQuery):
        bot.answer_callback_query(call.id)
        bot.delete_message(call.message.chat.id, call.message.message_id)
        from bot.handlers.start_handler import setup_start_handler
        # Asosiy menyuni qayta ko‘rsatish
        fake_message = Message(
            message_id=call.message.message_id,
            from_user=call.from_user,
            chat=call.message.chat,
            date=call.message.date,
            content_type='text',
            options={},
            json_string=''
        )
        fake_message.text = "/start"
        setup_start_handler(bot)  # handler ichida ishlatish biroz noqulay, lekin shartli
        # Eng yaxshisi start_handler dan funksiyani chaqirish
        from bot.handlers.start_handler import handle_start_command
        handle_start_command(fake_message)  # Agar alohida funksiya qilsak