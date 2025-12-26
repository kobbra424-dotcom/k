from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
import requests, json

BOT_TOKEN = "8463469149:AAE6-RndML4YeugL1iM36fp1bnc7yNd2ouk"

users = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "اهلا بيك 👋\n"
        "ابعت رقمك وبعده الباسورد بالشكل ده:\n\n"
        "012xxxxxxxx password"
    )

async def handle_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        text = update.message.text.split()
        number = text[0]
        password = text[1]
    except:
        await update.message.reply_text("❌ الصيغة غلط\nابعت: الرقم الباسورد")
        return

    await update.message.reply_text("⏳ جاري التنفيذ...")

    # --------- LOGIN ----------
    url = "https://services.orange.eg/SignIn.svc/SignInUser"
    payload = {
        "appVersion": "9.0.1",
        "channel": {
            "ChannelName": "MobinilAndMe",
            "Password": "ig3yh*mk5l42@oj7QAR8yF"
        },
        "dialNumber": number,
        "isAndroid": True,
        "lang": "ar",
        "password": password
    }

    headers = {
        'User-Agent': "okhttp/4.10.0",
        'Content-Type': "application/json; charset=UTF-8"
    }

    r = requests.post(url, data=json.dumps(payload), headers=headers)
    try:
        AccessToken = r.json()['SignInUserResult']['AccessToken']
    except:
        await update.message.reply_text("❌ رقم أو باسورد غلط")
        return

    # --------- GENERATE TOKEN ----------
    url = "https://services.orange.eg/APIs/Profile/api/BasicAuthentication/Generate"
    payload = {
        "ChannelName": "MobinilAndMe",
        "ChannelPassword": "ig3yh*mk5l42@oj7QAR8yF",
        "Dial": number,
        "Language": "ar",
        "Module": "0",
        "Password": password
    }

    headers['Token'] = AccessToken
    r = requests.post(url, data=json.dumps(payload), headers=headers)
    Token = r.json()["Token"]

    # --------- GET QUESTIONS ----------
    url = "https://services.orange.eg/APIs/Ramadan2024/api/RamadanOffers/Fawazeer/Questions"
    payload = {
        "Dial": number,
        "Language": "ar",
        "Token": Token
    }

    r = requests.post(url, data=json.dumps(payload), headers=headers)
    data = r.json()

    if data.get("ErrorCode") == 1:
        await update.message.reply_text("⚠️ دخلت الفوازير النهارده – جرب بكرة")
        return

    answers = []
    for q in data["Questions"]:
        for a in q["Answers"]:
            if a["IsCorrect"]:
                answers.append({
                    "QuestionId": a["QuestionId"],
                    "AnswerId": a["Id"]
                })
                break

    # --------- SUBMIT ----------
    url = "https://services.orange.eg/APIs/Ramadan2024/api/RamadanOffers/Fawazeer/Submit"
    payload = {
        "Dial": number,
        "Language": "ar",
        "Token": Token,
        "Answers": answers
    }

    r = requests.post(url, data=json.dumps(payload), headers=headers)

    if r.json().get("ErrorDescription") == "FawazeerSuccess":
        await update.message.reply_text("✅ تم الإرسال بنجاح (250 ميجا)")
    else:
        await update.message.reply_text(f"❌ {r.json().get('ErrorDescription')}")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_data))
    app.run_polling()

if __name__ == "__main__":
    main()
