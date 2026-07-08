# PrimeHub Telegram Crypto Store Bot

A clean Telegram digital store bot with:

- Telegram storefront
- Admin commands inside Telegram
- PostgreSQL order/product storage
- NOWPayments crypto invoice creation
- NOWPayments IPN/webhook verification
- Instant digital delivery after confirmed payment
- Railway-ready deployment

## 1. Deploy to Railway

1. Upload this project to GitHub.
2. Railway → New Project → Deploy from GitHub Repo.
3. Add a PostgreSQL service.
4. In the bot service Variables, add:

```env
BOT_TOKEN=your_botfather_token
ADMIN_IDS=your_telegram_numeric_id
PUBLIC_URL=https://your-railway-domain.up.railway.app
NOWPAYMENTS_API_KEY=your_nowpayments_api_key
NOWPAYMENTS_IPN_SECRET=your_nowpayments_ipn_secret
STORE_NAME=PrimeHub Store
CURRENCY=usd
```

Railway PostgreSQL normally provides `DATABASE_URL`. If not, add it manually.

## 2. Create a public domain in Railway

Open your bot service → Settings → Networking → Generate Domain.

Use that generated URL as `PUBLIC_URL`.

## 3. NOWPayments IPN URL

Set this in NOWPayments:

```text
https://your-railway-domain.up.railway.app/nowpayments-webhook
```

## 4. Admin commands

Send these to your bot from your admin Telegram account:

```text
/admin
/addproduct
/listproducts
/delproduct PRODUCT_ID
/orders
/stats
```

### Add product format

After `/addproduct`, the bot asks for:

```text
Product Name
Price in USD
Description
Delivery text or file_id
```

For file delivery, first send a document to the bot. The bot will show you the Telegram `file_id`. Use that as delivery content.

## 5. Customer flow

- `/start`
- Browse products
- Buy product
- Pay crypto invoice
- NOWPayments confirms payment
- Bot delivers product instantly

## Notes

Do not deliver products based on user screenshots or “I paid” messages. Delivery is only triggered by verified NOWPayments IPN.
