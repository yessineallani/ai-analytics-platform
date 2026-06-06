import pandas as pd
import psycopg
import random
from sqlalchemy import create_engine, text

# ============================================
# CONNEXION
# ============================================
CONN_PARAMS = {
    "host": "localhost",
    "port": 5433,
    "dbname": "ai_analytics_db",
    "user": "postgres",
    "password": "allani123"
}

def get_engine():
    return create_engine(
        "postgresql+psycopg://postgres:allani123@localhost:5432/ai_analytics_db"
    )

engine = get_engine()
print("✅ Connexion au Data Warehouse réussie !")

# ============================================
# EXTRACT
# ============================================
def extract():
    print("\n📥 EXTRACT — Lecture des données...")
    with engine.connect() as conn:
        products  = pd.read_sql(text("SELECT * FROM dim_product"),  conn)
        customers = pd.read_sql(text("SELECT * FROM dim_customer"), conn)
        dates     = pd.read_sql(text("SELECT * FROM dim_date"),     conn)
        sales     = pd.read_sql(text("SELECT * FROM fact_sales"),   conn)

    print(f"   Produits  : {len(products)} lignes")
    print(f"   Clients   : {len(customers)} lignes")
    print(f"   Dates     : {len(dates)} lignes")
    print(f"   Ventes    : {len(sales)} lignes")
    return products, customers, dates, sales

# ============================================
# TRANSFORM
# ============================================
def transform(products, customers, dates):
    print("\n⚙️  TRANSFORM — Génération de nouvelles ventes...")
    new_sales = []
    for _ in range(50):
        product  = products.sample(1).iloc[0]
        customer = customers.sample(1).iloc[0]
        date     = dates.sample(1).iloc[0]
        quantite = random.randint(1, 5)
        amount   = round(float(product['prix_unitaire']) * quantite, 2)

        new_sales.append({
            'product_id':  int(product['id_product']),
            'customer_id': int(customer['id_customer']),
            'date_id':     int(date['id_date']),
            'quantite':    quantite,
            'amount':      amount
        })

    df = pd.DataFrame(new_sales)
    print(f"   {len(df)} nouvelles ventes générées ✅")
    print(f"   Chiffre d'affaires : {df['amount'].sum():,.2f} DT")
    return df

# ============================================
# LOAD
# ============================================
def load(df):
    print("\n📤 LOAD — Chargement dans le Data Warehouse...")
    with engine.connect() as conn:
        df.to_sql('fact_sales', conn, if_exists='append', index=False)
        conn.commit()
    print(f"   {len(df)} lignes insérées ✅")

# ============================================
# RAPPORT
# ============================================
def rapport():
    print("\n📊 RAPPORT FINAL")
    query = text("""
        SELECT 
            p.categorie,
            SUM(f.amount)    AS chiffre_affaires,
            COUNT(f.sale_id) AS nb_ventes
        FROM fact_sales f
        JOIN dim_product p ON p.id_product = f.product_id
        GROUP BY p.categorie
        ORDER BY chiffre_affaires DESC
    """)
    with engine.connect() as conn:
        df = pd.read_sql(query, conn)
    print(df.to_string(index=False))

# ============================================
# PIPELINE PRINCIPAL
# ============================================
if __name__ == "__main__":
    print("=" * 50)
    print("   AI Analytics Platform — Pipeline ETL")
    print("=" * 50)

    products, customers, dates, sales = extract()
    new_sales = transform(products, customers, dates)
    load(new_sales)
    rapport()

    print("\n✅ Pipeline ETL terminé avec succès !")