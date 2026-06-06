import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
from groq import Groq
from dotenv import load_dotenv
import os
load_dotenv()
# ============================================
# CONFIGURATION
# ============================================
st.set_page_config(
    page_title="AI Analytics Platform",
    page_icon="📊",
    layout="wide"
)

engine = create_engine(
    "postgresql+psycopg://postgres:allani123@localhost:5432/ai_analytics_db"
)

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# ============================================
# FONCTIONS
# ============================================
def load_data(query):
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn)

def generate_sql(question):
    schema = """
    Tu es expert SQL PostgreSQL. Schéma du Data Warehouse :
    - fact_sales (sale_id, product_id, customer_id, date_id, quantite, amount)
    - dim_product (id_product, nom, categorie, marque, prix_unitaire)
    - dim_customer (id_customer, nom, ville, pays)
    - dim_date (id_date, jour, mois, annee, trimestre)
    Génère UNIQUEMENT la requête SQL, sans explication ni markdown.
    """
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": schema},
            {"role": "user", "content": f"SQL pour : {question}"}
        ],
        temperature=0.1,
        max_tokens=500
    )
    sql = response.choices[0].message.content.strip()
    return sql.replace("```sql", "").replace("```", "").strip()

def explain_results(question, df):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "Tu es analyste de données. Explique les résultats en français en 2-3 phrases professionnelles."
            },
            {
                "role": "user",
                "content": f"Question: {question}\nRésultats:\n{df.to_string(index=False)}"
            }
        ],
        temperature=0.7,
        max_tokens=300
    )
    return response.choices[0].message.content.strip()

# ============================================
# SIDEBAR
# ============================================
st.sidebar.image("https://img.icons8.com/color/96/analytics.png", width=80)
st.sidebar.title("AI Analytics Platform")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigation",
    ["📊 Dashboard", "🤖 Chat avec l'IA", "📈 Analyses"]
)

# ============================================
# PAGE 1 : DASHBOARD
# ============================================
if page == "📊 Dashboard":
    st.title("📊 Dashboard — Data Warehouse")

    # KPIs
    stats = load_data("""
        SELECT
            (SELECT COUNT(*) FROM dim_product)   AS produits,
            (SELECT COUNT(*) FROM dim_customer)  AS clients,
            (SELECT COUNT(*) FROM fact_sales)    AS ventes,
            (SELECT SUM(amount) FROM fact_sales) AS ca
    """).iloc[0]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Produits",          f"{int(stats['produits'])}")
    col2.metric("Clients",           f"{int(stats['clients'])}")
    col3.metric("Ventes",            f"{int(stats['ventes'])}")
    col4.metric("Chiffre d'affaires",f"{float(stats['ca']):,.0f} DT")

    st.markdown("---")
    col1, col2 = st.columns(2)

    # Graphique 1 — Ventes par catégorie
    with col1:
        st.subheader("Ventes par catégorie")
        df_cat = load_data("""
            SELECT p.categorie, SUM(f.amount) AS ca
            FROM fact_sales f
            JOIN dim_product p ON p.id_product = f.product_id
            GROUP BY p.categorie ORDER BY ca DESC
        """)
        fig = px.bar(
            df_cat, x="categorie", y="ca",
            color="ca", color_continuous_scale="blues",
            labels={"ca": "Chiffre d'affaires", "categorie": "Catégorie"}
        )
        st.plotly_chart(fig, use_container_width=True)

    # Graphique 2 — Top 5 produits
    with col2:
        st.subheader("Top 5 produits")
        df_top = load_data("""
            SELECT p.nom, SUM(f.amount) AS ca
            FROM fact_sales f
            JOIN dim_product p ON p.id_product = f.product_id
            GROUP BY p.nom ORDER BY ca DESC LIMIT 5
        """)
        fig2 = px.pie(
            df_top, names="nom", values="ca",
            color_discrete_sequence=px.colors.sequential.Blues_r
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Graphique 3 — Ventes par mois
    st.subheader("Evolution des ventes par mois")
    df_mois = load_data("""
        SELECT d.mois, SUM(f.amount) AS ca
        FROM fact_sales f
        JOIN dim_date d ON d.id_date = f.date_id
        GROUP BY d.mois ORDER BY d.mois
    """)
    df_mois['mois'] = df_mois['mois'].map({
        1:'Jan', 2:'Fév', 3:'Mar', 4:'Avr',
        5:'Mai', 6:'Jun', 7:'Jul', 8:'Aoû',
        9:'Sep', 10:'Oct', 11:'Nov', 12:'Déc'
    })
    fig3 = px.line(
        df_mois, x="mois", y="ca",
        markers=True,
        labels={"ca": "Chiffre d'affaires", "mois": "Mois"}
    )
    st.plotly_chart(fig3, use_container_width=True)

# ============================================
# PAGE 2 : CHAT AVEC L'IA
# ============================================
elif page == "🤖 Chat avec l'IA":
    st.title("🤖 Chat avec ton Data Warehouse")
    st.markdown("Pose une question en **français** — l'IA génère le SQL et analyse les résultats.")

    exemples = [
        "Quels sont les 5 produits les plus vendus ?",
        "Quel est le chiffre d'affaires par catégorie ?",
        "Quels sont les meilleurs clients ?",
        "Quelles ventes ont été faites en janvier ?",
        "Quel est le chiffre d'affaires par trimestre ?"
    ]

    st.markdown("**Exemples de questions :**")
    cols = st.columns(len(exemples))
    question_selectee = ""
    for i, ex in enumerate(exemples):
        if cols[i].button(ex[:30] + "...", key=f"ex_{i}"):
            question_selectee = ex

    question = st.text_input(
        "Ta question :",
        value=question_selectee,
        placeholder="Ex: Quels sont les meilleurs produits ce mois-ci ?"
    )

    if st.button("🚀 Analyser", type="primary") and question:
        with st.spinner("L'IA analyse ta question..."):
            try:
                sql = generate_sql(question)
                with engine.connect() as conn:
                    df = pd.read_sql(text(sql), conn)
                explanation = explain_results(question, df)

                st.success("Analyse terminée !")

                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**SQL généré par l'IA :**")
                    st.code(sql, language="sql")
                with col2:
                    st.markdown("**Analyse :**")
                    st.info(explanation)

                st.markdown("**Résultats :**")
                st.dataframe(df, use_container_width=True)

                if len(df) > 1 and df.select_dtypes(include='number').shape[1] > 0:
                    num_col = df.select_dtypes(include='number').columns[0]
                    cat_col = df.select_dtypes(exclude='number').columns[0] if df.select_dtypes(exclude='number').shape[1] > 0 else None
                    if cat_col:
                        fig = px.bar(df, x=cat_col, y=num_col, color=num_col, color_continuous_scale="blues")
                        st.plotly_chart(fig, use_container_width=True)

            except Exception as e:
                st.error(f"Erreur : {e}")

# ============================================
# PAGE 3 : ANALYSES
# ============================================
elif page == "📈 Analyses":
    st.title("📈 Analyses détaillées")

    tab1, tab2, tab3 = st.tabs(["Produits", "Clients", "Temporel"])

    with tab1:
        st.subheader("Performance des produits")
        df = load_data("""
            SELECT p.nom, p.categorie, p.marque,
                   SUM(f.quantite) AS quantite,
                   SUM(f.amount)   AS ca
            FROM fact_sales f
            JOIN dim_product p ON p.id_product = f.product_id
            GROUP BY p.nom, p.categorie, p.marque
            ORDER BY ca DESC
        """)
        st.dataframe(df, use_container_width=True)
        fig = px.scatter(df, x="quantite", y="ca", text="nom",
                        color="categorie", size="ca",
                        labels={"quantite": "Quantité", "ca": "CA"})
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        st.subheader("Performance des clients")
        df = load_data("""
            SELECT c.nom, c.ville,
                   COUNT(f.sale_id) AS achats,
                   SUM(f.amount)    AS total
            FROM fact_sales f
            JOIN dim_customer c ON c.id_customer = f.customer_id
            GROUP BY c.nom, c.ville ORDER BY total DESC
        """)
        st.dataframe(df, use_container_width=True)
        fig = px.bar(df, x="nom", y="total", color="ville",
                    labels={"total": "Total dépensé", "nom": "Client"})
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.subheader("Analyse temporelle")
        df = load_data("""
            SELECT d.mois, d.trimestre,
                   COUNT(f.sale_id) AS ventes,
                   SUM(f.amount)    AS ca
            FROM fact_sales f
            JOIN dim_date d ON d.id_date = f.date_id
            GROUP BY d.mois, d.trimestre ORDER BY d.mois
        """)
        fig = px.bar(df, x="mois", y="ca", color="trimestre",
                    labels={"ca": "Chiffre d'affaires", "mois": "Mois"})
        st.plotly_chart(fig, use_container_width=True)