from rdflib import Graph
from rdflib.plugins.sparql import prepareQuery

# Charger le graphe
g = Graph()
g.parse("knowledge_graph.ttl", format="turtle")

print("🔎 REQUÊTES SPARQL AVANCÉES\n")

# 1. Hôtels avec prix > 150 (FILTER)
query1 = prepareQuery("""
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?hotel ?price ?name WHERE {
        ?hotel a et:Hotel ;
               et:name ?name ;
               et:pricePerNight ?price .
        FILTER(?price > 150)
    }
    ORDER BY DESC(?price)
""", initNs={"et": "http://www.example.org/etourism#"})

print("1. Hôtels avec prix > 150€ :")
for row in g.query(query1):
    print(f"   - {row.name} : {row.price}€")

# 2. Prix moyen par ville (AVG + GROUP BY)
query2 = prepareQuery("""
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?cityName (AVG(?price) AS ?avgPrice) WHERE {
        ?hotel a et:Hotel ;
               et:pricePerNight ?price ;
               et:locatedIn ?city .
        ?city et:name ?cityName .
    }
    GROUP BY ?cityName
""", initNs={"et": "http://www.example.org/etourism#"})

print("\n2. Prix moyen par ville :")
for row in g.query(query2):
    print(f"   - {row.cityName} : {float(row.avgPrice):.2f}€")

# 3. Nombre d'hôtels par ville (COUNT + ORDER BY)
query3 = prepareQuery("""
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?cityName (COUNT(?hotel) AS ?nbHotels) WHERE {
        ?hotel a et:Hotel ;
               et:locatedIn ?city .
        ?city et:name ?cityName .
    }
    GROUP BY ?cityName
    ORDER BY DESC(?nbHotels)
""", initNs={"et": "http://www.example.org/etourism#"})

print("\n3. Nombre d'hôtels par ville :")
for row in g.query(query3):
    print(f"   - {row.cityName} : {row.nbHotels} hôtels")

# 4. Hôtels avec rating > 4.5 (FILTER + OPTIONAL)
query4 = prepareQuery("""
    PREFIX et: <http://www.example.org/etourism#>
    SELECT ?hotelName ?rating ?cityName WHERE {
        ?hotel a et:Hotel ;
               et:name ?hotelName ;
               et:rating ?rating ;
               et:locatedIn ?city .
        ?city et:name ?cityName .
        FILTER(?rating > 4.5)
    }
    ORDER BY DESC(?rating)
""", initNs={"et": "http://www.example.org/etourism#"})

print("\n4. Hôtels avec rating > 4.5 :")
for row in g.query(query4):
    print(f"   - {row.hotelName} à {row.cityName} : {float(row.rating)}/5")