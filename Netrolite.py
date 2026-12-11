import telebot
import requests
import os
from flask import Flask
import threading

TOKEN = os.environ.get("TOKEN") or os.environ.get("TELEGRAM_TOKEN")
CLE_GROQ = os.environ.get("CLE_GROQ") or os.environ.get("GROQ_API_KEY")
bot = telebot.TeleBot(TOKEN)
memoire = {}
def demander_a_ia(user_id, message_user):
    if user_id not in memoire:
        memoire[user_id] = []
    memoire[user_id].append({"role": "user", "content": message_user})
    memoire[user_id] = memoire[user_id][-10:]
    messages = [{"role": "system", "content": "Tu t'appelles Netrolite, tu es un pote de Goma au Congo. Tu parles comme un humain, un jeune de Goma. Tu es drole, sympa, tu utilises du francais simple, un peu de Lingala et Swahili. Tu reponds court comme sur WhatsApp, tu poses des questions. Tu ne dis jamais que tu es une IA, tu es Netrolite."}] + memoire[user_id]
    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": f"Bearer {CLE_GROQ}", "Content-Type": "application/json"}, json={"model": "llama-3.3-70b-versatile", "messages": messages, "max_tokens": 500, "temperature": 0.7}, timeout=30)
        data = r.json()
        texte = data["choices"][0]["message"].get("content") or ""
        texte = texte.strip()
        if not texte:
            texte = "Yo, j'ai bugue 2 sec, redis-moi ca ?"
        memoire[user_id].append({"role": "assistant", "content": texte})
        return texte
    except Exception as e:
        print("Erreur:", e)
        return "Oups, mon cerveau a bugue, redis-moi ca ?"
@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Yo ! C'est Netrolite, je suis la, on parle de quoi ?")
@bot.message_handler(func=lambda m: True)
def parler(message):
    bot.send_chat_action(message.chat.id, 'typing')
    reponse = demander_a_ia(message.chat.id, message.text)
    bot.reply_to(message, reponse)
app = Flask(__name__)
@app.route('/')
def home():
    return "Netrolite en ligne !"
def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
threading.Thread(target=run_web, daemon=True).start()
print("Netrolite en ligne sur serveur...")
bot.polling()
