# reponse_generator.py
def generer_reponse(message):
    message = message.lower()
    if "merci" in message or "super" in message or "génial" in message:
        return "Merci beaucoup ! Nous sommes ravis que vous soyez satisfait(e) 😊"
    elif "urgent" in message or "aidez-moi" in message:
        return "Nous traitons votre demande en priorité. Quel est le problème exact ? 🚨"
    elif "problème" in message or "cassé" in message:
        return "Je suis désolé pour ce désagrément. Un agent va vous répondre sous peu 🙁"
    else:
        return "Je suis désolé, je n'ai pas compris votre demande."
