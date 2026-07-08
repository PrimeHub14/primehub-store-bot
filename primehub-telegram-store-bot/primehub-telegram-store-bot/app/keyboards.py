from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from app.db.models import Product


def product_list_kb(products: list[Product]) -> InlineKeyboardMarkup:
    buttons = []
    for p in products:
        buttons.append([InlineKeyboardButton(text=f"{p.name} - ${float(p.price):.2f}", callback_data=f"product:{p.id}")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def product_kb(product_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Buy with Crypto", callback_data=f"buy:{product_id}")],
        [InlineKeyboardButton(text="⬅️ Back", callback_data="back:products")],
    ])


def pay_kb(url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Open payment invoice", url=url)],
        [InlineKeyboardButton(text="I paid — waiting for confirmation", callback_data="paid:info")],
    ])
