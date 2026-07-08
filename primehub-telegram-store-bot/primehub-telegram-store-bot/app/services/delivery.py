from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Order
from app.db.repo import mark_delivered


async def deliver_order(bot: Bot, session: AsyncSession, order: Order) -> None:
    if order.delivered:
        return

    product = order.product

    if product.is_file_id:
        await bot.send_document(order.user_id, product.delivery, caption=f"✅ Payment confirmed. Here is your product: {product.name}")
    else:
        await bot.send_message(
            order.user_id,
            f"✅ Payment confirmed!\n\n📦 <b>{product.name}</b>\n\n{product.delivery}",
            parse_mode="HTML",
        )

    await mark_delivered(session, order)
