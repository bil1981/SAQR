"""
Routes pour le module de recherche avancée du SIEM.
Gère les recherches avec filtres et clauses WHERE personnalisées.
"""

from flask import Blueprint, render_template, jsonify, request
import json
from search.search_data import get_search_fields, execute_search

# Création du blueprint
search_bp = Blueprint('search', __name__, url_prefix='/search')

@search_bp.route('/')
def search_page():
    """Page de recherche avancée avec 20 champs et éditeur SQL"""
    fields = get_search_fields()
    
    return render_template('search.html', fields=fields)

@search_bp.route('/api/fields')
def get_fields():
    """API endpoint pour récupérer les champs disponibles"""
    fields = get_search_fields()
    return jsonify({'fields': fields})

@search_bp.route('/api/search', methods=['POST'])
def search():
    """
    API endpoint pour exécuter une recherche.
    
    Body JSON :
    {
        'filters': {
            'field_id': 'value',
            ...
        },
        'where_clause': 'custom WHERE clause'
    }
    """
    data = request.get_json()
    filters = data.get('filters', {})
    where_clause = data.get('where_clause')
    
    # Exécuter la recherche
    results = execute_search(filters, where_clause)
    
    return jsonify(results)

@search_bp.route('/api/sample-results')
def sample_results():
    """API endpoint pour récupérer des résultats d'exemple"""
    from search.search_data import get_sample_search_results
    results = get_sample_search_results()
    return jsonify(results)