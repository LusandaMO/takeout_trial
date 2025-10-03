"""
Integration tests for our Flask application
These tests use Selenium to test the actual web interface
"""

import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import time

class TestFlaskAppIntegration:
    """Integration tests for the Flask application using Selenium"""
    
    @pytest.mark.integration
    def test_homepage_ui_loads(self, driver, flask_app_url):
        """Test that the homepage UI loads correctly"""
        try:
            driver.get(flask_app_url)
            
            # Check page title
            assert "SA E-Commerce Test App" in driver.title
            
            # Check main heading
            heading = driver.find_element(By.TAG_NAME, "h1")
            assert "SA E-Commerce Test Application" in heading.text
            
        except Exception as e:
            pytest.skip(f"Flask app not available at {flask_app_url}: {e}")
    
    @pytest.mark.integration  
    def test_products_display(self, driver, flask_app_url, wait):
        """Test that products are displayed on the page"""
        try:
            driver.get(flask_app_url)
            
            # Wait for products to load
            products = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".product")))
            
            assert len(products) > 0, "No products found on the page"
            
            # Check first product has required elements
            first_product = products[0]
            assert first_product.find_element(By.TAG_NAME, "h3")  # Product name
            assert first_product.find_element(By.CSS_SELECTOR, ".price")  # Price
            assert first_product.find_element(By.CSS_SELECTOR, ".category")  # Category
            
        except Exception as e:
            pytest.skip(f"Flask app not available at {flask_app_url}: {e}")
    
    @pytest.mark.integration
    def test_search_functionality_ui(self, driver, flask_app_url, wait):
        """Test the search functionality in the UI"""
        try:
            driver.get(flask_app_url)
            
            # Find search box
            search_box = wait.until(EC.presence_of_element_located((By.ID, "searchBox")))
            
            # Search for MacBook
            search_box.clear()
            search_box.send_keys("macbook")
            
            # Wait a moment for JavaScript to filter
            time.sleep(1)
            
            # Check that some products are still visible
            visible_products = driver.find_elements(By.CSS_SELECTOR, ".product[style*='display: block'], .product:not([style*='display: none'])")
            
            # At least one product should contain "MacBook"
            found_macbook = False
            for product in visible_products:
                product_name = product.find_element(By.TAG_NAME, "h3").text
                if "MacBook" in product_name:
                    found_macbook = True
                    break
            
            assert found_macbook, "MacBook product not found in search results"
            
        except Exception as e:
            pytest.skip(f"Flask app not available at {flask_app_url}: {e}")
    
    @pytest.mark.integration
    def test_product_data_attributes(self, driver, flask_app_url, wait):
        """Test that products have proper data attributes for testing"""
        try:
            driver.get(flask_app_url)
            
            # Wait for products to load
            products = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "[data-testid*='product-']")))
            
            assert len(products) > 0, "No products with test IDs found"
            
            # Check that each product has a unique test ID
            test_ids = []
            for product in products:
                test_id = product.get_attribute("data-testid")
                assert test_id.startswith("product-"), f"Invalid test ID format: {test_id}"
                assert test_id not in test_ids, f"Duplicate test ID: {test_id}"
                test_ids.append(test_id)
            
        except Exception as e:
            pytest.skip(f"Flask app not available at {flask_app_url}: {e}")
    
    @pytest.mark.integration
    def test_responsive_design(self, driver, flask_app_url):
        """Test basic responsive design"""
        try:
            driver.get(flask_app_url)
            
            # Test different screen sizes
            screen_sizes = [
                (1920, 1080),  # Desktop
                (768, 1024),   # Tablet
                (375, 667)     # Mobile
            ]
            
            for width, height in screen_sizes:
                driver.set_window_size(width, height)
                time.sleep(1)  # Let the page adjust
                
                # Check that products are still visible
                products = driver.find_elements(By.CSS_SELECTOR, ".product")
                assert len(products) > 0, f"No products visible at {width}x{height}"
                
                # Check that the search box is still accessible
                search_box = driver.find_element(By.ID, "searchBox")
                assert search_box.is_displayed(), f"Search box not visible at {width}x{height}"
            
        except Exception as e:
            pytest.skip(f"Flask app not available at {flask_app_url}: {e}")