import time
from typing import Dict

from models import Product


class CartItem:
    def __init__(self, product: Product, qty: float):
        self.product_id = product.id
        self.name = product.name
        self.price = product.price
        self.qty = qty

    @property
    def total(self) -> float:
        return self.price * self.qty


class Cart:
    def __init__(self, ttl_seconds: int):
        self.items: Dict[int, CartItem] = {}
        self.created_at = time.time()
        self.ttl = ttl_seconds

    def is_expired(self) -> bool:
        return time.time() - self.created_at > self.ttl

    def add(self, product: Product, qty: float):
        if product.id in self.items:
            self.items[product.id].qty += qty
        else:
            self.items[product.id] = CartItem(product, qty)

    def remove(self, product_id: int):
        self.items.pop(product_id, None)

    def clear(self):
        self.items.clear()

    def total_sum(self) -> float:
        return sum(item.total for item in self.items.values())
    
class CartService:
    """
    In-memory cart storage:
    key = telegram_user_id
    value = Cart
    """

    _carts: Dict[int, Cart] = {}
    TTL_SECONDS = 13 * 60  # 13 minut

    @classmethod
    def get_cart(cls, tg_user_id: int) -> Cart:
        cls._cleanup()

        cart = cls._carts.get(tg_user_id)
        if not cart:
            cart = Cart(cls.TTL_SECONDS)
            cls._carts[tg_user_id] = cart

        return cart

    @classmethod
    def add_item(cls, tg_user_id: int, product: Product, qty: float):
        cart = cls.get_cart(tg_user_id)
        cart.add(product, qty)

    @classmethod
    def clear_cart(cls, tg_user_id: int):
        cls._carts.pop(tg_user_id, None)

    @classmethod
    def _cleanup(cls):
        expired = [
            user_id
            for user_id, cart in cls._carts.items()
            if cart.is_expired()
        ]
        for user_id in expired:
            del cls._carts[user_id]
