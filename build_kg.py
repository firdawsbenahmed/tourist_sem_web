from rdflib import Graph, Namespace, Literal
from rdflib.namespace import RDF, XSD, OWL, RDFS
from itertools import islice

# 1. Initialisation du graphe et des namespaces
g = Graph()
ET = Namespace("http://www.example.org/etourism#")
g.bind("et", ET)
g.bind("owl", OWL)
g.bind("rdfs", RDFS)

# 2. Charger l'ontologie (T-Box)
print("📚 Chargement de l'ontologie...")
g.parse("ontology.ttl", format="turtle")

# 3. Ajouter des instances (A-Box)
print("🏙️ Création des instances...")

# Pays et villes
france = ET.France
paris = ET.Paris
lyon = ET.Lyon

g.add((france, RDF.type, ET.Country))
g.add((france, ET.name, Literal("France", datatype=XSD.string)))

g.add((paris, RDF.type, ET.City))
g.add((paris, ET.name, Literal("Paris", datatype=XSD.string)))
g.add((paris, ET.locatedIn, france))

g.add((lyon, RDF.type, ET.City))
g.add((lyon, ET.name, Literal("Lyon", datatype=XSD.string)))
g.add((lyon, ET.locatedIn, france))

# Hôtels
hotel1 = ET.HotelLouvre
hotel2 = ET.HotelEiffel
hotel3 = ET.HotelLyon

hotels = [
    (hotel1, "Hôtel du Louvre", paris, 180, 4.5, 120),
    (hotel2, "Hôtel Eiffel Tower", paris, 220, 4.8, 80),
    (hotel3, "Hôtel Lyon Centre", lyon, 120, 4.2, 60)
]

for hotel, name, city, price, rating, capacity in hotels:
    g.add((hotel, RDF.type, ET.Hotel))
    g.add((hotel, ET.name, Literal(name, datatype=XSD.string)))
    g.add((hotel, ET.locatedIn, city))
    g.add((hotel, ET.pricePerNight, Literal(price, datatype=XSD.decimal)))
    g.add((hotel, ET.rating, Literal(rating, datatype=XSD.decimal)))
    g.add((hotel, ET.capacity, Literal(capacity, datatype=XSD.integer)))

# Restaurants
restaurant1 = ET.RestaurantBaguette
g.add((restaurant1, RDF.type, ET.Restaurant))
g.add((restaurant1, ET.name, Literal("La Baguette", datatype=XSD.string)))
g.add((restaurant1, ET.locatedIn, paris))
g.add((restaurant1, ET.cuisineType, Literal("Française", datatype=XSD.string)))

# 4. Sauvegarder le graphe RDF
print("💾 Sérialisation du graphe...")
g.serialize(destination="knowledge_graph.ttl", format="turtle")
print("✅ Graphe RDF sauvegardé dans 'knowledge_graph.ttl'")

# 5. Afficher quelques triplets (CORRIGÉ)
print("\n🔍 Aperçu du graphe (10 premiers triplets) :")
for s, p, o in islice(g.triples((None, None, None)), 10):
    print(f"{s.n3(g.namespace_manager)} {p.n3(g.namespace_manager)} {o.n3(g.namespace_manager)}")

print(f"\n📊 Statistiques du graphe : {len(g)} triplets")