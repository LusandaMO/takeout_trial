from flask import Flask, render_template, jsonify, request
import json
import os

app = Flask(__name__)

# Sample product data (simulating a simple e-commerce app)
PRODUCTS = [
    {"id": 1, "name": "MacBook Pro", "price": 25999.00, "category": "Electronics"},
    {"id": 2, "name": "iPhone 15", "price": 19999.00, "category": "Electronics"},
    {"id": 3, "name": "Nike Air Max", "price": 2499.00, "category": "Footwear"},
    {"id": 4, "name": "Samsung TV", "price": 8999.00, "category": "Electronics"},
    {"id": 5, "name": "Coffee Maker", "price": 1299.00, "category": "Appliances"}
]

@app.route('/')
def home():
    """Homepage with product listing"""
    return render_template('index.html', products=PRODUCTS)

@app.route('/api/products')
def api_products():
    """API endpoint for products"""
    return jsonify(PRODUCTS)

@app.route('/api/products/<int:product_id>')
def api_product(product_id):
    """API endpoint for single product"""
    product = next((p for p in PRODUCTS if p['id'] == product_id), None)
    if product:
        return jsonify(product)
    return jsonify({"error": "Product not found"}), 404

@app.route('/search')
def search():
    """Search products"""
    query = request.args.get('q', '').lower()
    if not query:
        return jsonify([])
    
    results = [p for p in PRODUCTS if query in p['name'].lower() or query in p['category'].lower()]
    return jsonify(results)

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    return jsonify({"status": "healthy", "message": "App is running"})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)