import os
from groq import Groq
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

# ============================================
# CONFIGURATION
# ============================================
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

engine = create_engine(
    "postgresql+psycopg://postgres:allani123@localhost:5432/ai_analytics_db"
)

# ============================================
# SCHEMA DU DATA WAREHOUSE
# ============================================
DB_SCHEMA = """
Tu es un expert SQL PostgreSQL. 
Voici le schéma du Data Warehouse :

TABLE dim_product:
- id_product (INT) : identifiant produit
- nom (VARCHAR) : nom du produit
- categorie (VARCHAR) : Smartphone, Laptop, TV, Gaming, Tablette, Montre, Accessoire, Stockage, Appareil Photo
- marque (VARCHAR) : Apple, Samsung, Dell, Sony, etc.
- prix_unitaire (DECIMAL) : prix unitaire

TABLE dim_customer:
- id_customer (INT) : identifiant client
- nom (VARCHAR) : nom du client
- ville (VARCHAR) : Tunis, Sfax, Sousse, etc.
- pays (VARCHAR) : Tunisie

TABLE dim_date:
- id_date (INT) : identifiant date
- jour (INT) : jour du mois
- mois (INT) : mois (1=Janvier, 2=Février, etc.)
- annee (INT) : année (2025)
- trimestre (INT) : trimestre (1, 2, 3, 4)

TABLE fact_sales:
- sale_id (INT) : identifiant vente
- product_id (INT) : clé étrangère vers dim_product
- customer_id (INT) : clé étrangère vers dim_customer
- date_id (INT) : clé étrangère vers dim_date
- quantite (INT) : quantité vendue
- amount (DECIMAL) : montant total en DT

RÈGLES IMPORTANTES :
- Génère UNIQUEMENT la requête SQL, rien d'autre
- Pas d'explication, pas de commentaires
- Pas de balises markdown comme ```sql
- Utilise toujours des alias clairs
- Pour les jointures utilise toujours les clés étrangères correctes
"""

# ============================================
# GÉNÉRER SQL DEPUIS QUESTION NATURELLE
# ============================================
def generate_sql(question: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": DB_SCHEMA},
            {"role": "user",   "content": f"Génère le SQL pour : {question}"}
        ],
        temperature=0.1,
        max_tokens=500
    )
    sql = response.choices[0].message.content.strip()
    sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql

# ============================================
# EXÉCUTER LA REQUÊTE SQL
# ============================================
def execute_sql(sql: str) -> pd.DataFrame:
    with engine.connect() as conn:
        df = pd.read_sql(text(sql), conn)
    return df

# ============================================
# GÉNÉRER EXPLICATION EN FRANÇAIS
# ============================================
def generate_explanation(question: str, df: pd.DataFrame) -> str:
    data_str = df.to_string(index=False)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "Tu es un analyste de données expert. Explique les résultats en français de manière claire et professionnelle en 2-3 phrases."
            },
            {
                "role": "user",
                "content": f"Question : {question}\n\nRésultats :\n{data_str}\n\nDonne une analyse claire."
            }
        ],
        temperature=0.7,
        max_tokens=300
    )
    return response.choices[0].message.content.strip()

# ============================================
# PIPELINE COMPLET : QUESTION → RÉSULTAT
# ============================================
def ask(question: str) -> dict:
    print(f"\n❓ Question : {question}")
    
    sql = generate_sql(question)
    print(f"\n🔧 SQL généré :\n{sql}")
    
    df = execute_sql(sql)
    print(f"\n📊 Résultats ({len(df)} lignes) :")
    print(df.to_string(index=False))
    
    explanation = generate_explanation(question, df)
    print(f"\n💡 Analyse :\n{explanation}")
    
    return {
        "question":    question,
        "sql":         sql,
        "resultats":   df.to_dict(orient="records"),
        "explication": explanation
    }

# ============================================
# TEST
# ============================================
if __name__ == "__main__":
    questions = [
        "Quels sont les 5 produits les plus vendus ?",
        "Quel est le chiffre d'affaires par catégorie ?",
        "Quels sont les meilleurs clients ?"
    ]
    
    for q in questions:
        print("\n" + "="*60)
        ask(q)