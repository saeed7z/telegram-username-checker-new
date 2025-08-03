import time
import requests
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from keep_alive import keep_alive
import os

BOT_TOKEN = os.environ.get("BOT_TOKEN")

def check_instagram(username):
    url = f"https://www.instagram.com/{username}/"
    response = requests.get(url)
    return response.status_code == 404

def check_tiktok(username):
    url = f"https://www.tiktok.com/@{username}"
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers)
    return response.status_code == 404

def main_keyboard():
    return ReplyKeyboardMarkup(
        [["/inst", "/tiktok"]],
        resize_keyboard=True
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        """👋 مرحباً بك في بوت فحص اليوزرات.

اختر الخدمة التي تريد استخدامها:
/inst - فحص إنستقرام
/tiktok - فحص تيك توك

ثم أرسل قائمة اليوزرات، كل واحد في سطر جديد.""",
        reply_markup=main_keyboard()
    )

async def inst(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = "instagram"
    await update.message.reply_text(
        """🟪 أرسل الآن اليوزرات كل واحد في سطر جديد لفحصهم في إنستقرام.""",
        reply_markup=main_keyboard()
    )

async def tiktok(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["mode"] = "tiktok"
    await update.message.reply_text(
        """🎶 أرسل الآن اليوزرات كل واحد في سطر جديد لفحصهم في تيك توك.""",
        reply_markup=main_keyboard()
    )

async def handle_usernames(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode")
    if mode not in ["instagram", "tiktok"]:
        await update.message.reply_text(
            """❗️اختر الخدمة أولاً باستخدام الأزرار /inst أو /tiktok.""",
            reply_markup=main_keyboard()
        )
        return

    usernames = [
        line.strip().replace("@", "")
        for line in update.message.text.strip().splitlines()
        if line.strip()
    ]

    await update.message.reply_text("🔎 جاري الفحص...")

    for username in usernames:
        if mode == "instagram":
            available = check_instagram(username)
            msg = f"📷 @{username} على إنستقرام:\n{'✅ متاح' if available else '❌ مستخدم'}"
        else:
            available = check_tiktok(username)
            msg = f"🎵 @{username} على تيك توك:\n{'✅ متاح' if available else '❌ مستخدم'}"

        await update.message.reply_text(msg, reply_markup=main_keyboard())
        time.sleep(5)

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("inst", inst))
    app.add_handler(CommandHandler("tiktok", tiktok))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_usernames))
    app.run_polling()

if __name__ == "__main__":
    keep_alive()
    main()
