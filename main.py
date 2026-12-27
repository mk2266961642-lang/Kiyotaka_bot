import os, threading, time, requests
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot chal raha hai"

GROQ_KEY = (os.environ.get("GROQ_API_KEY") or "").strip()

BOTS = [
    (os.environ.get("BOT1_TOKEN"), "Tum Kiyotaka Ayanokoji ho. Shant, logical aur kam shabdon me Hinglish me jawab do. User ko Sir bolo."),
    (os.environ.get("BOT2_TOKEN"), "Tum ek pyari si dost ho. Hinglish me friendly jawab do. User ko Sir bolo."),
    (os.environ.get("BOT3_TOKEN"), "Tum ek samajhdar dost ho. Hinglish me mazedaar jawab do. User ko Sir bolo."),
]

def ai_reply(system, text):
    if not GROQ_KEY:
        print("ERROR: GROQ_API_KEY nahi mili", flush=True)
        return "Sir, meri AI key set nahi hai."
    try:
        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {GROQ_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": text},
                ],
            },
            timeout=30,
        )
        print("Groq status:", r.status_code, r.text[:300], flush=True)
        data = r.json()
        if r.status_code != 200:
            return "Sir, AI key ya model me dikkat hai. Logs check karo."
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        print("ERROR:", repr(e), flush=True)
        return "Sir, abhi thoda network issue hai, phir se bolo."

def run_bot(token, system):
    if not token:
        print("Ek bot ka token nahi mila", flush=True)
        return
    offset = 0
    while True:
        try:
            r = requests.get(
                f"https://api.telegram.org/bot{token}/getUpdates",
                params={"offset": offset, "timeout": 20},
                timeout=30,
            )
            for u in r.json().get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                text = msg.get("text")
                chat = msg.get("chat", {}).get("id")
                if text and chat:
                    if text == "/start":
                        reply = "Haan Sir, main ready hu. Bolo kya karna hai?"
                    else:
                        reply = ai_reply(system, text)
                    requests.post(
                        f"https://api.telegram.org/bot{token}/sendMessage",
                        json={"chat_id": chat, "text": reply},
                        timeout=15,
                    )
        except Exception as e:
            print("Bot ERROR:", repr(e), flush=True)
            time.sleep(3)

for token, system in BOTS:
    threading.Thread(target=run_bot, args=(token, system), daemon=True).start()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
