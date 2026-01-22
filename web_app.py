from flask import Flask, render_template, request, jsonify
from rdflib import Graph, Namespace
from rdflib.plugins.sparql import prepareQuery

app = Flask(__name__)

# Charger le graphe
g = Graph()
g.parse("knowledge_graph.ttl", format="turtle")
ET = Namespace("http://www.example.org/etourism#")

@app.route('/')
def index():
    """Page d'accueil avec formulaire de recherche"""
    return render_template('index.html')

@app.route('/api/search')
def search():
    """API pour rechercher des hôtels"""
    query_type = request.args.get('type', 'all')
    
    if query_type == 'expensive':
        sparql = """
            PREFIX et: <http://www.example.org/etourism#>
            SELECT ?name ?price ?cityName WHERE {
                ?hotel a et:Hotel ;
                       et:name ?name ;
                       et:pricePerNight ?price ;
                       et:locatedIn ?city .
                ?city et:name ?cityName .
                FILTER(?price > 150)
            }
            ORDER BY DESC(?price)
        """
    elif query_type == 'top_rated':
        sparql = """
            PREFIX et: <http://www.example.org/etourism#>
            SELECT ?name ?rating ?cityName WHERE {
                ?hotel a et:Hotel ;
                       et:name ?name ;
                       et:rating ?rating ;
                       et:locatedIn ?city .
                ?city et:name ?cityName .
                FILTER(?rating > 4.0)
            }
            ORDER BY DESC(?rating)
        """
    else:  # all
        sparql = """
            PREFIX et: <http://www.example.org/etourism#>
            SELECT ?name ?price ?rating ?cityName WHERE {
                ?hotel a et:Hotel ;
                       et:name ?name ;
                       et:pricePerNight ?price ;
                       et:rating ?rating ;
                       et:locatedIn ?city .
                ?city et:name ?cityName .
            }
            ORDER BY ?name
        """
    
    results = []
    for row in g.query(sparql):
        results.append(dict(row.asdict()))
    
    return jsonify(results)

@app.route('/api/stats')
def stats():
    """API pour les statistiques"""
    queries = {
        'hotels_by_city': """
            PREFIX et: <http://www.example.org/etourism#>
            SELECT ?cityName (COUNT(?hotel) AS ?count) WHERE {
                ?hotel a et:Hotel ;
                       et:locatedIn ?city .
                ?city et:name ?cityName .
            }
            GROUP BY ?cityName
        """,
        'avg_price_by_city': """
            PREFIX et: <http://www.example.org/etourism#>
            SELECT ?cityName (AVG(?price) AS ?avgPrice) WHERE {
                ?hotel a et:Hotel ;
                       et:pricePerNight ?price ;
                       et:locatedIn ?city .
                ?city et:name ?cityName .
            }
            GROUP BY ?cityName
        """
    }
    
    stats_data = {}
    for key, sparql in queries.items():
        stats_data[key] = []
        for row in g.query(sparql):
            stats_data[key].append(dict(row.asdict()))
    
    return jsonify(stats_data)

@app.route('/api/sparql', methods=['POST'])
def sparql_endpoint():
    """Endpoint SPARQL personnalisé"""
    data = request.get_json()
    query = data.get('query', '')
    
    try:
        results = []
        for row in g.query(query):
            results.append(dict(row.asdict()))
        return jsonify({'success': True, 'results': results})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, port=5000)