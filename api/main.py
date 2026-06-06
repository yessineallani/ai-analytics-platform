from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from sqlalchemy import create_engine, text

# ============================================
# CONFIGURATION
# ============================================
app = FastAPI(
    title="AI Analytics Platform API",
    description="API REST pour le Data Warehouse",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

engine = create_engine(
    "postgresql+psycopg://postgres:allani123@localhost:5432/ai_analytics_db"
)

# ============================================
# ROUTES
# ============================================

@app.get("/")
def home():
    return {
        "message": "AI Analytics Platform API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/stats")
def get_stats():
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT
                (SELECT COUNT(*) FROM dim_product)  AS total_produits,
                (SELECT COUNT(*) FROM dim_customer) AS total_clients,
                (SELECT COUNT(*) FROM fact_sales)   AS total_ventes,
                (SELECT SUM(amount) FROM fact_sales) AS chiffre_affaires
        """))
        row = result.fetchone()
    return {
        "total_produits":    row[0],
        "total_clients":     row[1],
        "total_ventes":      row[2],
        "chiffre_affaires":  float(row[3])
    }

@app.get("/top-produits")
def top_produits(limit: int = 5):
    with engine.connect() as conn:
        df = pd.read_sql(text("""
            SELECT
                p.nom,
                p.categorie,
                p.marque,
                SUM(f.quantite) AS total_quantite,
                SUM(f.amount)   AS chiffre_affaires
            FROM fact_sales f
            JOIN dim_product p ON p.id_product = f.product_id
            GROUP BY p.nom, p.categorie, p.marque
            ORDER BY chiffre_affaires DESC
            LIMIT :limit
        """), conn, params={"limit": limit})
    return df.to_dict(orient="records")

@app.get("/ventes-par-mois")
def ventes_par_mois():
    with engine.connect() as conn:
        df = pd.read_sql(text("""
            SELECT
                d.mois,
                d.annee,
                COUNT(f.sale_id)  AS nb_ventes,
                SUM(f.amount)     AS total_ventes
            FROM fact_sales f
            JOIN dim_date d ON d.id_date = f.date_id
            GROUP BY d.mois, d.annee
            ORDER BY d.annee, d.mois
        """), conn)
    return df.to_dict(orient="records")

@app.get("/ventes-par-categorie")
def ventes_par_categorie():
    with engine.connect() as conn:
        df = pd.read_sql(text("""
            SELECT
                p.categorie,
                COUNT(f.sale_id)        AS nb_ventes,
                SUM(f.quantite)         AS total_quantite,
                SUM(f.amount)           AS chiffre_affaires,
                ROUND(AVG(f.amount), 2) AS panier_moyen
            FROM fact_sales f
            JOIN dim_product p ON p.id_product = f.product_id
            GROUP BY p.categorie
            ORDER BY chiffre_affaires DESC
        """), conn)
    return df.to_dict(orient="records")

@app.get("/top-clients")
def top_clients(limit: int = 5):
    with engine.connect() as conn:
        df = pd.read_sql(text("""
            SELECT
                c.nom,
                c.ville,
                COUNT(f.sale_id) AS nb_achats,
                SUM(f.amount)    AS total_depense
            FROM fact_sales f
            JOIN dim_customer c ON c.id_customer = f.customer_id
            GROUP BY c.nom, c.ville
            ORDER BY total_depense DESC
            LIMIT :limit
        """), conn, params={"limit": limit})
    return df.to_dict(orient="records")

from api.llm_sql import ask, generate_sql, execute_sql, generate_explanation
from pydantic import BaseModel

class QuestionRequest(BaseModel):
    question: str

@app.post("/ask")
def ask_question(request: QuestionRequest):
    try:
        result = ask(request.question)
        return result
    except Exception as e:
        return {"error": str(e)}