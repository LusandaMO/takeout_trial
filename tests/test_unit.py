"""
Unit tests for the Flask application
These tests run fast and don't require a browser
"""

import pytest
import json
import sys
import os

# Add src to path to import our app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from app import app

@pytest.fixture
def client():
    """Flask test client"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

class TestFlaskApp:
    """Unit tests for our Flask application"""
    
    def test_home_page_loads(self, client):
        """Test that the homepage loads successfully"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Khosa E-Commerce Test Application' in response.data
    
    def test_api_products_endpoint(self, client):
        """Test the products API endpoint"""
        response = client.get('/api/products')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert isinstance(data, list)
        assert len(data) > 0
        
        # Check product structure
        product = data[0]
        assert 'id' in product
        assert 'name' in product
        assert 'price' in product
        assert 'category' in product
    
    def test_api_single_product(self, client):
        """Test getting a single product"""
        response = client.get('/api/products/1')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['id'] == 1
        assert 'name' in data
        assert 'price' in data
    
    def test_api_product_not_found(self, client):
        """Test 404 for non-existent product"""
        response = client.get('/api/products/999')
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_search_functionality(self, client):
        """Test product search"""
        # Search for MacBook
        response = client.get('/search?q=macbook')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) > 0
        assert any('MacBook' in product['name'] for product in data)
        
        # Search for non-existent product
        response = client.get('/search?q=nonexistent')
        data = json.loads(response.data)
        assert len(data) == 0
    
    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get('/health')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
    
    def test_search_case_insensitive(self, client):
        """Test that search is case insensitive"""
        response = client.get('/search?q=ELECTRONICS')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert len(data) > 0  # Should find electronics products
    
    def test_product_price_format(self, client):
        """Test that product prices are numbers"""
        response = client.get('/api/products')
        data = json.loads(response.data)
        
        for product in data:
            assert isinstance(product['price'], (int, float))
            assert product['price'] > 0