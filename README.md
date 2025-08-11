# Chatbot Cam2Drive 🚗🧠  
Ce projet est un chatbot avec détection de sentiment client (satisfait / insatisfait) via NLP.  
## Fonctionnalités  
- Analyse de sentiment en français et anglais 
- Log automatique des messages négatifs/très négatifs 
- Interface utilisateur simple (app.py)
- Dashboard admin pour voir et traiter les messages négatifs (admin_dashboard.py) 
- Alerte visuelle en cas de message très négatif

## Installation  
1. Installe les dépendances :  
```bash
pip install -r requirements.txt
```
2. Lance le chatbot utilisateur :   
```bash
streamlit run app.py
```
3. Lance le dashboard admin : 
```bash
streamlit run admin_dashboard.py
```
