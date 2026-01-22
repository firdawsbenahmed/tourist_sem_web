from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, XSD, OWL, RDFS, FOAF
from datetime import datetime
import random

# 1. Initialisation
g = Graph()
ET = Namespace("http://www.example.org/etourism#")
g.bind("et", ET)
g.bind("owl", OWL)
g.bind("rdfs", RDFS)
g.bind("foaf", FOAF)

# 2. Charger l'ontologie enrichie
print("📚 Chargement de l'ontologie enrichie...")
ontology = """
@prefix et: <http://www.example.org/etourism#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#> .

# Classes principales
et:Place a owl:Class .
et:TouristicSite a owl:Class ;
        rdfs:subClassOf et:Place .
et:City a owl:Class ;
        rdfs:subClassOf et:Place .
et:Country a owl:Class ;
           rdfs:subClassOf et:Place .
et:Accommodation a owl:Class ;
                 rdfs:subClassOf et:Place .
et:Hotel a owl:Class ;
         rdfs:subClassOf et:Accommodation .
et:Restaurant a owl:Class ;
              rdfs:subClassOf et:Place .
et:Event a owl:Class ;
         rdfs:subClassOf et:Place .
et:Transport a owl:Class ;
             rdfs:subClassOf et:Place .
et:Museum a owl:Class ;
          rdfs:subClassOf et:TouristicSite .
et:Monument a owl:Class ;
            rdfs:subClassOf et:TouristicSite .

# Propriétés d'objet
et:locatedIn a owl:ObjectProperty ;
             rdfs:domain et:Place ;
             rdfs:range et:Place .
et:nearTo a owl:ObjectProperty ;
          rdfs:domain et:Place ;
          rdfs:range et:Place .
et:hasTransport a owl:ObjectProperty ;
                rdfs:domain et:Place ;
                rdfs:range et:Transport .

# Propriétés de données
et:name a owl:DatatypeProperty ;
        rdfs:domain et:Place ;
        rdfs:range xsd:string .
et:description a owl:DatatypeProperty ;
               rdfs:domain et:Place ;
               rdfs:range xsd:string .
et:pricePerNight a owl:DatatypeProperty ;
                 rdfs:domain et:Accommodation ;
                 rdfs:range xsd:decimal .
et:rating a owl:DatatypeProperty ;
          rdfs:domain et:Place ;
          rdfs:range xsd:decimal .
et:cuisineType a owl:DatatypeProperty ;
               rdfs:domain et:Restaurant ;
               rdfs:range xsd:string .
et:eventDate a owl:DatatypeProperty ;
             rdfs:domain et:Event ;
             rdfs:range xsd:date .
et:capacity a owl:DatatypeProperty ;
            rdfs:domain et:Accommodation ;
            rdfs:range xsd:integer .
et:transportType a owl:DatatypeProperty ;
                 rdfs:domain et:Transport ;
                 rdfs:range xsd:string .
et:entranceFee a owl:DatatypeProperty ;
               rdfs:domain et:TouristicSite ;
               rdfs:range xsd:decimal .
et:openingHours a owl:DatatypeProperty ;
                rdfs:domain et:TouristicSite ;
                rdfs:range xsd:string .
et:latitude a owl:DatatypeProperty ;
            rdfs:domain et:Place ;
            rdfs:range xsd:float .
et:longitude a owl:DatatypeProperty ;
             rdfs:domain et:Place ;
             rdfs:range xsd:float .
"""
g.parse(data=ontology, format="turtle")

# 3. Ajouter les pays
print("🌍 Ajout des pays...")
countries = [
    ("france", "France", "Paris", "Euro"),
    ("spain", "Espagne", "Madrid", "Euro"),
    ("italy", "Italie", "Rome", "Euro"),
    ("uk", "Royaume-Uni", "Londres", "Livre Sterling"),
    ("usa", "USA", "Washington", "Dollar"),
    ("germany", "Allemagne", "Berlin", "Euro"),
    ("japan", "Japon", "Tokyo", "Yen")
]

for code, name, capital, currency in countries:
    country = ET[f"Country_{code}"]
    g.add((country, RDF.type, ET.Country))
    g.add((country, ET.name, Literal(name, datatype=XSD.string)))
    g.add((country, ET.description, Literal(f"Le beau pays de {name}", datatype=XSD.string)))
    g.add((country, FOAF.based_near, Literal(capital, datatype=XSD.string)))

# 4. Ajouter les villes avec géolocalisation
print("🏙️ Ajout des villes...")
cities = [
    ("paris", "Paris", 48.8566, 2.3522, "france"),
    ("lyon", "Lyon", 45.7640, 4.8357, "france"),
    ("marseille", "Marseille", 43.2965, 5.3698, "france"),
    ("madrid", "Madrid", 40.4168, -3.7038, "spain"),
    ("barcelona", "Barcelone", 41.3851, 2.1734, "spain"),
    ("rome", "Rome", 41.9028, 12.4964, "italy"),
    ("london", "Londres", 51.5074, -0.1278, "uk"),
    ("newyork", "New York", 40.7128, -74.0060, "usa"),
    ("tokyo", "Tokyo", 35.6762, 139.6503, "japan")
]

city_objects = {}
for code, name, lat, lon, country_code in cities:
    city = ET[f"City_{code}"]
    country = ET[f"Country_{country_code}"]
    city_objects[code] = city
    
    g.add((city, RDF.type, ET.City))
    g.add((city, ET.name, Literal(name, datatype=XSD.string)))
    g.add((city, ET.latitude, Literal(lat, datatype=XSD.float)))
    g.add((city, ET.longitude, Literal(lon, datatype=XSD.float)))
    g.add((city, ET.locatedIn, country))
    g.add((city, ET.description, Literal(f"Visitez la magnifique ville de {name}", datatype=XSD.string)))

# 5. Ajouter les sites touristiques
print("🗼 Ajout des sites touristiques...")
sites = [
    ("eiffel", "Tour Eiffel", "monument", "paris", 48.8584, 2.2945, 25.00, "9:00-23:00"),
    ("louvre", "Musée du Louvre", "museum", "paris", 48.8606, 2.3376, 17.00, "9:00-18:00"),
    ("sagrada", "Sagrada Familia", "monument", "barcelona", 41.4036, 2.1744, 26.00, "9:00-20:00"),
    ("colosseum", "Colisée", "monument", "rome", 41.8902, 12.4922, 16.00, "8:30-19:00"),
    ("british", "British Museum", "museum", "london", 51.5194, -0.1270, 0.00, "10:00-17:00"),
    ("met", "Metropolitan Museum", "museum", "newyork", 40.7794, -73.9632, 25.00, "10:00-17:30"),
    ("disney", "Disneyland Paris", "touristicsite", "paris", 48.8674, 2.7816, 89.00, "10:00-23:00"),
    ("montmartre", "Montmartre", "touristicsite", "paris", 48.8867, 2.3431, 0.00, "24/7"),
    ("vatican", "Musées du Vatican", "museum", "rome", 41.9062, 12.4533, 17.00, "9:00-18:00")
]

for code, name, type_site, city_code, lat, lon, fee, hours in sites:
    site = ET[f"Site_{code}"]
    city = city_objects[city_code]
    
    if type_site == "monument":
        g.add((site, RDF.type, ET.Monument))
    elif type_site == "museum":
        g.add((site, RDF.type, ET.Museum))
    else:
        g.add((site, RDF.type, ET.TouristicSite))
    
    g.add((site, ET.name, Literal(name, datatype=XSD.string)))
    g.add((site, ET.locatedIn, city))
    g.add((site, ET.latitude, Literal(lat, datatype=XSD.float)))
    g.add((site, ET.longitude, Literal(lon, datatype=XSD.float)))
    g.add((site, ET.entranceFee, Literal(fee, datatype=XSD.decimal)))
    g.add((site, ET.openingHours, Literal(hours, datatype=XSD.string)))
    g.add((site, ET.rating, Literal(round(random.uniform(4.0, 5.0), 1), datatype=XSD.decimal)))
    g.add((site, ET.description, Literal(f"Site touristique incontournable : {name}", datatype=XSD.string)))

# 6. Ajouter les hôtels
print("🏨 Ajout des hôtels...")
hotels_data = [
    ("louvre_hotel", "Hôtel du Louvre", "paris", 48.8625, 2.3353, 180, 4.5, 120),
    ("ritz", "Hôtel Ritz Paris", "paris", 48.8686, 2.3297, 450, 4.9, 150),
    ("eiffel_hotel", "Hôtel Eiffel Tower", "paris", 48.8584, 2.2941, 220, 4.8, 80),
    ("lyon_hotel", "Hôtel Lyon Centre", "lyon", 45.7640, 4.8357, 120, 4.2, 60),
    ("madrid_hotel", "Gran Hotel Madrid", "madrid", 40.4168, -3.7035, 150, 4.4, 100),
    ("rome_hotel", "Hotel Colosseum View", "rome", 41.8902, 12.4915, 130, 4.3, 70),
    ("london_hotel", "London Royal Hotel", "london", 51.5074, -0.1276, 200, 4.6, 90),
    ("ny_hotel", "New York Plaza", "newyork", 40.7589, -73.9851, 300, 4.7, 200),
    ("tokyo_hotel", "Tokyo Imperial", "tokyo", 35.6762, 139.6505, 250, 4.5, 120)
]

for code, name, city_code, lat, lon, price, rating, capacity in hotels_data:
    hotel = ET[f"Hotel_{code}"]
    city = city_objects[city_code]
    
    g.add((hotel, RDF.type, ET.Hotel))
    g.add((hotel, ET.name, Literal(name, datatype=XSD.string)))
    g.add((hotel, ET.locatedIn, city))
    g.add((hotel, ET.latitude, Literal(lat, datatype=XSD.float)))
    g.add((hotel, ET.longitude, Literal(lon, datatype=XSD.float)))
    g.add((hotel, ET.pricePerNight, Literal(price, datatype=XSD.decimal)))
    g.add((hotel, ET.rating, Literal(rating, datatype=XSD.decimal)))
    g.add((hotel, ET.capacity, Literal(capacity, datatype=XSD.integer)))
    g.add((hotel, ET.description, Literal(f"Hôtel de luxe : {name}", datatype=XSD.string)))

# 7. Ajouter les restaurants
print("🍽️ Ajout des restaurants...")
restaurants = [
    ("french_brasserie", "La Brasserie", "paris", "Française", 48.8566, 2.3522),
    ("italian_rome", "Trattoria Italiana", "rome", "Italienne", 41.9028, 12.4964),
    ("spanish_tapas", "Bar de Tapas", "barcelona", "Espagnole", 41.3851, 2.1734),
    ("japanese_tokyo", "Sushi Master", "tokyo", "Japonaise", 35.6762, 139.6503),
    ("british_pub", "The Royal Pub", "london", "Anglaise", 51.5074, -0.1278)
]

for code, name, city_code, cuisine, lat, lon in restaurants:
    resto = ET[f"Restaurant_{code}"]
    city = city_objects[city_code]
    
    g.add((resto, RDF.type, ET.Restaurant))
    g.add((resto, ET.name, Literal(name, datatype=XSD.string)))
    g.add((resto, ET.locatedIn, city))
    g.add((resto, ET.cuisineType, Literal(cuisine, datatype=XSD.string)))
    g.add((resto, ET.latitude, Literal(lat, datatype=XSD.float)))
    g.add((resto, ET.longitude, Literal(lon, datatype=XSD.float)))
    g.add((resto, ET.rating, Literal(round(random.uniform(3.5, 5.0), 1), datatype=XSD.decimal)))

# 8. Sauvegarder
print("💾 Sauvegarde du graphe complet...")
g.serialize(destination="kg_complet.ttl", format="turtle")
print(f"✅ Graphe RDF sauvegardé avec {len(g)} triplets")

# 9. Statistiques
print("\n📊 Statistiques du Knowledge Graph :")
print(f"- Pays : {len(countries)}")
print(f"- Villes : {len(cities)}")
print(f"- Sites touristiques : {len(sites)}")
print(f"- Hôtels : {len(hotels_data)}")
print(f"- Restaurants : {len(restaurants)}")