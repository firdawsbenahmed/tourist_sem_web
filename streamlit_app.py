import streamlit as st
import pandas as pd
from rdflib import Graph, Namespace

st.set_page_config(
    page_title="🏨 e-Tourisme KG",
    page_icon="🌍",
    layout="wide"
)

# Charger le graphe
@st.cache_resource
def load_kg():
    g = Graph()
    try:
        g.parse("kg_complet.ttl", format="turtle")
        st.sidebar.success("✅ KG chargé")
    except Exception as e:
        st.sidebar.warning(f"⚠️ Erreur: {str(e)[:50]}...")
    return g

g = load_kg()
ET = Namespace("http://www.example.org/etourism#")

# Navigation
st.sidebar.title("🌍 Navigation")
page = st.sidebar.radio(
    "Choisir une page :",
    ["🏠 Accueil", "🗺️ Pays & Villes", "🏨 Hôtels & Prix", "🔍 SPARQL"]
)

# Page 1: Accueil
if page == "🏠 Accueil":
    st.title("🏨 Knowledge Graph e-Tourisme")
    
    st.markdown("""
    ### Site web sémantique basé sur RDF/SPARQL
    
    **Données disponibles :**
    - 🌍 **Pays** avec leurs informations
    - 🏙️ **Villes** avec localisation
    - 🏨 **Hôtels** avec prix et détails
    - 💰 **Prix** par nuit pour chaque hôtel
    
    **Technologies utilisées :**
    - RDF (Resource Description Framework)
    - OWL (Web Ontology Language)
    - SPARQL (Query Language)
    - Streamlit pour l'interface
    """)
    
    # Statistiques rapides
    if len(g) > 0:
        st.info(f"📊 **{len(g)}** triplets RDF chargés")

# Page 2: Pays & Villes
elif page == "🗺️ Pays & Villes":
    st.title("🗺️ Pays et Villes")
    
    # Afficher les pays
    st.subheader("🌍 Liste des pays")
    
    # REQUÊTE CORRIGÉE - pas de virgule à la fin
    query_countries = """
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?country ?name WHERE {
        ?country a et:Country .
        ?country et:name ?name .
    }
    ORDER BY ?name
    """
    
    try:
        countries = []
        for row in g.query(query_countries):
            countries.append({
                "Pays": str(row.name),
                "URI": str(row.country).split("#")[-1]
            })
        
        if countries:
            df_countries = pd.DataFrame(countries)
            st.dataframe(df_countries[["Pays"]], use_container_width=True)
        else:
            st.warning("Aucun pays trouvé dans le KG")
    except Exception as e:
        st.error(f"Erreur requête pays: {str(e)}")
    
    # Afficher les villes
    st.subheader("🏙️ Liste des villes")
    
    # REQUÊTE CORRIGÉE - syntaxe SPARQL propre
    query_cities = """
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?city ?cityName ?countryName WHERE {
        ?city a et:City .
        ?city et:name ?cityName .
        ?city et:locatedIn ?country .
        ?country et:name ?countryName .
    }
    ORDER BY ?countryName ?cityName
    """
    
    try:
        cities = []
        for row in g.query(query_cities):
            cities.append({
                "Ville": str(row.cityName),
                "Pays": str(row.countryName),
                "URI": str(row.city).split("#")[-1]
            })
        
        if cities:
            df_cities = pd.DataFrame(cities)
            st.dataframe(df_cities[["Ville", "Pays"]], use_container_width=True)
        else:
            st.warning("Aucune ville trouvée dans le KG")
    except Exception as e:
        st.error(f"Erreur requête villes: {str(e)}")

# Page 3: Hôtels & Prix
elif page == "🏨 Hôtels & Prix":
    st.title("🏨 Hôtels et Prix")
    
    # Filtres
    col1, col2 = st.columns(2)
    with col1:
        min_price = st.number_input("Prix minimum (€)", 0, 1000, 0)
    with col2:
        max_price = st.number_input("Prix maximum (€)", 0, 1000, 500)
    
    # REQUÊTE CORRIGÉE
    query_hotels = f"""
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?hotel ?name ?price ?rating ?cityName ?capacity WHERE {{
        ?hotel a et:Hotel .
        ?hotel et:name ?name .
        ?hotel et:pricePerNight ?price .
        ?hotel et:rating ?rating .
        ?hotel et:capacity ?capacity .
        ?hotel et:locatedIn ?city .
        ?city et:name ?cityName .
        FILTER(?price >= {min_price} && ?price <= {max_price})
    }}
    ORDER BY ?price
    """
    
    try:
        hotels = []
        for row in g.query(query_hotels):
            hotels.append({
                "Hôtel": str(row.name),
                "Ville": str(row.cityName),
                "Prix/nuit": f"{float(row.price)} €",
                "Rating": f"{float(row.rating)}/5",
                "Capacité": int(row.capacity)
            })
        
        if hotels:
            st.success(f"✅ {len(hotels)} hôtels trouvés")
            df_hotels = pd.DataFrame(hotels)
            st.dataframe(df_hotels, use_container_width=True)
            
            # Statistiques simples
            if len(hotels) > 0:
                prices = [float(h["Prix/nuit"].replace(" €", "")) for h in hotels]
                avg_price = sum(prices) / len(prices)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Prix moyen", f"{avg_price:.2f} €")
                with col2:
                    st.metric("Prix min", f"{min(prices):.2f} €")
                with col3:
                    st.metric("Prix max", f"{max(prices):.2f} €")
        else:
            st.warning("Aucun hôtel trouvé avec ces critères")
    except Exception as e:
        st.error(f"Erreur requête hôtels: {str(e)}")

# Page 5: SPARQL
elif page == "🔍 SPARQL":
    st.title("🔍 Console SPARQL")
    
    st.markdown("""
    Exécutez vos propres requêtes SPARQL sur le Knowledge Graph.
    
    **Préfixe par défaut :**
    ```sparql
    PREFIX et: <http://www.example.org/etourism#>
    ```
    """)
    
    # Exemples de requêtes CORRIGÉES
    examples = {
        "Tous les hôtels": """
        PREFIX et: <http://www.example.org/etourism#>
        SELECT ?hotel ?name ?price ?city WHERE {
            ?hotel a et:Hotel .
            ?hotel et:name ?name .
            ?hotel et:pricePerNight ?price .
            ?hotel et:locatedIn ?cityURI .
            ?cityURI et:name ?city .
        }
        ORDER BY ?city ?price
        LIMIT 20""",
        
        "Prix moyen par ville": """
        PREFIX et: <http://www.example.org/etourism#>
        SELECT ?city (AVG(?price) as ?prixMoyen) WHERE {
            ?hotel a et:Hotel .
            ?hotel et:pricePerNight ?price .
            ?hotel et:locatedIn ?cityURI .
            ?cityURI et:name ?city .
        }
        GROUP BY ?city""",
        
        "Hôtels chers (> 200€)": """
        PREFIX et: <http://www.example.org/etourism#>
        SELECT ?hotel ?name ?price ?city WHERE {
            ?hotel a et:Hotel .
            ?hotel et:name ?name .
            ?hotel et:pricePerNight ?price .
            ?hotel et:locatedIn ?cityURI .
            ?cityURI et:name ?city .
            FILTER(?price > 200)
        }
        ORDER BY DESC(?price)""",
        
        "Compter les hôtels par ville": """
        PREFIX et: <http://www.example.org/etourism#>
        SELECT ?city (COUNT(?hotel) as ?nombre) WHERE {
            ?hotel a et:Hotel .
            ?hotel et:locatedIn ?cityURI .
            ?cityURI et:name ?city .
        }
        GROUP BY ?city"""
    }
    
    # Boutons pour exemples
    st.subheader("📋 Exemples de requêtes")
    cols = st.columns(4)
    for i, (title, query) in enumerate(examples.items()):
        with cols[i % 4]:
            if st.button(title, key=f"ex_{i}"):
                st.session_state.sparql_query = query
    
    # Éditeur SPARQL
    default_query = """PREFIX et: <http://www.example.org/etourism#>
SELECT ?s ?p ?o WHERE {
    ?s ?p ?o .
}
LIMIT 10"""
    
    query_text = st.text_area(
        "**Écrivez votre requête SPARQL ici :**",
        value=st.session_state.get('sparql_query', default_query),
        height=200
    )
    
    # Boutons d'action
    col1, col2 = st.columns(2)
    with col1:
        execute = st.button("▶️ Exécuter", type="primary", use_container_width=True)
    with col2:
        clear = st.button("🗑️ Effacer", use_container_width=True)
    
    if clear:
        st.session_state.sparql_query = default_query
        st.rerun()
    
    if execute:
        try:
            # Exécuter la requête
            results = []
            for row in g.query(query_text):
                result = {}
                for var in row.labels:
                    value = str(row[var]) if row[var] else ""
                    # Nettoyer les URIs
                    if value.startswith("http://www.example.org/etourism#"):
                        value = value.split("#")[-1]
                    result[var] = value
                results.append(result)
            
            if results:
                st.success(f"✅ {len(results)} résultats")
                df = pd.DataFrame(results)
                st.dataframe(df, use_container_width=True)
                
                # Option d'export
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="📥 Télécharger CSV",
                    data=csv,
                    file_name="resultats_sparql.csv",
                    mime="text/csv"
                )
            else:
                st.info("✅ Requête exécutée mais aucun résultat")
                
        except Exception as e:
            st.error(f"❌ Erreur SPARQL: {str(e)}")
            st.code(query_text, language="sparql")

# Footer
st.sidebar.markdown("---")
if len(g) > 0:
    st.sidebar.markdown(f"**Triplets RDF:** {len(g)}")
else:
    st.sidebar.markdown("**KG non chargé**")