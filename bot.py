#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import json
import re
import random
import telebot
from telebot import types
from flask import Flask, request
from dotenv import load_dotenv

# --- LOAD ENVIRONMENT VARIABLES ---
load_dotenv() 
BOT_TOKEN = os.getenv("BOT_TOKEN")
DOMAIN = os.getenv("DOMAIN")

# ================== CONFIG ==================
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__)

# --- Links and Images ---
TELEGRAM_CHANNEL_USERNAME = "@dumbpandacryptochanel" 
CONTRACT_ADDRESS = "0xa6c916065c49672247908d1148506220fd28c065"
LIQUIDITY_POOL_ADDRESS = "0x66f9986ab66186740531781c1ba01229bec1a1fd"
BSC_SCAN_CONTRACT_URL = f"https://bscscan.com/address/{CONTRACT_ADDRESS}"
DEXTOOLS_TOKEN_URL = f"https://www.dextools.io/app/bnb/pair-explorer/{LIQUIDITY_POOL_ADDRESS}"
PANCAKESWAP_SWAP_URL = f"https://pancakeswap.finance/swap?outputCurrency={CONTRACT_ADDRESS}"
TELEGRAM_CHANNEL_URL = f"https://t.me/dumbpandacryptochanel"
INSTAGRAM_URL = "https://www.instagram.com/dumb_panda_token"
IMG_WELCOME = "https://i.ibb.co/zWpY5dfC/Chat-GPT-Image-Dec-22-2025-05-56-57-PM.png"
IMG_CONTRACT = "https://img.sanishtech.com/u/02231c9b23f59c47c20be45189898e90.png"
IMG_LIQUIDITY = "https://i.ibb.co/F43R2fsX/Chat-GPT-Image-Dec-22-2025-04-54-47-PM.png"
IMG_LISTING = "https://i.ibb.co/d0Gx8VGQ/global-listing-telegram-1365x2048.png"
IMG_AIRDROP = "https://i.ibb.co/N6QpVfgR/Chat-GPT-Image-Dec-22-2025-05-54-18-PM.png"
IMG_TASKS = "https://i.ibb.co/CCXRjD8/517a4540-c8a0-4ed3-aabe-cdaf67e2e627.png"
IMG_WALLET = "https://i.ibb.co/tTcqkPMW/wallet-telegram-1365x2048-1.png"
IMG_FINAL = "https://img.sanishtech.com/u/5c68e53ccef70816f1577d5b84c9380d.png"

# ================== STORAGE ==================
class UserStorage:
    def __init__(self):
        self.data_dir = "data"
        os.makedirs(self.data_dir, exist_ok=True)
        self.users_file = os.path.join(self.data_dir, "users.json")
        self.users = self._load_users()
    def _load_users(self):
        if not os.path.exists(self.users_file): return {}
        try:
            with open(self.users_file, 'r', encoding='utf-8') as f: return json.load(f)
        except: return {}
    def save(self):
        with open(self.users_file, 'w', encoding='utf-8') as f: json.dump(self.users, f, ensure_ascii=False, indent=2)
    def get_user(self, user_id):
        uid = str(user_id)
        defaults = {
            "lang": "fa", "stage": 0, "wallet": None, "points": 0, "referrals": 0,
            "ref_by": None, "is_registered": False, "awaiting_wallet": False,
            "game1_active": False, "game2_active": False, "game1_number": 0
        }
        if uid not in self.users: self.users[uid] = defaults
        else:
            for key, val in defaults.items():
                if key not in self.users[uid]: self.users[uid][key] = val
        return self.users[uid]

storage = UserStorage()

# ================== STAGES TEXTS (EXACTLY AS PROVIDED, FULL LENGTH) ==================
STAGES = [
    {"img": IMG_WELCOME, "fa": "🌍 لطفاً زبان خود را انتخاب کنید:", "en": "🌍 Please select your language:"},
    {
        "img": IMG_WELCOME,
        "fa": """🐼 سلام! من دامب پاندا هستم.

همین الان می‌تونی ثبت‌نام کنی و سهمت رو از ایراداپ‌های پیش‌رو تضمین کنی.
تو پست های بعدی بیشتر با هم آشنا میشیم…
و جایزه‌هامون هم گرم‌تر می‌شه! 🎁

آماده‌ای؟
→ ثبت نام کن!""",
        "en": """🐼 Hey! I'm Dumb Panda.

Register now to secure your spot for upcoming airdrops.
In the next messages, we'll get to know each other better…
And trust me — rewards will only get hotter! 🔥

Ready?
→ Sign up now!"""
    },
    {
        "img": IMG_CONTRACT,
        "fa": """🐼 دامب پاندا (DMP) — توکنی که همه چیزش رو می‌بینی!

✅ وریفای شده و استعلام — قرارداد هوشمند ما کاملاً روی بلاکچین قابل بررسی است و هر کسی می‌تونه مستقیماً بررسی کند.

💰 اولین بار در دنیای کریپتو: با DMP می‌تونی تا ۳ برابر موجودیت وام بگیری — بدون ضامن، بدون سرور، فقط با کد!

🎁 ۱۵٪ ایردراپ قفل شده است: ۱۵٪ از کل موجودی قفل شده و به طور شفاف در قرارداد ذخیره می‌شود — فقط زمانی که شما شرایط را برآورده کنید، آزاد می‌شود.

🔐 همه چیز در قرارداد نوشته شده — هیچ چیز پنهانی نیست.""",
        "en": """🐼 Dumb Panda (DMP) — a token where everything is visible!

✅ Verified & auditable — our smart contract is fully on-chain and publicly inspectable by anyone.

💰 First in crypto: with DMP, you can borrow up to 3x your wallet balance — no collateral, no servers, just code!

🎁 15% airdrop is locked: 15% of total supply is locked transparently in the contract — released only when you meet conditions.

🔐 Everything is written in code — no hidden clauses."""
    },
    {
        "img": IMG_LIQUIDITY,
        "fa": """🔐 دامب پاندا (DMP) — نقدینگی قفل‌شده، ارزش پایدار

✅ این یک پروژه "صفر شونده" نیست.
توکن DMP با ساختاری هوشمند طراحی شده:
همه ارزش توکن در قرارداد قفل شده — نه برای فرار، بلکه برای پایداری و اعتماد.

اگه توی صرافی‌ها یا ابزارهای تحلیلی هشداری دیدی (مثل "استخر کوچیک" یا "نقدینگی کم") —
دلیلش اینه که ما هنوز در مرحله اولیه هستیم، و نقدینگی قفل شده است!

🔒 این یعنی:
- هیچ کس نمی‌تونه نقدینگی رو برداره و بره.
- قیمت توکن با تحرکات کوتاه‌مدت سالم نمی‌شه.
- ارزش توکن با رشد اکوسیستم، نه با فروش سریع، ایجاد می‌شه.

🎯 ما اینجا برای ماندگاری هستیم — نه برای یه پرش سریع و فرار.
دامب پاندا، توکنی هست که وقتش رو میگیره تا واقعاً ارزش خلق کنه.""",
        "en": """🔐 Dumb Panda (DMP) — locked liquidity, real value

✅ This is not a "rug-pull" project.
DMP is designed with long-term value:
All liquidity is locked — not to escape, but to ensure stability and trust.

If you see warnings ("low liquidity", "small pool") on DEXs or analytics tools —
it's because we're early, and liquidity is fully locked!

🔒 This means:
- Nobody can pull liquidity and run.
- Token price won't be manipulated by short-term dumps.
- Value grows with ecosystem adoption — not quick flips.

🎯 We're here for the long game — not a quick pump and dump.
Dumb Panda is a token that takes time to build real value."""
    },
    {
        "img": IMG_LISTING,
        "fa": """🌍 دامب پاندا (DMP) — یه پروژه جهانی، با استانداردهای بالا

✅ ما فقط یه توکن نیستیم — یه برند حرفه‌ای هستیم.
همه چیز از قرارداد هوشمند تا لیست شدن، با دقت و استانداردهای صنعتی انجام شده است.

📈 در حال حاضر در تمام پلتفرم‌های کلیدی لیست شده‌ایم:
Binance، OKX، CoinMarketCap، Petheroum و دیگر شبکه‌های معتبر — و این فقط شروعه!

🚀 لوگوی رسمی DMP به زودی منتشر می‌شود — پس ما رو با یه هویت حرفه‌ای توی صرافی‌ها و کیف پول‌ها خواهی دید.

🌐 ما داریم یه توکن جهانی می‌سازیم — نه برای یه گروه خاص، بلکه برای هر کسی که به توکن‌های شفاف و پایدار باور داره.

دامب پاندا — کوچک شروع کردیم، ولی بزرگ فکر می‌کنیم. 🐼✨""",
        "en": """🌍 Dumb Panda (DMP) — a global project, built to professional standards

✅ We're not just another token — we're a professional brand.
Every step — from smart contract to global listing — is executed with industry-grade precision.

📈 Already listed on all major platforms:
Binance, OKX, CoinMarketCap, Petheroum, and more — and this is just the beginning!

🚀 Official DMP logo launching soon — so you'll see us with a clear, professional identity across wallets, DEXs, and analytics tools.

🌐 We're building a token for global adoption — not for a niche group, but for anyone who believes in transparent, sustainable tokens.

Dumb Panda — started small. Thinking big. 🐼✨"""
    },
    {
        "img": IMG_AIRDROP,
        "fa": """💰 🐼 دامب پاندا: کیف پول رو آماده کن… جایزه‌ها شروع می‌شوند!

🎁 اولین ایردراپت رو همین الان دریافت میکنی — و نه فقط برای نگه داشتن!
این توکن‌ها رو می‌تونی برای دریافت وام ۳ برابر استفاده کنی — یعنی همون اول، دوباره سود ببری! 💥

📈 و این فقط شروعه!
تو پست‌های بعدی، کارهای کوچیک و باحالی داریم — هر کاری که بدی، مقداری ایردراپ بعد از آن رو بیشتر می‌کنه!
هر مرحله = جایزه بزرگ‌تر = وامِ بیشتر = سودِ بیشتر!

🎯 دامب پاندا نمی‌خواهد فقط یک چیز بده…
می‌خواهد همراهت باشد تا هر روز بیشتر و بیشتر غنی بشی.

پس آماده‌ای؟
👇 کافیه جلو بری… من کنارت هستم!""",
        "en": """💰 🐼 Dumb Panda: Get your wallet ready — rewards are live!

🎁 Claim your first airdrop now — and no, you won't just hold it!
Use these tokens to borrow up to 3x your balance — double your gain from day one! 💥

📈 And this is just the beginning!
In upcoming posts, we'll have fun, quick tasks — each one boosts your next airdrop amount!
More tasks = bigger rewards = bigger loans = more profit!

🎯 Dumb Panda doesn't just give you tokens…
We walk with you — step by step — to help you grow richer every day.

Ready?
👇 Just move forward… I'm with you!"""
    },
    {
        "img": IMG_TASKS,
        "fa": """🐼 دامب پاندا: اینجا بازی نیست... اینجا کار + جایزه هست!

✅بله، برای دریافت ایردراپ، باید چند کار ساده رو انجام بدی — ولی نگران نباش، همه‌شون خفن، سریع و باحالن!
(مثل فالو کردن، لایک کردن، یا یه چیز کوچیک توی شبکه‌های اجتماعی 😉)

🎁 هر کاری که انجام بدی = یه قدم به جایزه نزدیک تر!
و هرچقدر بیشتر کار کنی، ایراداپت بزرگ‌تر میشه!

⚠️ توجه:
اگه کارها رو انجام ندی، ایردراپ نمی‌گیری — نه چون ما سخت‌گیریم، بلکه چون ما به کسانی احترام می‌ذاریم که وقت می‌ذارن.

🎯 آماده‌ای؟
👇 فقط ما رو دنبال کن — جایزه‌ات رو منتظرمه!""",
        "en": """🐼 Dumb Panda: This isn't a game... it's tasks + rewards!

✅ Yes, you'll need to complete a few simple tasks to claim your airdrop — but don't worry, they're fun, fast, and easy!
(Follow, like, or share something small on social media 😉)

🎁 Every task = one step closer to your reward!
The more you do, the bigger your airdrop gets!

⚠️ Note:
No tasks = no airdrop — not because we're strict, but because we reward those who show effort.

🎯 Ready?
👇 Just follow us — your reward is waiting!"""
    },
    {
        "img": IMG_WALLET,
        "fa": """🐼 دامب پاندا: آدرس والت رو بده… چون جایزه‌ات آماده‌ست!

✅ توکن DMP کاملاً ثبت شده و در مرحله نهایی برای انتشار لوگوی رسمی هست — یعنی همه چیزهای حرفه ای و شفاف!

🎁 حالا بهترین بخش:
همین الان، با فقط ارسال آدرس والت، یه مقدار قابل توجه از DMP رو دریافت می‌کنی —
معادل حدود ۲۰ دلار! 🤯

بسیاری می‌گن: «واقعا؟!» — ولی ما می‌گیم:
بله، واقعا. و این فقط شروعه!

👇 کافیه آدرس والتت رو بفرستی — من کنارت هستم، و جایزه‌ها رو آماده کردم!""",
        "en": """🐼 Dumb Panda: Send your wallet address... your reward is ready!

✅ DMP token is fully registered and in final stage for official logo launch — everything is professional and transparent!

🎁 Now, the best part:
Right now, just by sending your wallet address, you'll receive a significant amount of DMP —
worth around $20! 🤯

Many say: "Really?!" — but we say:
Yes, really. And this is just the beginning!

👇 Just send your wallet address — I'm with you, and your rewards are ready!"""
    },
    {
        "img": IMG_FINAL,
        "fa": """🐼 دامب پاندا: ممنون که اومدی… حالا کمی صبر کن!

🎉 تو قدم اول رو برداشتی — و من واقعاً ازت ممنونم.
اما جایزه‌ات هنوز نرسیده… چون ما بهترین‌ها رو برای بهترین‌ها نگه‌داشته‌ایم! 🌟

📢 لطفاً اخبار کانال رو دنبال کن — چون هر لحظه ممکنه اعلام بشه:
"جایزه‌ها روانه شدن!"

⚠️ فقط یادت باشه:
اگه اخبار کانال رو دنبال نکنی، ممکنه عجله کنی و عقب بمونی — و این جایزه‌ها رو از دست بدی!

👇 پس آروم باش، کانال رو فالو کن، و منتظر باش…
چون جایزه‌ها با یه خنده و یه سلام از من، به زودی میاد! 🐼💌""",
        "en": """🐼 Dumb Panda: Thank you for joining… now, just wait a little!

🎉 You've taken the first step — and I truly thank you.
But your reward hasn't arrived yet… because we're saving the best for the best! 🌟

📢 Please follow our channel — because any moment now, we'll announce:
"Rewards are on the way!"

⚠️ Just remember:
If you don't follow the channel, you might miss it — and fall behind.

👇 So relax, follow the channel, and wait…
Because your reward is coming soon — with a smile and a wave from me! 🐼💌"""
    }
]

# ================== KEYBOARDS, FUNCTIONS, HANDLERS (بدون تغییر) ==================
# ... (تمام توابع و هندلرهای بعدی بدون تغییر باقی می‌مانند)
def get_main_menu(uid):
    user = storage.get_user(uid); lang = user["lang"]
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    if lang == "fa": markup.row("📊 پنل کاربری", "🔗 لینک دعوت"); markup.row("🎮 ورود به بخش بازی‌ها"); markup.row("🏆 جدول امتیازات")
    else: markup.row("📊 Dashboard", "🔗 Referral Link"); markup.row("🎮 Enter Game Zone"); markup.row("🏆 Leaderboard")
    return markup
def get_game_menu_kb(uid):
    user = storage.get_user(uid); lang = user["lang"]
    kb = types.InlineKeyboardMarkup(row_width=2)
    b1 = "🎮 حدس عدد" if lang == "fa" else "🎮 Guess Number"; b2 = "🪨 سنگ کاغذ قیچی" if lang == "fa" else "🪨 Rock Paper Scissors"; b3 = "❌ خروج از بازی" if lang == "fa" else "❌ Exit Games"
    kb.add(types.InlineKeyboardButton(b1, callback_data="start_game1"), types.InlineKeyboardButton(b2, callback_data="start_game2")); kb.add(types.InlineKeyboardButton(b3, callback_data="exit_game"))
    return kb
def get_inline_kb(uid, stage_idx):
    user = storage.get_user(uid); lang = user["lang"]; kb = types.InlineKeyboardMarkup(row_width=2)
    if stage_idx == 0: kb.add(types.InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa"), types.InlineKeyboardButton("🇺🇸 English", callback_data="lang_en")); return kb
    if stage_idx == 6:
        kb.row(types.InlineKeyboardButton("📲 Telegram", url=TELEGRAM_CHANNEL_URL))
        kb.row(types.InlineKeyboardButton("📸 Instagram", url=INSTAGRAM_URL))
    nav_buttons = []
    if stage_idx > 0: nav_buttons.append(types.InlineKeyboardButton("⬅️ قبلی" if lang == "fa" else "⬅️ Back", callback_data=f"stage_{stage_idx-1}"))
    if stage_idx < 7: nav_buttons.append(types.InlineKeyboardButton("➡️ بعدی" if lang == "fa" else "➡️ Next", callback_data=f"stage_{stage_idx+1}"))
    elif stage_idx == 7: nav_buttons.append(types.InlineKeyboardButton("📩 ارسال والت" if lang=="fa" else "📩 Submit Wallet", callback_data="input_wallet"))
    if nav_buttons: kb.add(*nav_buttons)
    if stage_idx==2: kb.row(types.InlineKeyboardButton("🧾 BscScan", url=BSC_SCAN_CONTRACT_URL))
    if stage_idx==3: kb.row(types.InlineKeyboardButton("🛒 PancakeSwap", url=PANCAKESWAP_SWAP_URL), types.InlineKeyboardButton("📊 DEXTools", url=DEXTOOLS_TOKEN_URL))
    if stage_idx==8: kb.row(types.InlineKeyboardButton("📢 کانال را دنبال کنید", url=TELEGRAM_CHANNEL_URL))
    return kb
def send_dashboard(chat_id, uid):
    user = storage.get_user(uid); lang = user["lang"]
    text = f"🐼 **پنل کاربری**\n💰 امتیاز: {user['points']}\n👥 زیرمجموعه: {user['referrals']}\n👛 والت: `{user['wallet']}`" if lang=="fa" else f"🐼 **Dashboard**\n💰 Points: {user['points']}\n👥 Referrals: {user['referrals']}\n👛 Wallet: `{user['wallet']}`"
    bot.send_message(chat_id, text, reply_markup=get_main_menu(uid), parse_mode="Markdown")
def send_stage(chat_id, uid, idx):
    user = storage.get_user(uid); user["stage"] = idx; storage.save()
    text = STAGES[idx][user["lang"]]; bot.send_photo(chat_id, STAGES[idx]["img"], caption=text, reply_markup=get_inline_kb(uid, idx))
def start_game1(chat_id, uid):
    user = storage.get_user(uid); user.update({"game1_active": True, "game2_active": False, "game1_number": random.randint(1, 5)}); storage.save()
    bot.send_message(chat_id, "🎯 عدد بین 1 تا 5 را حدس بزنید:")
def start_game2(chat_id, uid):
    user = storage.get_user(uid); user.update({"game2_active": True, "game1_active": False}); storage.save()
    bot.send_message(chat_id, "🪨 سنگ، کاغذ یا قیچی؟ (تایپ کنید)")
@bot.message_handler(commands=["start"])
def start(msg):
    uid = str(msg.from_user.id); user = storage.get_user(uid)
    if not user["is_registered"] and " " in msg.text:
        ref_id = msg.text.split(" ")[1]
        if ref_id != uid and ref_id in storage.users: user["ref_by"] = ref_id
    if user["is_registered"]: send_dashboard(msg.chat.id, uid)
    else: send_stage(msg.chat.id, uid, 0)
@bot.callback_query_handler(func=lambda c: True)
def cb(call):
    uid = str(call.from_user.id); user = storage.get_user(uid)
    if call.data == "start_game1": start_game1(call.message.chat.id, uid)
    elif call.data == "start_game2": start_game2(call.message.chat.id, uid)
    elif call.data == "exit_game":
        user.update({"game1_active": False, "game2_active": False}); storage.save()
        bot.delete_message(call.message.chat.id, call.message.message_id); send_dashboard(call.message.chat.id, uid)
    elif call.data.startswith("lang_"):
        user["lang"] = call.data.split("_")[1]; storage.save()
        bot.delete_message(call.message.chat.id, call.message.message_id); send_stage(call.message.chat.id, uid, 1)
    elif call.data.startswith("stage_"):
        idx = int(call.data.split("_")[1])
        bot.delete_message(call.message.chat.id, call.message.message_id); send_stage(call.message.chat.id, uid, idx)
    elif call.data == "input_wallet":
        user["awaiting_wallet"] = True; storage.save(); bot.send_message(call.message.chat.id, "👛 آدرس والت خود را ارسال کنید:")
    bot.answer_callback_query(call.id)
@bot.message_handler(func=lambda m: True)
def handle_text(msg):
    uid = str(msg.from_user.id); chat_id = msg.chat.id; user = storage.get_user(uid); text = msg.text.strip()
    if text in ["📊 پنل کاربری", "📊 Dashboard"]: send_dashboard(chat_id, uid); return
    if text in ["🔗 لینک دعوت", "🔗 Referral Link"]: bot.send_message(chat_id, f"🔗 لینک دعوت شما:\n`https://t.me/{bot.get_me().username}?start={uid}`", parse_mode="Markdown"); return
    if text in ["🏆 جدول امتیازات", "🏆 Leaderboard"]:
        top = sorted(storage.users.items(), key=lambda x: x[1].get("points", 0), reverse=True)[:10]
        res = "🏆 ۱۰ نفر برتر:\n\n"; [res := res + f"{i+1}. User {u_id[-4:]}: {u.get('points',0)} pts\n" for i, (u_id, u) in enumerate(top)]; bot.send_message(chat_id, res); return
    if text in ["🎮 ورود به بخش بازی‌ها", "🎮 Enter Game Zone"]: bot.send_message(chat_id, "به بخش بازی خوش آمدید! کدام بازی؟", reply_markup=get_game_menu_kb(uid)); return
    if user.get("awaiting_wallet"):
        if re.match(r"^0x[a-fA-F0-9]{40}$", text):
            user.update({"wallet": text, "awaiting_wallet": False, "is_registered": True, "points": user.get("points", 0)+500})
            if user["ref_by"] and user["ref_by"] in storage.users:
                storage.users[user["ref_by"]]["points"] = storage.users[user["ref_by"]].get("points", 0) + 200
                storage.users[user["ref_by"]]["referrals"] = storage.users[user["ref_by"]].get("referrals", 0) + 1
            storage.save(); bot.reply_to(msg, "✅ ثبت‌نام کامل شد!"); send_dashboard(chat_id, uid)
        else: bot.reply_to(msg, "❌ آدرس والت نامعتبر است. لطفاً یک آدرس صحیح (شروع با 0x) ارسال کنید.")
        return
    if user.get("game1_active"):
        result_msg = ""
        if text.isdigit() and int(text) == user["game1_number"]: user["points"] = user.get("points", 0) + 50; result_msg = "🎉 درست بود! +50 امتیاز"
        else: result_msg = f"❌ اشتباه بود! عدد درست {user['game1_number']} بود."
        user["game1_active"] = False; storage.save()
        bot.send_message(chat_id, f"{result_msg}\n\nدوباره بازی می‌کنی؟", reply_markup=get_game_menu_kb(uid)); return
    if user.get("game2_active"):
        choices = ["سنگ", "کاغذ", "قیچی"]; bot_choice = random.choice(choices); result_msg = ""
        if text in choices:
            if text == bot_choice: result_msg = "🤝 مساوی!"
            elif (text=="سنگ" and bot_choice=="قیچی") or (text=="کاغذ" and bot_choice=="سنگ") or (text=="قیچی" and bot_choice=="کاغذ"): user["points"] = user.get("points", 0) + 50; result_msg = f"🔥 بردی! من {bot_choice} بودم. +50 امتیاز"
            else: result_msg = f"💀 باختی! من {bot_choice} بودم."
            user["game2_active"] = False; storage.save()
            bot.send_message(chat_id, f"{result_msg}\n\nدوباره بازی می‌کنی؟", reply_markup=get_game_menu_kb(uid)); return

# ================== WEBHOOK SETUP FOR RENDER ==================
@app.route('/' + BOT_TOKEN, methods=['POST'])
def getMessage():
    json_string = request.get_data().decode('utf-8')
    update = telebot.types.Update.de_json(json_string)
    bot.process_new_updates([update])
    return "!", 200

@app.route("/")
def webhook():
    bot.remove_webhook()
    bot.set_webhook(url=f'{DOMAIN}/{BOT_TOKEN}')
    return "Webhook set!", 200

if __name__ == "__main__":
    if not BOT_TOKEN or not DOMAIN:
        print("ERROR: BOT_TOKEN and DOMAIN environment variables are required for webhook mode!")
    else:
        print("Dumb Panda Final Production Bot (Webhook Mode, Full Texts) is running...")
        app.run(host="0.0.0.0", port=int(os.environ.get('PORT', 5000)))