# Backend for table booking (Telegram)

This folder is NOT used on GitHub Pages (it only serves static files).
It starts working after you move the site to your own hosting.

## Setup
1. Python 3.8+ is required. No extra packages are needed.
2. Copy `.env.example` to `.env` and fill in the values:
   - `TELEGRAM_BOT_TOKEN`: from @BotFather.
   - `TELEGRAM_CHAT_ID`: the chat that receives bookings.
   - `ALLOWED_ORIGINS`: the site address, e.g. `https://your-domain.com`.
3. Run: `python3 server.py` (on hosting, use systemd, pm2 or a Passenger app).
4. Put the server behind HTTPS (nginx or Cloudflare) and set `TRUST_PROXY=1`.
5. Open `assets/booking.js` in the site and set
   `var ENDPOINT = "https://api.your-domain.com/api/booking";`
   While `ENDPOINT` is empty, the form stays in demo mode and sends nothing.

## Extras
- Every booking is also saved to `bookings.jsonl` (backup if Telegram is down).
- Optional fields `guests` (default 2) and `comment` go into the Telegram message.
- Date/time are checked: not in the past, not later than `MAX_DAYS_AHEAD` days.
- `GET /api/bookings` with `Authorization: Bearer <ADMIN_TOKEN>` returns the latest 100 bookings (disabled while `ADMIN_TOKEN` is empty).
- `Dockerfile`, `booking.service` (systemd), `nginx.conf.example` and `test_server.py` (`python3 -m unittest`) are included.

## Protection built in
- Origin allow-list (CORS) and a request size limit.
- Rate limit per IP (5 requests per 10 minutes by default).
- Hidden honeypot field against bots.
- Strict validation of name, phone, date and time.
- HTML escaping of the Telegram message.
- The bot token lives only in `.env` on the server, never in the site code.

Check: `curl https://api.your-domain.com/health` returns `{"ok": true}`.


## Вибір страв

Для підключеної форми POST /api/booking використовує mode=menu , mode=onsite або mode=callback та cutlery (0–99). У режимі menu масив items містить id з каталогу цього сайту й qty (1–99), до 40 різних позицій. У режимі callback клієнт не надсилає кошик, а сервер ігнорує будь-які передані позиції. Заклад отримує прохання зателефонувати гостю. Дзвінок робить працівник. На GitHub Pages без сервера та ENDPOINT форма залишається демонстраційною.

У режимі onsite гість обирає страви в закладі, сервер ігнорує items.

У режимі pickup потрібен непорожній кошик. Дата й час стосуються отримання, guests ігнорується, столик не бронюється.
