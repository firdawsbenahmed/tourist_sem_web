import streamlit as st
import pandas as pd
import plotly.express as px
from rdflib import Graph, Namespace
import json

st.set_page_config(
    page_title="🌍 Knowledge Graph e-Tourisme",
    page_icon="🏨",
    layout="wide"
)

# Charger le graphe
@st.cache_resource
def load_kg():
    g = Graph()
    g.parse("kg_complet.ttl", format="turtle")
    return g

g = load_kg()
ET = Namespace("http://www.example.org/etourism#")

# Sidebar
st.sidebar.title("🔧 Navigation")
page = st.sidebar.radio(
    "Choisir une section :",
    ["🏠 Accueil", "🗺️ Carte Interactive", "🏨 Hébergements", "🗼 Sites Touristiques", 
     "🍽️ Restaurants", "📊 Statistiques", "🔍 Requêtes SPARQL"]
)

# Page Accueil
if page == "🏠 Accueil":
    st.title("🌍 Knowledge Graph e-Tourisme Sémantique")
    st.markdown("""
    ### Un site web sémantique basé sur RDF/OWL/SPARQL
    
    Ce projet démontre l'utilisation des **Knowledge Graphs** et du **Web Sémantique**
    dans le domaine du e-tourisme.
    
    **Données disponibles :**
    - 🇫🇷 **7 pays** (France, Espagne, Italie, etc.)
    - 🏙️ **9 villes** (Paris, Londres, Tokyo, etc.)
    - 🗼 **9 sites touristiques** (Tour Eiffel, Louvre, Colisée, etc.)
    - 🏨 **9 hôtels** avec prix et évaluations
    - 🍽️ **5 restaurants** par spécialités culinaires
    
    **Technologies utilisées :**
    - RDF (Resource Description Framework)
    - OWL (Web Ontology Language) 
    - SPARQL (Query Language)
    - Turtle (.ttl) pour la sérialisation
    """)
    
    # Afficher quelques stats
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Triplets RDF", len(g))
    with col2:
        st.metric("Pays", 7)
    with col3:
        st.metric("Villes", 9)
    with col4:
        st.metric("Sites touristiques", 9)

# Page Carte Interactive
elif page == "🗺️ Carte Interactive":
    st.title("🗺️ Carte Interactive des Lieux Touristiques")
    
    # Requête pour les lieux avec coordonnées
    query = """
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?name ?type ?lat ?lon ?cityName WHERE {
        ?place a ?type ;
               et:name ?name ;
               et:latitude ?lat ;
               et:longitude ?lon ;
               et:locatedIn ?city .
        ?city et:name ?cityName .
        FILTER(?type IN (et:Hotel, et:TouristicSite, et:Restaurant))
    }
    """
    
    results = []
    for row in g.query(query):
        type_str = str(row.type).split("#")[-1]
        results.append({
            "name": str(row.name),
            "type": type_str,
            "lat": float(row.lat),
            "lon": float(row.lon),
            "city": str(row.cityName)
        })
    
    if results:
        df = pd.DataFrame(results)
        
        # Carte Plotly
        fig = px.scatter_mapbox(
            df,
            lat="lat",
            lon="lon",
            hover_name="name",
            hover_data=["type", "city"],
            color="type",
            zoom=3,
            height=600,
            title="Carte des lieux touristiques"
        )
        fig.update_layout(mapbox_style="open-street-map")
        st.plotly_chart(fig, use_container_width=True)
        
        # Tableau des données
        st.subheader("📋 Données détaillées")
        st.dataframe(df)

# Page Hébergements
elif page == "🏨 Hébergements":
    st.title("🏨 Recherche d'Hébergements")
    
    col1, col2 = st.columns(2)
    with col1:
        min_price = st.slider("Prix minimum (€)", 0, 500, 0)
    with col2:
        max_price = st.slider("Prix maximum (€)", 0, 500, 500)
    
    min_rating = st.slider("Rating minimum", 0.0, 5.0, 3.0, 0.1)
    
    query = f"""
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?hotel ?name ?price ?rating ?cityName ?capacity WHERE {{
        ?hotel a et:Hotel ;
               et:name ?name ;
               et:pricePerNight ?price ;
               et:rating ?rating ;
               et:capacity ?capacity ;
               et:locatedIn ?city .
        ?city et:name ?cityName .
        FILTER(?price >= {min_price} && ?price <= {max_price} && ?rating >= {min_rating})
    }}
    ORDER BY ?price
    """
    
    results = []
    for row in g.query(query):
        results.append({
            "Hôtel": str(row.name),
            "Ville": str(row.cityName),
            "Prix/nuit (€)": float(row.price),
            "Rating": float(row.rating),
            "Capacité": int(row.capacity)
        })
    
    if results:
        df = pd.DataFrame(results)
        
        # Graphique des prix par ville
        fig = px.bar(df, x="Ville", y="Prix/nuit (€)", color="Rating",
                    hover_data=["Hôtel"],
                    title="Prix des hôtels par ville")
        st.plotly_chart(fig, use_container_width=True)
        
        # Tableau des résultats
        st.dataframe(df.sort_values("Prix/nuit (€)"))
    else:
        st.warning("Aucun hôtel trouvé avec ces critères.")

# Page Sites Touristiques
elif page == "🗼 Sites Touristiques":
    st.title("🗼 Sites Touristiques")
    
    query = """
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?site ?name ?type ?fee ?hours ?rating ?cityName WHERE {
        ?site a ?type ;
              et:name ?name ;
              et:entranceFee ?fee ;
              et:openingHours ?hours ;
              et:rating ?rating ;
              et:locatedIn ?city .
        ?city et:name ?cityName .
        FILTER(?type IN (et:Monument, et:Museum, et:TouristicSite))
    }
    ORDER BY DESC(?rating)
    """
    
    results = []
    for row in g.query(query):
        type_str = str(row.type).split("#")[-1]
        results.append({
            "Site": str(row.name),
            "Type": type_str,
            "Ville": str(row.cityName),
            "Prix entrée (€)": float(row.fee),
            "Horaires": str(row.hours),
            "Rating": float(row.rating)
        })
    
    if results:
        df = pd.DataFrame(results)
        
        # Graphique
        fig = px.scatter(df, x="Prix entrée (€)", y="Rating", 
                        color="Type", size="Prix entrée (€)",
                        hover_name="Site", hover_data=["Ville"],
                        title="Sites touristiques par prix et rating")
        st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(df)

# Page Restaurants
elif page == "🍽️ Restaurants":
    st.title("🍽️ Restaurants par Spécialité")
    
    query = """
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?resto ?name ?cuisine ?rating ?cityName WHERE {
        ?resto a et:Restaurant ;
               et:name ?name ;
               et:cuisineType ?cuisine ;
               et:rating ?rating ;
               et:locatedIn ?city .
        ?city et:name ?cityName .
    }
    ORDER BY DESC(?rating)
    """
    
    results = []
    for row in g.query(query):
        results.append({
            "Restaurant": str(row.name),
            "Cuisine": str(row.cuisine),
            "Ville": str(row.cityName),
            "Rating": float(row.rating)
        })
    
    if results:
        df = pd.DataFrame(results)
        
        # Graphique
        fig = px.sunburst(df, path=['Cuisine', 'Ville', 'Restaurant'], 
                         values=[1]*len(df),
                         title="Répartition des restaurants par cuisine")
        st.plotly_chart(fig, use_container_width=True)
        
        st.dataframe(df)

# Page Statistiques
elif page == "📊 Statistiques":
    st.title("📊 Statistiques du Knowledge Graph")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Distribution par type")
        query_types = """
        PREFIX et: <http://www.example.org/etourism#>
        SELECT ?type (COUNT(?place) as ?count) WHERE {
            ?place a ?type .
            FILTER(STRSTARTS(STR(?type), "http://www.example.org/etourism#"))
        }
        GROUP BY ?type
        """
        
        type_data = []
        for row in g.query(query_types):
            type_name = str(row.type).split("#")[-1]
            type_data.append({
                "Type": type_name,
                "Count": int(row["count"])

            })
        
        if type_data:
            df_types = pd.DataFrame(type_data)
            fig = px.pie(df_types, values='Count', names='Type',
                        title="Distribution des types d'entités")
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Prix moyens par ville")
        query_prices = """
        PREFIX et: <http://www.example.org/etourism#>
        SELECT ?cityName (AVG(?price) as ?avgPrice) WHERE {
            ?hotel a et:Hotel ;
                   et:pricePerNight ?price ;
                   et:locatedIn ?city .
            ?city et:name ?cityName .
        }
        GROUP BY ?cityName
        ORDER BY DESC(?avgPrice)
        """
        
        price_data = []
        for row in g.query(query_prices):
            price_data.append({
                "Ville": str(row.cityName),
                "Prix moyen (€)": float(row.avgPrice)
            })
        
        if price_data:
            df_prices = pd.DataFrame(price_data)
            fig = px.bar(df_prices, x='Ville', y='Prix moyen (€)',
                        title="Prix moyen des hôtels par ville")
            st.plotly_chart(fig, use_container_width=True)
    
    # Tableau de bord des requêtes SPARQL fréquentes
    st.subheader("🔍 Exemples de requêtes SPARQL")
    
    example_queries = {
        "Hôtels à Paris": """
        SELECT ?hotel ?name ?price WHERE {
            ?hotel a et:Hotel ;
                   et:name ?name ;
                   et:pricePerNight ?price ;
                   et:locatedIn ?city .
            ?city et:name "Paris" .
        }
        """,
        "Sites gratuits": """
        SELECT ?site ?name ?cityName WHERE {
            ?site a ?type ;
                  et:name ?name ;
                  et:entranceFee 0 ;
                  et:locatedIn ?city .
            ?city et:name ?cityName .
        }
        """,
        "Restaurants italiens": """
        SELECT ?resto ?name ?cityName WHERE {
            ?resto a et:Restaurant ;
                   et:name ?name ;
                   et:cuisineType "Italienne" ;
                   et:locatedIn ?city .
            ?city et:name ?cityName .
        }
        """
    }
    
    for title, query in example_queries.items():
        with st.expander(f"📋 {title}"):
            st.code(query, language="sparql")

# Page Requêtes SPARQL
elif page == "🔍 Requêtes SPARQL":
    st.title("🔍 Console SPARQL Interactive")
    
    st.markdown("""
    Exécutez vos propres requêtes SPARQL sur le Knowledge Graph.
    Utilisez le préfixe `et:` pour `http://www.example.org/etourism#`
    """)
    
    # Zone de texte pour la requête
    default_query = """PREFIX et: <http://www.example.org/etourism#>
SELECT ?place ?name ?type ?cityName WHERE {
    ?place a ?type ;
           et:name ?name ;
           et:locatedIn ?city .
    ?city et:name ?cityName .
    FILTER(STRSTARTS(STR(?type), "http://www.example.org/etourism#"))
}
LIMIT 20"""
    
    query_text = st.text_area("Entrez votre requête SPARQL :", 
                             value=default_query, height=200)
    
    if st.button("Exécuter la requête", type="primary"):
        try:
            results = []
            for row in g.query(query_text):
                # Convertir la ligne en dictionnaire
                row_dict = {}
                for var in row.labels:
                    value = row[var]
                    if value:
                        row_dict[var] = str(value)
                    else:
                        row_dict[var] = ""
                results.append(row_dict)
            
            if results:
                st.success(f"✅ {len(results)} résultats trouvés")
                
                # Convertir en DataFrame
                df = pd.DataFrame(results)
                
                # Afficher en tableau
                st.dataframe(df, use_container_width=True)
                
                # Option d'export
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Télécharger en CSV",
                    data=csv,
                    file_name="sparql_results.csv",
                    mime="text/csv"
                )
            else:
                st.info("ℹ️ Aucun résultat trouvé pour cette requête.")
                
        except Exception as e:
            st.error(f"❌ Erreur dans la requête SPARQL : {str(e)}")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("""
**📚 Technologies :**
- RDFLib
- Streamlit
- Plotly
- SPARQL 1.1

**🔗 Données :**
- Format RDF/Turtle
- Ontologie OWL personnalisée
- Données sémantiques liées
""")

if st.sidebar.button("🔄 Rafraîchir les données"):
    st.cache_resource.clear()
    st.rerun()