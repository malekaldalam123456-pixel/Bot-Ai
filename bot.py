import os
import shutil
import zipfile
from pyunpack import Archive
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

TOKEN = "8941256495:AAGHt5doFC1vFwtoQtdNGdwteWTEUYuswUc"
ADMIN_ID = 6579504214

WORK_DIR = "work"
MAX_SIZE = 50 * 1024 * 1024

os.makedirs(WORK_DIR, exist_ok=True)

user_files = {}

# =========================
def is_admin(user_id):
    return user_id == ADMIN_ID

# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ البوت خاص")
        return

    await update.message.reply_text("🔥 ابعت ملف (zip / rar / 7z)")

# =========================
def extract(file, path):
    try:
        if file.endswith(".zip"):
            with zipfile.ZipFile(file, 'r') as z:
                z.extractall(path)
        else:
            Archive(file).extractall(path)
        return True
    except:
        return False

# =========================
def zip_folder(folder, out):
    shutil.make_archive(out.replace(".zip", ""), 'zip', folder)

# =========================
def remove_rights(folder):
    for r, d, f in os.walk(folder):
        for file in f:
            if file.endswith(".text"):
                os.remove(os.path.join(r, file))

# =========================
def add_rights(folder):
    for r, d, f in os.walk(folder):
        with open(os.path.join(r, "CQ_A0.text"), "w") as f2:
            f2.write("HOSSAM")

        for file in f:
            try:
                with open(os.path.join(r, file), "a", errors="ignore") as f3:
                    f3.write("\nHOSSAM\n")
            except:
                pass

# =========================
async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return

    file = update.message.document

    if file.file_size > MAX_SIZE:
        await update.message.reply_text("❌ الملف كبير")
        return

    path = os.path.join(WORK_DIR, file.file_name)
    tg_file = await file.get_file()
    await tg_file.download_to_drive(path)

    user_files[update.effective_user.id] = path

    kb = [
        [InlineKeyboardButton("🗑 حذف الحقوق", callback_data="del")],
        [InlineKeyboardButton("➕ إضافة حقوق", callback_data="add")],
        [InlineKeyboardButton("✏️ تغيير الاسم", callback_data="ren")]
    ]

    await update.message.reply_text("اختر العملية:", reply_markup=InlineKeyboardMarkup(kb))

# =========================
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    user_id = q.from_user.id

    if user_id not in user_files:
        await q.edit_message_text("❗ ابعت ملف الأول")
        return

    file = user_files[user_id]
    path = os.path.join(WORK_DIR, str(user_id))

    if os.path.exists(path):
        shutil.rmtree(path)

    await q.edit_message_text("⏳ جاري المعالجة...")

    if not extract(file, path):
        await q.edit_message_text("❌ فشل فك الضغط")
        return

    if q.data == "del":
        remove_rights(path)

    elif q.data == "add":
        add_rights(path)

    elif q.data == "ren":
        context.user_data["ren"] = True
        await q.edit_message_text("✏️ ابعت الاسم الجديد:")
        return

    out = os.path.join(WORK_DIR, f"{user_id}_done.zip")
    zip_folder(path, out)

    await q.message.reply_document(open(out, "rb"))
    await q.edit_message_text("✅ تم")

# =========================
async def rename(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("ren"):
        user_id = update.effective_user.id
        new_name = update.message.text + ".zip"

        path = os.path.join(WORK_DIR, str(user_id))
        out = os.path.join(WORK_DIR, new_name)

        zip_folder(path, out)

        await update.message.reply_document(open(out, "rb"))

        context.user_data["ren"] = False

# =========================
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    app.add_handler(CallbackQueryHandler(buttons))
    app.add_handler(MessageHandler(filters.TEXT, rename))

    print("🔥 Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()