import streamlit as st
from datetime import datetime
import pandas as pd
import os
import google.generativeai as genai
from transformers import pipeline
from gtts import gTTS
from langdetect import detect
import base64
from dotenv import load_dotenv

# ------------------ CHARGEMENT CLÉ API ------------------
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=GOOGLE_API_KEY)

# ------------------ CONFIGURATION PAGE ------------------
st.set_page_config(page_title="Chatbot Cam2Drive", layout="wide")

# ------------------ CSS DESIGN ------------------
st.markdown("""
    <style>
        .main { background-color: #f7f9fc; padding: 20px; }
        .chat-container {
            background-color: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.1);
        }
        .user-message, .bot-message {
            padding: 12px 18px;
            margin: 10px 0;
            border-radius: 20px;
            max-width: 80%;
            display: inline-block;
            word-wrap: break-word;
        }
        .user-message {
            background-color: #DCF8C6;
            margin-left: auto;
        }
        .bot-message {
            background-color: #E6E6E6;
            color: #333;
        }
        .sentiment-tag {
            font-size: 0.9em;
            color: #555;
            margin-bottom: 5px;
        }
    </style>
""", unsafe_allow_html=True)

# ------------------ SESSION INIT ------------------
st.sidebar.title("📁 Historique")
if "sessions" not in st.session_state:
    st.session_state.sessions = {}
if "current_session" not in st.session_state:
    st.session_state.current_session = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

for session_name in st.session_state.sessions.keys():
    if st.sidebar.button(session_name):
        st.session_state.current_session = session_name

if st.sidebar.button("➕ Nouvelle conversation"):
    new_session = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    st.session_state.sessions[new_session] = []
    st.session_state.current_session = new_session

# ------------------ TITRE ------------------
st.title("🤖 Chatbot Cam2Drive")
st.markdown("Posez votre question ou exprimez votre avis (français ou arabe) :")

# ------------------ SENTIMENT ANALYSIS ------------------
sentiment_pipeline = pipeline("sentiment-analysis", model="nlptown/bert-base-multilingual-uncased-sentiment")
LOG_FILE = "data/logs.csv"

def convertir_note_sentiment(label):
    score = int(label.split()[0])
    if score <= 2:
        return "NEGATIVE", score / 5
    elif score == 3:
        return "NEUTRAL", score / 5
    else:
        return "POSITIVE", score / 5

def analyser_et_enregistrer(message):
    result = sentiment_pipeline(message)[0]
    sentiment, adjusted_score = convertir_note_sentiment(result['label'])
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    os.makedirs("data", exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{now},{message},{sentiment},{adjusted_score:.4f}\n")
    return sentiment, adjusted_score

# ------------------ SYNTHÈSE VOCALE ------------------
def synthese_vocale(text, lang_code):
    try:
        tts = gTTS(text=text, lang=lang_code)
        audio_path = "data/audio.mp3"
        tts.save(audio_path)
        with open(audio_path, "rb") as f:
            audio_bytes = f.read()
            b64 = base64.b64encode(audio_bytes).decode()
            audio_html = f"""
                <audio controls autoplay>
                    <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
                    Votre navigateur ne supporte pas l'audio.
                </audio>
            """
            return audio_html
    except Exception as e:
        return f"Erreur TTS : {e}"

# ------------------ RÉPONSE LOCALE DE SECOURS ------------------
def generate_response_local(message):
    message_lower = message.lower()

    salutations = ["bonjour", "salut", "hello", "coucou", "bonsoir", "hey"]
    remerciements = ["merci", "merci beaucoup", "merci bien", "thanks", "thank you"]
    plaintes = ["problème", "j'ai besoin d'aide", "déçu", "pas content", "erreur", "bug", "lent", "problèmes", "impossible", "souci", "panne"]
    satisfaction = ["satisfait", "super", "très bien", "génial", "parfait", "content", "heureux", "top"]
    questions_frequentes = ["horaires", "tarifs", "réservation", "parking", "comment ça marche", "contact", "adresse", "support", "assistance"]

    if any(s in message_lower for s in salutations):
        return "👋 Bonjour ! Comment puis-je vous aider aujourd'hui avec Cam2Drive ?"
    elif any(r in message_lower for r in remerciements):
        return "🙏 Avec plaisir ! N'hésitez pas si vous avez d'autres questions."
    elif any(p in message_lower for p in plaintes):
        return "❌ Je suis désolé d'apprendre que vous rencontrez un problème. Pouvez-vous me donner plus de détails pour que je puisse vous aider au mieux ?"
    elif any(s in message_lower for s in satisfaction):
        return "✅ Nous sommes ravis que tout se passe bien ! Merci pour votre retour positif."
    elif any(q in message_lower for q in questions_frequentes):
        return "ℹ️ Pour vos questions sur les horaires, tarifs, réservations ou autres, je suis là pour vous aider. Que voulez-vous savoir précisément ?"
    else:
        return "❓ Merci pour votre message. Pouvez-vous préciser votre demande ou question ? Je ferai de mon mieux pour vous aider."

# ------------------ RÉPONSE AVEC GEMINI + FALLBACK ------------------
def generate_response(message):
    try:
        model = genai.GenerativeModel("gemini-1.5-pro")
        response = model.generate_content(message)
        return response.text
    except Exception as e:
        st.warning("⚠️ Gemini indisponible. Réponse générée localement.")
        return generate_response_local(message)

# ------------------ AFFICHAGE ------------------
session_key = st.session_state.current_session
if session_key not in st.session_state.sessions:
    st.session_state.sessions[session_key] = []

st.markdown('<div class="chat-container">', unsafe_allow_html=True)
for i, entry in enumerate(st.session_state.sessions[session_key]):
    if entry["role"] == "user":
        st.markdown(f'<div class="user-message">{entry["text"]}</div>', unsafe_allow_html=True)
    else:
        sentiment_icon = {
            "POSITIVE": "✅",
            "NEGATIVE": "❌",
            "NEUTRAL": "⚠️"
        }.get(entry["sentiment"], "ℹ️")

        st.markdown(f'''
            <div class="bot-message">
                <div class="sentiment-tag">{sentiment_icon} <b>Sentiment :</b> {entry["sentiment"]} ({entry["score"]:.2f})</div>
                <div>{entry["text"]}</div>
            </div>
        ''', unsafe_allow_html=True)

        if "audio" in entry:
            st.markdown(entry["audio"], unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("👍", key=f"like_{i}"):
                st.success("Merci pour votre retour positif !")
        with col2:
            if st.button("👎", key=f"dislike_{i}"):
                st.warning("Merci, nous améliorerons cette réponse.")

st.markdown('</div>', unsafe_allow_html=True)

# ------------------ SAISIE UTILISATEUR ------------------
user_input = st.chat_input("Votre message...")
if user_input:
    sentiment, score = analyser_et_enregistrer(user_input)
    bot_reply = generate_response(user_input)

    try:
        lang = detect(bot_reply)
        if lang not in ['fr', 'ar']:
            lang = 'fr'
        audio_html = synthese_vocale(bot_reply, lang)
    except:
        audio_html = None

    st.session_state.sessions[session_key].append({"role": "user", "text": user_input})
    st.session_state.sessions[session_key].append({
        "role": "bot", "text": bot_reply, "sentiment": sentiment, "score": score, "audio": audio_html
    })
    st.rerun()
