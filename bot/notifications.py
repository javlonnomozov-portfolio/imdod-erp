from config import config

def send_group_notification(bot, text: str):
    """Guruhga notification yuborish"""
    if config.GROUP_CHAT_ID:
        try:
            bot.send_message(config.GROUP_CHAT_ID, text)
        except Exception as e:
            print(f"Notification yuborishda xatolik: {e}")

def notify_new_user(bot, user, is_owner: bool = False):
    """Yangi foydalanuvchi qo'shilganda"""
    if is_owner:
        text = f"🎉 Yangi OWNER qo'shildi!\nID: {user.telegram_id}\nUsername: @{user.username}"
    else:
        text = f"🆕 Yangi seller qo'shildi!\nID: {user.telegram_id}\nUsername: @{user.username}"
    
    send_group_notification(bot, text)

def notify_seller_added(bot, seller_id: int, added_by: str):
    """Seller qo'shilganda"""
    text = f"👤 Yangi seller qo'shildi\nSeller ID: {seller_id}\nQo'shgan: {added_by}"
    send_group_notification(bot, text)