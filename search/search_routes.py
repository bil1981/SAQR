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

@search_bp.route('/temporaire')
def search_page_temporaire():
    """Page de recherche avancée (copie temporaire)"""
    fields = get_search_fields()

    return render_template('search_temporaire.html', fields=fields)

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

@search_bp.route('/api/column-values')
def column_values():
    """API endpoint pour récupérer jusqu'à 3 exemples de valeurs pour une colonne"""
    from search.search_data import get_column_sample_values
    column = request.args.get('column', '')
    values = get_column_sample_values(column)
    return jsonify({'column': column, 'values': values})

@search_bp.route('/api/fields-by-product')
def fields_by_product():
    """API endpoint pour récupérer, pour chaque deviceproduct, la liste de ses
    colonnes existantes (siem.fields_all)"""
    from search.search_data import get_fields_by_deviceproduct
    fields_by_product = get_fields_by_deviceproduct()
    return jsonify({'fields_by_product': fields_by_product})