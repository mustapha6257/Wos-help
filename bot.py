import telebot
from telebot import types
import openai

# الإعدادات
TELEGRAM_TOKEN = '8766654767:AAHlAVTmjDFtfMp1Z5rLW55uBDQrVA0iN08'
OPENAI_API_KEY = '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'
openai.api_key = OPENAI_API_KEY

bot = telebot.TeleBot(TELEGRAM_TOKEN)

# قاموس لتخزين لغة كل مستخدم (في الإنتاج يفضل استخدام قاعدة بيانات SQL)
user_languages = {}

# قراءة ملف المعلومات
with open("whiteout_guide.txt", "r", encoding="utf-8") as f:
    game_data = f.read()

# دالة إنشاء أزرار اللغة
def language_keyboard():
    keyboard = types.InlineKeyboardMarkup()
    btn_ar = types.InlineKeyboardButton("العربية 🇸🇦", callback_data="lang_ar")
    btn_en = types.InlineKeyboardButton("English 🇺🇸", callback_data="lang_en")
    keyboard.add(btn_ar, btn_en)
    return keyboard

# الرد على أمر /start
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "مرحباً بك في مساعد Whiteout Survival!\nيرجى اختيار لغتك المفضلة أولاً:", 
                 reply_markup=language_keyboard())

# معالجة اختيار اللغة من الأزرار
@bot.callback_query_handler(func=lambda call: call.data.startswith('lang_'))
def set_language(call):
    lang = "ar" if call.data == "lang_ar" else "en"
    user_languages[call.from_user.id] = lang
    
    msg = "تم ضبط اللغة إلى العربية. كيف يمكنني مساعدتك في اللعبة؟" if lang == "ar" else "Language set to English. How can I help you with the game?"
    bot.answer_callback_query(call.id)
    bot.edit_message_text(chat_id=call.message.chat.id, message_id=call.message.message_id, text=msg)

# معالجة الرسائل
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.from_user.id
    bot_username = bot.get_me().username

    # التحقق من وجود التاج في المجموعات
    if message.chat.type != 'private':
        if f"@{bot_username}" not in message.text:
            return

    # إذا لم يختار المستخدم لغة بعد
    if user_id not in user_languages:
        bot.reply_to(message, "من فضلك اختر لغتك أولاً باستخدام الأمر /start", reply_markup=language_keyboard())
        return

    lang = user_languages[user_id]
    user_query = message.text.replace(f"@{bot_username}", "").strip()

    # صياغة التعليمات لـ GPT بناءً على اللغة المختارة
    system_prompt = (
        f"You are an expert assistant for Whiteout Survival game. Use this data: {game_data}. "
        f"The user's preferred language is {'Arabic' if lang == 'ar' else 'English'}. "
        "Always respond in that language."
    )

    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_query}
            ]
        )
        bot.reply_to(message, response.choices[0].message.content)
    except Exception as e:
        bot.reply_to(message, "❌ حدث خطأ في الاتصال بالذكاء الاصطناعي.")

bot.polling()
