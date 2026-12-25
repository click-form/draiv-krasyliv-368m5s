#!/usr/bin/env python3
"""Booking backend: receives a table reservation from the site and sends it to Telegram.

Standard library only. NOT used on GitHub Pages (static hosting only).
Run it on your own hosting:  python3 server.py
See README.md for setup.
"""
import hmac
import html
import json
import os
import re
import threading
import time
import datetime
import urllib.parse
import urllib.request
from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def load_env(path=".env"):
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env()

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
SITE_NAME = os.environ.get("SITE_NAME", "Сайт")
ALLOWED_ORIGINS = [o.strip().rstrip("/") for o in os.environ.get("ALLOWED_ORIGINS", "").split(",") if o.strip()]
PORT = int(os.environ.get("PORT", "8080"))
TRUST_PROXY = os.environ.get("TRUST_PROXY", "0") == "1"
RATE_LIMIT = int(os.environ.get("RATE_LIMIT", "5"))
RATE_WINDOW = int(os.environ.get("RATE_WINDOW_SECONDS", "600"))
MAX_BODY = 4096
BOOKINGS_FILE = os.environ.get("BOOKINGS_FILE", "bookings.jsonl")
ADMIN_TOKEN = os.environ.get("ADMIN_TOKEN", "")
MAX_GUESTS = int(os.environ.get("MAX_GUESTS", "20"))
MIN_ADVANCE_MINUTES = int(os.environ.get("MIN_ADVANCE_MINUTES", "0"))
MAX_DAYS_AHEAD = int(os.environ.get("MAX_DAYS_AHEAD", "180"))
log_lock = threading.Lock()

hits = defaultdict(deque)
PHONE_RE = re.compile(r"^[0-9+()\- ]{7,20}$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_RE = re.compile(r"^\d{2}:\d{2}$")


def clean(value, limit):
    value = str(value or "")
    value = "".join(ch for ch in value if ch.isprintable())
    return value.strip()[:limit]


def rate_limited(ip):
    now = time.time()
    q = hits[ip]
    while q and now - q[0] > RATE_WINDOW:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        return True
    q.append(now)
    return False


# Generated from this site's selectable menu. Never accept client-provided dish names.
DISHES = {"0":"Баклажани на грилю під соусом Болоньєзе · 160 грн","1":"Салат із креветками та горіховим соусом · 210 грн","2":"Молода картопля у фритюрі із соусом дзадзики · 100 грн","3":"Літні котлети із молодою картоплею · 160 грн","4":"Бруклінська піца · 190 грн","5":"Мамині сирники із джемом та сметаною · 330 г Сирники, джем, сметана, гранола · 140 грн","6":"Яєшня · 55 грн","7":"Омлет із сиром пармезан · 120 грн","8":"Авокадо-тост із яйцем пашот · 175 грн","9":"Голандський сніданок · 215 грн","10":"Мамин сніданок · 170 грн","11":"Британський сніданок з мисливськими ковбасками та беконом · 140 грн","12":"«Цезар із куркою» · 145 грн","13":"«Не Цезар із сьомгою» · 170 грн","14":"«На Грецький манер» · 145 грн","15":"«Теплий» із куркою та спаржею · 145 грн","16":"«Польський» · 160 грн","17":"«Бурячковий» · 220 г буряк, цибуля, олія соняшникова, лимон. · 70 грн","18":"«Сезонний» · 70 грн","19":"Борщ український з салом · 400/15 г · 80 грн","20":"Солянка з копченостями · 400 г · 85 грн","21":"Бульйон овочевий із фрикадельками · 400 г · 75 грн","22":"Котлета із свинини · 150 г · 70 грн","23":"Курячі крильця з медово-соєвим соусом · 100 г · 40 грн","24":"Сирні палички із французьким соусом · 120 грн","25":"Пельмені домашні з маслом, сметаною та оцетом · 225/20/30/30 г · 85 грн","26":"Вареники з картоплею, маслом та сметаною · 250/20/30 г · 70 грн","27":"Вареники з сиром, маслом та сметаною · 250/20/30 г · 80 грн","28":"Картопля фрі · 150 г · 70 грн","29":"Каша гречана · 220 г · 50грн","30":"ЯЙЦЯ ПАШОТ З БЕКОНОМ · 75","31":"ЯЙЦЯ ПАШОТ ІЗ СЬОМГОЮ · 98","32":"ОМЛЕТ ІЗ СИРОМ ПАРМЕЗАН · 75","33":"СКРАМБЛ ІЗ МОЛОЧНИМИ СОСИСКАМИ ТА СИРОМ · Уточнити в закладі","34":"БРИТАНСЬКИЙ СНІДАНОК З МИСЛИВСЬКИМИ КОВБАСКАМИ ТА БЕКОНОМ · 80","35":"ТУНА ТОСТ · тунець, яйце, майонез, помідори, хліб 250 г · Уточнити в закладі","36":"MOM'S BURGER CHICKEN · 83","37":"MOM'S BURGER BEEF · 83","38":"БОРЩ УКРАЇНСЬКИЙ З САЛОМ · 400/15 г · 56","39":"СОЛЯНКА З КОПЧЕНОСТЯМИ · 400 г · 60","40":"КУРЯЧИЙ БУЛЬЙОН З ПЕРЕПЕЛИНИМ ЯЙЦЕМ · 350 г · 40","41":"КОТЛЕТА ПО-КИЇВСЬКИ · 150 г · 70","42":"КОТЛЕТА ІЗ СВИНИНИ · 150 г · 65","43":"КУРЯЧІ КРИЛЬЦЯ З МЕДОВО-СОЄВИМ СОУСОМ · 100 г · 30","44":"МЛИНЕЦЬ З КУРКОЮ ТА ГРИБАМИ · млинець, філе куряче, гриби, соус, спеції 230 г · 50","45":"ПЕЛЬМЕНІ ДОМАШНІ З МАСЛОМ, СМЕТАНОЮ ТА ОЦТОМ · 225/20/30/30 г · 70","46":"ВАРЕНИКИ З КАРТОПЛЕЮ, МАСЛОМ ТА СМЕТАНОЮ · 300/20/30 г · 55","47":"ВАРЕНИКИ З СИРОМ, МАСЛОМ ТА СМЕТАНОЮ · 300/20/30 г · 65","48":"ВАРЕНИКИ З ЛІВЕРОМ, МАСЛОМ ТА СМЕТАНОЮ · 300/20/30 г · 65","49":"КАРТОПЛЯ ФРІ · 150 г · 40","50":"КАРТОПЛЯ ПЮРЕ · 220 г · Уточнити в закладі","51":"КАША ГРЕЧАНА · 220 г · 40","52":"РИС З ОВОЧАМИ · 260 г · Уточнити в закладі","53":"\"ЦЕЗАР ІЗ КУРКОЮ\" · 85","54":"\"НЕ ЦЕЗАР ІЗ СЬОМГОЮ\" · 105","55":"\"ФІРМОВИЙ\" ІЗ ТЕЛЯТИНОЮ · 80","56":"\"НА ГРЕЦЬКИЙ МАНЕР\" · 80","57":"ІТАЛІЙСЬКИЙ З ПРОШУТО · 98","58":"\"ТЕПЛИЙ\" ІЗ КУРКОЮ ТА СПАРЖЕЮ · 85","59":"ПОЛЬСЬКИЙ · 85","60":"ДЖОКЕР · 95","61":"МАРГАРИТА · соус \"Pomodoro\", моцарелла, помідора. 500 г · 90","62":"ЧОТИРИ СИРА · 145","63":"БРІВІДО КАЛЬДО · 120","64":"З МИСЛИВСЬКИМИ КОВБАСКАМИ ТА БЕКОНОМ · 125","65":"ПРОШУТО КРУДО · 140","66":"ЦЕЗАР / СЕASAR · 130","67":"PIO · 140","68":"ДІАБЛО · 140","69":"ПОМІДОРА / ГРИБИ / БОЛГ. ПЕРЕЦЬ · 12","70":"КУРЯЧЕ ФІЛЕ / МАСЛИНИ / МОЦАРЕЛЛА · 15","71":"САЛЯМІ / ШИНКА / БЕКОН / АНАНАС КОНС · 15","72":"ПОДІЛЬСЬКИЙ ШНІЦЕЛЬ З ОВОЧАМИ · 105","73":"КУРЯЧА ГРУДКА ФАРШИРОВАНА ІЗ СМАЖЕНОЮ КАРТОПЛЕЮ · 115","74":"ФІЛЕ ТЕЛЯТИНИ НА ГРИЛЮ З ОВОЧАМИ · 120","75":"КАША ГРЕЧАНА З САРДЕЛЬКОЮ НА ГРИЛІ · Уточнити в закладі","76":"ТАРІЛКА КОВБАСОК НА КОМПАНІЮ · 150","77":"КАРТОПЛЯНА ЗАПІКАНКА · Уточнити в закладі","78":"ПАСТА \"КАРБОНАРА\" · 85","79":"ПАСТА \"БОЛОНЬЄЗЕ\" · 85","80":"ПАСТА \"ВЕГЕТАРІАНСЬКА\" · 85"}

def order_details(data):
    mode = data.get("mode", "menu")
    cutlery = data.get("cutlery", 0)
    if mode not in ("callback", "onsite", "menu", "pickup") or type(cutlery) is not int or not 0 <= cutlery <= 99:
        raise ValueError("invalid order")
    result = {"mode": mode, "cutlery": cutlery, "items": []}
    if mode in ("callback", "onsite"):
        return result
    items = data.get("items", [])
    if (mode == "pickup" and not items) or not isinstance(items, list) or len(items) > 40:
        raise ValueError("invalid items")
    seen = set()
    for entry in items:
        if not isinstance(entry, dict):
            raise ValueError("invalid entry")
        idx, qty = entry.get("id"), entry.get("qty")
        if type(idx) is not int or str(idx) not in DISHES or idx in seen or type(qty) is not int or not 1 <= qty <= 99:
            raise ValueError("invalid selection")
        seen.add(idx)
        result["items"].append({"id":idx, "name":DISHES[str(idx)], "qty":qty})
    return result

def order_message(order):
    text = "\nКомплектів приборів: %d" % order["cutlery"]
    if order["mode"] == "onsite":
        return text + "\nГість обере страви в закладі."
    if order["mode"] == "callback":
        return text + "\n☎ Передзвоніть гостю, щоб узгодити страви телефоном. Кошик не передано."
    if not order["items"]:
        return text + "\nБез попереднього вибору страв."
    return text + "\nСтрави:\n" + "\n".join("%d × %s" % (i["qty"], html.escape(i["name"])) for i in order["items"])

def save_booking(rec):
    try:
        with log_lock, open(BOOKINGS_FILE, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError as exc:
        print("save error:", exc)


def read_bookings(limit=100):
    if not os.path.exists(BOOKINGS_FILE):
        return []
    with open(BOOKINGS_FILE, encoding="utf-8") as fh:
        rows = [json.loads(x) for x in fh if x.strip()]
    return rows[-limit:][::-1]


def date_ok(date, time_):
    try:
        when = datetime.datetime.strptime(date + " " + time_, "%Y-%m-%d %H:%M")
    except ValueError:
        return False
    now = datetime.datetime.now()
    if when < now + datetime.timedelta(minutes=MIN_ADVANCE_MINUTES):
        return False
    return when <= now + datetime.timedelta(days=MAX_DAYS_AHEAD)


def send_telegram(text):
    url = "https://api.telegram.org/bot%s/sendMessage" % BOT_TOKEN
    data = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "HTML",
        "disable_web_page_preview": "true",
    }).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status == 200


class Handler(BaseHTTPRequestHandler):
    server_version = "Booking"
    sys_version = ""

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.client_address[0], fmt % args))

    def client_ip(self):
        if TRUST_PROXY:
            fwd = self.headers.get("X-Forwarded-For", "")
            if fwd:
                return fwd.split(",")[0].strip()
        return self.client_address[0]

    def cors_origin(self):
        origin = (self.headers.get("Origin") or "").rstrip("/")
        if origin and origin in ALLOWED_ORIGINS:
            return origin
        return ""

    def reply(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cache-Control", "no-store")
        origin = self.cors_origin()
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        origin = self.cors_origin()
        if origin:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")
            self.send_header("Access-Control-Max-Age", "600")
            self.send_header("Vary", "Origin")
        self.end_headers()

    def do_GET(self):
        if self.path == "/health":
            return self.reply(200, {"ok": True})
        if self.path.split("?")[0] == "/api/bookings":
            auth = self.headers.get("Authorization", "")
            if not ADMIN_TOKEN or not hmac.compare_digest(auth, "Bearer " + ADMIN_TOKEN):
                return self.reply(401, {"ok": False, "error": "unauthorized"})
            return self.reply(200, {"ok": True, "bookings": read_bookings()})
        self.reply(404, {"ok": False, "error": "not_found"})

    def do_POST(self):
        if self.path != "/api/booking":
            return self.reply(404, {"ok": False, "error": "not_found"})
        if ALLOWED_ORIGINS and not self.cors_origin():
            return self.reply(403, {"ok": False, "error": "origin_not_allowed"})
        if rate_limited(self.client_ip()):
            return self.reply(429, {"ok": False, "error": "too_many_requests"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY:
            return self.reply(413, {"ok": False, "error": "bad_size"})
        try:
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError
        except Exception:
            return self.reply(400, {"ok": False, "error": "bad_json"})

        # Honeypot: real users never fill this hidden field. Pretend success to bots.
        if data.get("website"):
            return self.reply(200, {"ok": True})

        name = clean(data.get("name"), 80)
        phone = clean(data.get("phone"), 20)
        date = clean(data.get("date"), 10)
        time_ = clean(data.get("time"), 5)
        try:
            guests = int(clean(data.get("guests"), 3) or 2)
        except ValueError:
            guests = 0
        try:
            order = order_details(data)
        except ValueError:
            return self.reply(422, {"ok": False, "error": "invalid_order"})
        comment = clean(data.get("comment"), 300)
        pickup = order["mode"] == "pickup"
        if pickup:
            guests = None
        if (not pickup and not 1 <= guests <= MAX_GUESTS) or not date_ok(date, time_):
            return self.reply(422, {"ok": False, "error": "invalid_fields"})
        if not name or not PHONE_RE.match(phone) or not DATE_RE.match(date) or not TIME_RE.match(time_):
            return self.reply(422, {"ok": False, "error": "invalid_fields"})
        if not BOT_TOKEN or not CHAT_ID:
            return self.reply(500, {"ok": False, "error": "server_not_configured"})

        title = "Самовивіз · без бронювання столика" if pickup else "Нове бронювання столика"
        text = f"<b>{title}</b>\n{html.escape(SITE_NAME)}\n\nІм'я: {html.escape(name)}\nТелефон: {html.escape(phone)}\n"
        if pickup:
            text += f"Дата отримання: {date}\nЧас отримання: {time_}\n"
        else:
            text += f"Дата: {date}\nЧас: {time_}\nГостей: {guests}\n"
        text += "Коментар: " + html.escape(comment or "-")
        text += order_message(order)
        if len(text) > 4000:
            return self.reply(422, {"ok": False, "error": "order_too_long"})
        save_booking({"order": order, "created": datetime.datetime.now().isoformat(timespec="seconds"), "name": name, "phone": phone, "date": date, "time": time_, "guests": guests, "comment": comment, "ip": self.client_ip()})
        try:
            send_telegram(text)
        except Exception as exc:
            print("telegram error:", exc)
            return self.reply(502, {"ok": False, "error": "telegram_failed"})
        self.reply(200, {"ok": True})


if __name__ == "__main__":
    print("Booking backend on port %d" % PORT)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
