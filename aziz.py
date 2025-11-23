import logging
import re
from deep_translator import GoogleTranslator
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8317700148:AAGxWtsesHbrZkGE8zKCGlJInGWxiWBoDr4"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Google Translator tillari
BASE_LANGS = GoogleTranslator().get_supported_languages(as_dict=True)

# 100+ TIL UCHUN TO‘LIQ BAYROQLAR
FLAGS = {
    "afrikaans": "🇿🇦", "albanian": "🇦🇱", "amharic": "🇪🇹", "arabic": "🇸🇦",
    "armenian": "🇦🇲", "azerbaijani": "🇦🇿", "basque": "🇪🇸", "belarusian": "🇧🇾",
    "bengali": "🇧🇩", "bosnian": "🇧🇦", "bulgarian": "🇧🇬", "catalan": "🇪🇸",
    "cebuano": "🇵🇭", "chichewa": "🇲🇼", "chinese": "🇨🇳", "corsican": "🇫🇷",
    "croatian": "🇭🇷", "czech": "🇨🇿", "danish": "🇩🇰", "dutch": "🇳🇱",
    "english": "🇬🇧", "esperanto": "🌐", "estonian": "🇪🇪", "filipino": "🇵🇭",
    "finnish": "🇫🇮", "french": "🇫🇷", "frisian": "🇳🇱", "galician": "🇪🇸",
    "georgian": "🇬🇪", "german": "🇩🇪", "greek": "🇬🇷", "gujarati": "🇮🇳",
    "haitian creole": "🇭🇹", "hausa": "🇳🇬", "hawaiian": "🇺🇸", "hebrew": "🇮🇱",
    "hindi": "🇮🇳", "hmong": "🌐", "hungarian": "🇭🇺", "icelandic": "🇮🇸",
    "igbo": "🇳🇬", "indonesian": "🇮🇩", "irish": "🇮🇪", "italian": "🇮🇹",
    "japanese": "🇯🇵", "javanese": "🇮🇩", "kannada": "🇮🇳", "kazakh": "🇰🇿",
    "khmer": "🇰🇭", "korean": "🇰🇷", "kurdish": "🇮🇶", "kyrgyz": "🇰🇬",
    "lao": "🇱🇦", "latin": "🇻🇦", "latvian": "🇱🇻", "lithuanian": "🇱🇹",
    "luxembourgish": "🇱🇺", "macedonian": "🇲🇰", "malagasy": "🇲🇬", "malay": "🇲🇾",
    "malayalam": "🇮🇳", "maltese": "🇲🇹", "maori": "🇳🇿", "marathi": "🇮🇳",
    "mongolian": "🇲🇳", "myanmar": "🇲🇲", "nepali": "🇳🇵", "norwegian": "🇳🇴",
    "odia": "🇮🇳", "pashto": "🇦🇫", "persian": "🇮🇷", "polish": "🇵🇱",
    "portuguese": "🇵🇹", "punjabi": "🇵🇰", "romanian": "🇷🇴", "russian": "🇷🇺",
    "samoan": "🇼🇸", "scots gaelic": "🏴", "serbian": "🇷🇸", "sesotho": "🇱🇸",
    "shona": "🇿🇼", "sindhi": "🇵🇰", "sinhala": "🇱🇰", "slovak": "🇸🇰",
    "slovenian": "🇸🇮", "somali": "🇸🇴", "spanish": "🇪🇸", "sundanese": "🇮🇩",
    "swahili": "🇰🇪", "swedish": "🇸🇪", "tajik": "🇹🇯", "tamil": "🇮🇳",
    "telugu": "🇮🇳", "thai": "🇹🇭", "turkish": "🇹🇷", "ukrainian": "🇺🇦",
    "urdu": "🇵🇰", "uyghur": "🇨🇳", "uzbek": "🇺🇿", "vietnamese": "🇻🇳",
    "welsh": "🏴", "xhosa": "🇿🇦", "yiddish": "🇮🇱", "yoruba": "🇳🇬",
    "zulu": "🇿🇦"
}

# BAYROQ + TIL NOMI → REAL TARJIMA KODI
LANGS = {}
for name, code in BASE_LANGS.items():
    flag = FLAGS.get(name.lower(), "🌐")
    LANGS[f"{flag} {name.capitalize()}"] = code

BACK = "🔙 Orqaga"

def is_valid_word(text: str) -> bool:
    if len(text) < 2:
        return False
    if any(ch.isdigit() for ch in text):
        return False
    if not re.match(r"^[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳŞşÇçĞğÜüÖöİı' -]+$", text):
        return False
    if re.search(r"(.)\1{4,}", text):
        return False
    return True

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["step"] = "choose_source"
    keyboard = make_keyboard(list(LANGS.keys()))
    await update.message.reply_text(
        "🌍 *100+ tilda tarjima qiladigan bot*\n\n"
        "Avval *manba tilini* tanlang:",
        reply_markup=keyboard
    )

def make_keyboard(items):
    rows = []
    items = items.copy()
    items.append(BACK)
    for i in range(0, len(items), 3):
        rows.append(items[i:i+3])
    return ReplyKeyboardMarkup(rows, resize_keyboard=True)

async def go_back(update, context):
    step = context.user_data.get("step")

    if step == "choose_target":
        context.user_data["step"] = "choose_source"
        kb = make_keyboard(list(LANGS.keys()))
        await update.message.reply_text("🔙 Manba tilini qayta tanlang:", reply_markup=kb)
        return

    if step == "translate":
        context.user_data["step"] = "choose_target"
        kb = make_keyboard(list(LANGS.keys()))
        await update.message.reply_text("🔙 Target tilni qayta tanlang:", reply_markup=kb)
        return

    await start(update, context)

async def language_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == BACK:
        return await go_back(update, context)

    if text not in LANGS:
        return

    step = context.user_data.get("step")

    if step == "choose_source":
        context.user_data["source"] = LANGS[text]
        context.user_data["step"] = "choose_target"
        kb = make_keyboard(list(LANGS.keys()))
        await update.message.reply_text("🔁 Endi *target tilni* tanlang:", reply_markup=kb)

    elif step == "choose_target":
        context.user_data["target"] = LANGS[text]
        context.user_data["step"] = "translate"
        await update.message.reply_text(
            f"✅ Tillar tanlandi!\n"
            f"Manba: {context.user_data['source']}\n"
            f"Target: {context.user_data['target']}\n\n"
            "✍️ Endi matn yuboring.",
            reply_markup=ReplyKeyboardMarkup([[BACK]], resize_keyboard=True)
        )

async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text

    if text == BACK:
        return await go_back(update, context)

    if context.user_data.get("step") != "translate":
        return

    if not is_valid_word(text):
        return await update.message.reply_text("❌ Bunday so‘z mavjud emas.")

    src = context.user_data["source"]
    tgt = context.user_data["target"]

    try:
        translated = GoogleTranslator(source=src, target=tgt).translate(text)

        if translated.lower() == text.lower():
            return await update.message.reply_text("❌ Bunday so‘z topilmadi.")

        await update.message.reply_text(f"🌐 Tarjima:\n{translated}")

    except:
        await update.message.reply_text("❌ Tarjimada xatolik yuz berdi.")

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Regex("|".join(LANGS.keys())) | filters.Regex(BACK), language_selection))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, translate))

    print("Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    main()
