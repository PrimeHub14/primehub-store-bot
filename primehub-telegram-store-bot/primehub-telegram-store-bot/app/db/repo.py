from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Order, Product, User


async def upsert_user(session: AsyncSession, tg_user) -> User:
    user = await session.get(User, tg_user.id)
    if not user:
        user = User(
            id=tg_user.id,
            username=tg_user.username,
            first_name=tg_user.first_name,
        )
        session.add(user)
    else:
        user.username = tg_user.username
        user.first_name = tg_user.first_name
    await session.commit()
    return user


async def create_product(session: AsyncSession, name: str, price: float, description: str, delivery: str, is_file_id: bool) -> Product:
    product = Product(name=name, price=price, description=description, delivery=delivery, is_file_id=is_file_id)
    session.add(product)
    await session.commit()
    await session.refresh(product)
    return product


async def list_products(session: AsyncSession, only_active: bool = True) -> list[Product]:
    stmt = select(Product).order_by(Product.id.desc())
    if only_active:
        stmt = stmt.where(Product.active.is_(True))
    return list((await session.execute(stmt)).scalars().all())


async def get_product(session: AsyncSession, product_id: int) -> Product | None:
    return await session.get(Product, product_id)


async def deactivate_product(session: AsyncSession, product_id: int) -> bool:
    product = await session.get(Product, product_id)
    if not product:
        return False
    product.active = False
    await session.commit()
    return True


async def create_order(session: AsyncSession, user_id: int, product: Product, currency: str) -> Order:
    order = Order(user_id=user_id, product_id=product.id, amount=product.price, currency=currency, status="pending")
    session.add(order)
    await session.commit()
    await session.refresh(order)
    return order


async def set_order_invoice(session: AsyncSession, order_id: int, payment_id: str, invoice_url: str) -> None:
    order = await session.get(Order, order_id)
    if order:
        order.provider_payment_id = payment_id
        order.invoice_url = invoice_url
        await session.commit()


async def get_order_by_provider_payment(session: AsyncSession, payment_id: str) -> Order | None:
    stmt = select(Order).where(Order.provider_payment_id == str(payment_id))
    return (await session.execute(stmt)).scalar_one_or_none()


async def mark_order_paid(session: AsyncSession, order: Order, status: str) -> None:
    order.status = status
    await session.commit()


async def mark_delivered(session: AsyncSession, order: Order) -> None:
    order.delivered = True
    order.status = "delivered"
    await session.commit()


async def recent_orders(session: AsyncSession, limit: int = 10) -> list[Order]:
    stmt = select(Order).order_by(Order.id.desc()).limit(limit)
    return list((await session.execute(stmt)).scalars().all())


async def stats(session: AsyncSession) -> tuple[int, int, float]:
    users = (await session.execute(select(func.count(User.id)))).scalar() or 0
    orders = (await session.execute(select(func.count(Order.id)))).scalar() or 0
    revenue = (await session.execute(select(func.coalesce(func.sum(Order.amount), 0)).where(Order.status == "delivered"))).scalar() or 0
    return int(users), int(orders), float(revenue)
