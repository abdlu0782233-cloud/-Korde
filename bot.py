import os
import telebot
import random
import re
from flask import Flask, request

TOKEN = "8575847456:AAE0K2YUmc5Ri77kFwrl14IIMV999ewfpeU"
WEBHOOK_URL = "https://web-production-aa4e6.up.railway.app/" 

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__) 

GREETING_PARTS_1 = ["يا هلا", "أهلاً", "مرحباً", "نورتنا", "يسعد هالمسا", "تحياتي", "يا مية هلا", "منور"]
GREETING_PARTS_2 = ["يا غالي", "يا بطل", "يا طيب", "يا مبدع", "يا صديقي", "يا ورد", "بطلنا", "يا عيوني"]
KIND_WELCOME = ["يا مرحباً بـ {name}، أشرقت الأنوار بوجودك! 🌟", "أهلاً بـ {name}، نورتنا بوجودك اللطيف! ✨", "بكل ود ومحبة، نرحب بـ {name} معنا. 🌸"]
FLIRT = ["عيونك أجمل من أي كلام.", "أنت شخص مميز جداً.", "وجودك يخلي اليوم أحلى.", "كلامك مثل الع العسل."]
JOKES = [
    "محشش سأل أخوه: إيش الفرق بين الأسبوع والصحراء؟ 😂", 
    "بخيل طاح في البير قال أهم شيء ما تشربون الموية! 💸", 
    "غبي دخل الامتحان قال: هو اسم دلع لواحد اسمه وفاء! 😂"
]
QUOTES = ["النجاح ليس النهاية. 🚀", "كن أنت التغيير. ✨", "الحياة تجربة شجاعة. 💪", "العلم نور. 💡"]
GAMES = ["حجر ورقة مقص 🪨", "رمي النرد 🎲", "تخمين الرقم 🔢", "لعبة الألغاز 🧠"]
BAD_WORDS = ["سكس", "اباحي", "عري", "نيك", "قذر", "شرموطة"]

def is_user_admin(message):
    try:
        if message.chat.type == "private":
            return True
        admins = bot.get_chat_administrators(message.chat.id)
        for admin in admins:
            if admin.user.id == message.from_user.id:
                return True
        return False
    except: 
        return False

@bot.message_handler(content_types=['new_chat_members'])
def welcome_new(message):
    for new_user in message.new_chat_members:
        name = new_user.first_name if new_user.first_name else "الصديق"
        bot.reply_to(message, random.choice(KIND_WELCOME).format(name=name))

@bot.message_handler(func=lambda m: True)
def handle_all(message):
    text = message.text.lower() if message.text else ""
    chat_id = message.chat.id
    
    if message.chat.type != "private" and not is_user_admin(message):
        if re.search(r'http[s]?://|t\.me/|www\.|@', text) or any(word in text for word in BAD_WORDS):
            try:
                bot.delete_message(chat_id, message.message_id)
                return
            except: 
                pass

    if message.reply_to_message and any(cmd in text for cmd in ["طرد", "كتم", "فك كتم", "حظر"]):
        if message.chat.type == "private":
            bot.reply_to(message, "⚠️ هذه الأوامر تعمل داخل المجموعات فقط!")
            return
            
        if not is_user_admin(message):
            bot.reply_to(message, "⚠️ عذراً، هذه الأوامر للمشرفين فقط!")
            return
        
        target_id = message.reply_to_message.from_user.id
        try:
            if "طرد" in text: 
                bot.ban_chat_member(chat_id, target_id)
                bot.unban_chat_member(chat_id, target_id)
                bot.reply_to(message, "✅ تم طرد العضو بنجاح.")
            elif "كتم" in text: 
                bot.restrict_chat_member(chat_id, target_id, can_send_messages=False)
                bot.reply_to(message, "🔇 تم كتم العضو.")
            elif "فك كتم" in text: 
                bot.restrict_chat_member(chat_id, target_id, can_send_messages=True, can_send_audios=True, can_send_documents=True, can_send_photos=True, can_send_videos=True, can_send_video_notes=True, can_send_voice_notes=True, can_send_polls=True, can_other_messages=True, can_add_web_page_previews=True)
                bot.reply_to(message, "✅ تم فك الكتم عن العضو.")
            elif "حظر" in text: 
                bot.ban_chat_member(chat_id, target_id)
                bot.reply_to(message, "🚫 تم حظر العضو نهائياً.")
        except:
            bot.reply_to(message, f"❌ حدث خطأ، تأكد أن البوت مشرف ولديه الصلاحيات الكاملة.")
        return

    if text == "لارا":
        bot.reply_to(message, "👩‍💻 **أنا لارا، مساعدتك الذكية!**\nاكتب: نكتة، اقتباس، لعبة، غزلني، أو رحب بي.\n⚙️ **إدارة:** (طرد، كتم، فك كتم، حظر) بالرد على الرسالة.")
    elif any(word in text for word in ["سلام عليكم", "السلام عليكم", "شلونكم", "هلا", "مرحبا"]):
        bot.reply_to(message, f"{random.choice(GREETING_PARTS_1)} {random.choice(GREETING_PARTS_2)}!")
    elif "غزلني" in text: 
        bot.reply_to(message, random.choice(FLIRT))
    elif "نكتة" in text: 
        bot.reply_to(message, random.choice(JOKES))
    elif "اقتباس" in text: 
        bot.reply_to(message, random.choice(QUOTES))
    elif "لعبة" in text: 
        bot.reply_to(message, f"🎮 أنا اخترت لك: {random.choice(GAMES)}")

@app.route('/' + TOKEN, methods=['POST'])
def getMessage():
    json_string = request.stream.read().decode('utf-8')
    update = telebot.types.Update.de_json(json_string)
    bot.process_new_updates([update])
    return "!", 200

@app.route('/')
def webhook_setup():
    bot.remove_webhook()
    status = bot.set_webhook(url=WEBHOOK_URL + TOKEN)
    if status:
        return "تم تفعيل وتحديث البوت بنجاح عبر الـ Webhook! 🚀", 200
    else:
        return "فشل تفعيل الـ Webhook، تحقق من الإعدادات.", 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get('PORT', 5000)))

