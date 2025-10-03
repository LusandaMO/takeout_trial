import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import os
import time

@pytest.fixture(scope="session")
def driver():
    """
    WebDriver fixture for all tests
    Configured for both local and CI/CD environments
    """
    chrome_options = Options()
    
    # CI/CD environment settings
    if os.getenv('CI') or os.getenv('GITHUB_ACTIONS'):
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--remote-debugging-port=9222")
    
    # Standard options
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-web-security")
    chrome_options.add_argument("--allow-running-insecure-content")
    
    try:
        # Use WebDriver Manager for automatic driver management
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.implicitly_wait(10)
        
        yield driver
        
    except Exception as e:
        print(f"Failed to create WebDriver: {e}")
        # Fallback for CI environments
        try:
            driver = webdriver.Chrome(options=chrome_options)
            driver.implicitly_wait(10)
            yield driver
        except Exception as e2:
            pytest.fail(f"Could not initialize WebDriver: {e2}")
    
    finally:
        if 'driver' in locals():
            driver.quit()

@pytest.fixture
def wait(driver):
    """WebDriverWait fixture"""
    return WebDriverWait(driver, 15)

@pytest.fixture
def takealot_base_url():
    """Takealot base URL"""
    return "https://www.takealot.com"

@pytest.fixture
def flask_app_url():
    """Flask app URL (adjust based on environment)"""
    # In CI, this would be the deployed app URL
    return os.getenv('FLASK_APP_URL', 'http://localhost:5000')