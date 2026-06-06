# 🤖 AI Analytics Platform

> Plateforme d'analyse de données alimentée par l'IA — 
> posez des questions en français, obtenez des insights instantanément.

## 🏗️ Architecture

CSV/API → ETL Pipeline → Data Warehouse → FastAPI → LLM → Dashboard

## ✨ Fonctionnalités

- 📊 **Data Warehouse** — Schéma en étoile PostgreSQL
- ⚙️ **Pipeline ETL** — Automatisation avec Python & Pandas  
- 🔌 **API REST** — 6 endpoints avec FastAPI
- 🤖 **Text-to-SQL** — Questions en français → SQL automatique via Llama 3
- 📈 **Dashboard** — Visualisations interactives avec Streamlit & Plotly

## 🛠️ Stack Technique

| Couche | Technologies |
|--------|-------------|
| Base de données | PostgreSQL |
| ETL | Python, Pandas, SQLAlchemy |
| API | FastAPI, Uvicorn |
| IA | Groq API, Llama 3.3-70b |
| Dashboard | Streamlit, Plotly |

## 🚀 Installation

```bash
# Cloner le projet
git clone https://github.com/yessineallani/ai-analytics-platform.git
cd ai-analytics-platform

# Installer les dépendances
pip install pandas sqlalchemy psycopg fastapi uvicorn streamlit plotly groq python-dotenv faker

# Configurer les variables d'environnement
cp .env.example .env
# Remplir GROQ_API_KEY dans .env

# Lancer le pipeline ETL
python etl/etl_pipeline.py

# Lancer l'API
uvicorn api.main:app --reload --port 8000

# Lancer le Dashboard
streamlit run dashboard/app.py
```

## 📊 Démonstration

### Dashboard Principal
- KPIs en temps réel
- Ventes par catégorie
- Top 5 produits
- Evolution mensuelle

### Chat avec l'IA
Exemples de questions :
- *"Quels sont les 5 produits les plus vendus ?"*
- *"Quel est le chiffre d'affaires par catégorie ?"*
- *"Quels sont les meilleurs clients ?"*

## 👨‍💻 Auteur

**Yessine Allani** — Étudiant en Data Engineering
- LinkedIn : [yessineallani](https://www.linkedin.com/in/mohamed-yessine-allani-5aba222ab)
- GitHub : [yessineallani](https://github.com/yessineallani)
