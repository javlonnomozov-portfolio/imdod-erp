import telebot
from telebot.types import Message
from db.session import get_db
from bot.services.user_service import UserService
from bot.notifications import send_group_notification
from db.models.user import User, UserRole  # import qo'shildi

def setup_admin_handler(bot: telebot.TeleBot):
    @bot.message_handler(func=lambda message: message.text and message.text.startswith('$'))
    def handle_admin_commands(message: Message):
        db = next(get_db())
        
        user = UserService.get_user_by_telegram_id(db, message.from_user.id)
        if not user or user.role != UserRole.OWNER:
            bot.send_message(message.chat.id, "⚠️ Bu buyruq faqat owner uchun!")
            return
        
        command = message.text.split()[0].lower()
        
        if command == "$add_seller":
            handle_add_seller(bot, message, db)
        elif command == "$sellers":
            handle_list_sellers(bot, message, db)
        elif command == "$send_message":
            handle_send_message(bot, message, db)

def handle_add_seller(bot: telebot.TeleBot, message: Message, db):
    try:
        args = message.text.split()[1:]
        if not args:
            bot.send_message(message.chat.id, "❌ Iltimos, user_id yoki username kiriting")
            return
        
        user_identifier = args[0]
        
        if user_identifier.startswith('@'):
            bot.send_message(message.chat.id, "⚠️ Hozircha faqat user_id qabul qilinadi")
            return
        
        user_id = int(user_identifier)
        
        existing_user = db.query(User).filter(User.telegram_id == user_id).first()
        
        if existing_user:
            # Mavjud foydalanuvchini seller qilish
            old_role = existing_user.role
            existing_user.role = UserRole.SELLER
            db.commit()
            response = f"✅ Foydalanuvchi seller roliga o'zgartirildi (ID: {user_id})"
            
            # Agar roli o'zgargan bo'lsa, notification yuboramiz
            if old_role != UserRole.SELLER:
                notification_text = f"🆕 Yangi seller qo'shildi: {existing_user.first_name} (ID: {user_id})"
                send_group_notification(bot, notification_text)
        else:
            # Yangi seller yaratish
            new_user = User(
                telegram_id=user_id,
                username=f"user_{user_id}",
                first_name="New",
                last_name="Seller",
                role=UserRole.SELLER
            )
            db.add(new_user)
            db.commit()
            response = f"✅ Yangi seller qo'shildi (ID: {user_id})"
            
            notification_text = f"🆕 Yangi seller qo'shildi: {user_id}"
            send_group_notification(bot, notification_text)
        
        bot.send_message(message.chat.id, response)
        
    except (ValueError, IndexError):
        bot.send_message(message.chat.id, "❌ Noto'g'ri format. Format: $add_seller <user_id>")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Xatolik: {str(e)}")

def handle_list_sellers(bot: telebot.TeleBot, message: Message, db):
    sellers = UserService.get_sellers(db)
    
    if not sellers:
        bot.send_message(message.chat.id, "📭 Hozircha sellerlar mavjud emas")
        return
    
    response = "👥 Sellerlar ro'yxati:\n\n"
    for i, seller in enumerate(sellers, 1):
        response += f"{i}. ID: {seller.telegram_id}\n"
        response += f"   Ism: {seller.first_name} {seller.last_name or ''}\n"
        response += f"   Username: @{seller.username or 'Noma\'lum'}\n"
        response += f"   Qo'shilgan: {seller.created_at.strftime('%Y-%m-%d')}\n\n"
    
    bot.send_message(message.chat.id, response)

def handle_send_message(bot: telebot.TeleBot, message: Message, db):
    try:
        args = message.text.split()[1:]
        if len(args) < 2:
            bot.send_message(message.chat.id, 
                           "❌ Noto'g'ri format. Format: $send_message all/<user_id> <xabar matni>")
            return
        
        target = args[0]
        text = ' '.join(args[1:])
        
        if target.lower() == 'all':
            users = UserService.get_all_users(db)
            sent_count = 0
            for user in users:
                try:
                    bot.send_message(user.telegram_id, f"📢 Xabar ownerdan:\n\n{text}")
                    sent_count += 1
                except:
                    continue
            bot.send_message(message.chat.id, f"✅ Xabar {sent_count} ta foydalanuvchiga yuborildi")
        else:
            user_id = int(target)
            user = UserService.get_user_by_telegram_id(db, user_id)
            if not user:
                bot.send_message(message.chat.id, f"❌ Foydalanuvchi topilmadi (ID: {user_id})")
                return
            try:
                bot.send_message(user_id, f"📢 Xabar ownerdan:\n\n{text}")
                bot.send_message(message.chat.id, f"✅ Xabar {user.first_name} ga yuborildi")
            except:
                bot.send_message(message.chat.id, f"❌ Xabar yuborish mumkin emas")
    
    except (ValueError, IndexError):
        bot.send_message(message.chat.id, "❌ Noto'g'ri format")
    except Exception as e:
        bot.send_message(message.chat.id, f"❌ Xatolik: {str(e)}")