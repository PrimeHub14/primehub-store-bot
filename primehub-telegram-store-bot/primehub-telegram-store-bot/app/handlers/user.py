from aiogram import F, Router
from aiogram.filters import CommandStart, Command
from aiogram.types import CallbackQuery, Message
from app.config import settings
from app.db.session import SessionLocal
from app.db import repo
from app.keyboards import product_kb, product_list_kb, pay_kb
from app.services.nowpayments import NowPayments

router = Router()


@router.message(CommandStart())
async def start(message: Message):
    async with SessionLocal() as session:
        await repo.upsert_user(session, message.from_user)
        products = await repo.list_products(session)

    text = f"🛍️ <b>Welcome to {settings.STORE_NAME}</b>\n\nChoose a product below."
    if not products:
        text += "\n\nNo products are available yet."
    await message.answer(text, reply_markup=product_list_kb(products), parse_mode="HTML")


@router.message(Command("products"))
async def products(message: Message):
    async with SessionLocal() as session:
        products = await repo.list_products(session)
    await message.answer("Available products:", reply_markup=product_list_kb(products))


@router.callback_query(F.data == "back:products")
async def back_products(call: CallbackQuery):
    async with SessionLocal() as session:
        products = await repo.list_products(session)
    await call.message.edit_text("Available products:", reply_markup=product_list_kb(products))
    await call.answer()


@router.callback_query(F.data.startswith("product:"))
async def show_product(call: CallbackQuery):
    product_id = int(call.data.split(":")[1])
    async with SessionLocal() as session:
        product = await repo.get_product(session, product_id)

    if not product or not product.active:
        await call.answer("Product not found.", show_alert=True)
        return

    await call.message.edit_text(
        f"📦 <b>{product.name}</b>\n\n{product.description}\n\n💵 Price: <b>${float(product.price):.2f}</b>",
        reply_markup=product_kb(product.id),
        parse_mode="HTML",
    )
    await call.answer()


@router.callback_query(F.data.startswith("buy:"))
async def buy(call: CallbackQuery):
    product_id = int(call.data.split(":")[1])
    async with SessionLocal() as session:
        await repo.upsert_user(session, call.from_user)
        product = await repo.get_product(session, product_id)
        if not product or not product.active:
            await call.answer("Product not found.", show_alert=True)
            return

        order = await repo.create_order(session, call.from_user.id, product, settings.CURRENCY)

        try:
            invoice = await NowPayments().create_invoice(
                order_id=order.id,
                price_amount=float(product.price),
                price_currency=settings.CURRENCY,
                description=product.name,
            )
        except Exception as e:
            await call.message.answer(f"Payment setup error. Please contact support.\n\n{e}")
            await call.answer()
            return

        payment_id = str(invoice.get("id") or invoice.get("payment_id") or "")
        invoice_url = invoice.get("invoice_url") or invoice.get("payment_url") or ""
        await repo.set_order_invoice(session, order.id, payment_id, invoice_url)

    await call.message.answer(
        "💳 Your crypto payment invoice is ready.\n\nAfter payment confirmation, delivery is automatic.",
        reply_markup=pay_kb(invoice_url),
    )
    await call.answer()


@router.callback_query(F.data == "paid:info")
async def paid_info(call: CallbackQuery):
    await call.answer("Payment is checked automatically. Delivery happens after blockchain/provider confirmation.", show_alert=True)


@router.message(F.document)
async def file_id_helper(message: Message):
    await message.answer(
        f"📎 File received. Use this file_id for product delivery:\n\n<code>{message.document.file_id}</code>",
        parse_mode="HTML",
    )
