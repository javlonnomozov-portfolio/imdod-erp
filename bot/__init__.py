# Bu fayl bot papkasini Python paketiga aylantiradi.
# Shu yerda faqat package-level importlar va handlerlarni ro‘yxatdan o‘tkazamiz.

# Telebot obyekti
from .bot_instance import bot

# Handlers import qilinadi, shunda ular bot ga ulanadi
# Hamma handlerlar shu yerda avtomatik ro‘yxatga olinadi
from .handlers import common
from .handlers import auth
from .handlers import sale

# Endi bot instance + handlerlar birga ishlaydi
