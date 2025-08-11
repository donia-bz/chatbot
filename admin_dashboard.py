import streamlit as st
import pandas as pd
import os
from io import BytesIO

st.set_page_config(page_title="Dashboard Admin", layout="wide")
st.markdown("""
    <style>
        body {
            font-family: 'Segoe UI', sans-serif;
        }

        .main {
            background-color: #f8f9fa;
            padding: 20px;
        }

        h1, h2, h3 {
            color: #2c3e50;
        }

        .stDataFrame {
            background-color: white;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
            padding: 10px;
        }

        .stButton>button {
            background-color: #2ecc71;
            color: white;
            border: none;
            border-radius: 20px;
            padding: 8px 20px;
            font-weight: bold;
            margin-top: 10px;
        }

        .stButton>button:hover {
            background-color: #27ae60;
        }

        .stDownloadButton>button {
            background-color: #3498db;
            color: white;
            border-radius: 20px;
            padding: 8px 20px;
            font-weight: bold;
        }

        .stDownloadButton>button:hover {
            background-color: #2980b9;
        }

        .stExpander {
            background-color: #f1f3f5;
            border-radius: 10px;
            margin-bottom: 10px;
        }

        .stAlert {
            padding: 10px;
            border-radius: 10px;
        }

    </style>
""", unsafe_allow_html=True)

st.title("📊 Dashboard Admin - Cam2Drive")

LOG_FILE = "data/logs.csv"

def load_data():
    return pd.read_csv(LOG_FILE, names=["timestamp", "message", "sentiment", "score"])

def save_data(df):
    df.to_csv(LOG_FILE, header=False, index=False)

def calculate_metrics(df):
    total = len(df)
    if total == 0:
        return 0, 0, 0
    
    pos_count = len(df[df['sentiment'] == 'POSITIVE'])
    neg_count = len(df[df['sentiment'] == 'NEGATIVE'])
    
    pos_percent = (pos_count / total) * 100
    neg_percent = (neg_count / total) * 100
    
    return pos_percent, neg_percent, total

def display_sentiment_chart(df):
    sentiment_counts = df['sentiment'].value_counts()
    st.bar_chart(sentiment_counts)

def process_negative_messages(df):
    neg_df = df[df['sentiment'] == 'NEGATIVE'].copy()
    
    if len(neg_df) == 0:
        st.info("✅ Aucun message négatif à traiter.")
        return df
    
    for idx, row in neg_df.iterrows():
        with st.expander(f"🕒 {row['timestamp']} - 💬 {row['message']}"):
            st.write(f"🔍 Score : {row['score']}")
            if st.button("✅ Marquer comme traité", key=idx):
                df = df.drop(index=idx)
                save_data(df)
                st.success("Message traité et supprimé ✅")
                st.rerun()
    
    csv = neg_df[["timestamp", "message", "score"]].to_csv(index=False).encode('utf-8')
    st.download_button("📤 Télécharger tous les messages négatifs", data=csv, file_name='messages_negatifs.csv', mime='text/csv')

    # Export Excel des messages négatifs
    if not neg_df.empty:
        excel_buffer = BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
            neg_df[["timestamp", "message", "score"]].to_excel(writer, index=False, sheet_name='messages_negatifs')
        excel_buffer.seek(0)
        st.download_button(
            label="📥 Exporter les messages négatifs en Excel",
            data=excel_buffer,
            file_name='messages_negatifs.xlsx',
            mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    
    return df

if os.path.exists(LOG_FILE):
    df = load_data()

    st.subheader("📁 Historique des messages")
    st.dataframe(df[::-1], use_container_width=True)

    # Export Excel de l'historique complet
    full_excel_buffer = BytesIO()
    with pd.ExcelWriter(full_excel_buffer, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='historique')
    full_excel_buffer.seek(0)
    st.download_button(
        label="📥 Télécharger l'historique en Excel",
        data=full_excel_buffer,
        file_name='historique_logs.xlsx',
        mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    pos_percent, neg_percent, total = calculate_metrics(df)

    st.subheader("📈 Bilan de satisfaction")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.success(f"✅ **Messages Positifs : {pos_percent:.2f}%**")
    with col2:
        st.error(f"❌ **Messages Négatifs : {neg_percent:.2f}%**")
    with col3:
        st.info(f"📊 **Total : {total} messages**")

    if neg_percent > pos_percent:
        st.error("🚨 Attention : Le pourcentage de messages négatifs est supérieur aux positifs.")

    st.subheader("📊 Répartition des sentiments")
    display_sentiment_chart(df)

    st.subheader("🛠️ Traitement des messages négatifs")
    df = process_negative_messages(df)

else:
    st.warning("⚠️ Aucun fichier `logs.csv` trouvé.")
