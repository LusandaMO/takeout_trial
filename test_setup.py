"""
Basic connectivity and setup validation tests
"""

import requests
import pytest

def test_python_environment():
    """Test that Python environment is working"""
    import sys
    assert sys.version_info >= (3, 7), "Python 3.7+ required"

def test_selenium_import():
    """Test that Selenium can be imported"""
    try:
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        print("✅ Selenium imported successfully")
    except ImportError as e:
        pytest.fail(f"Failed to import Selenium: {e}")

def test_flask_import():
    """Test that Flask can be imported"""
    try:
        from flask import Flask
        print("✅ Flask imported successfully")
    except ImportError as e:
        pytest.fail(f"Failed to import Flask: {e}")

def test_takealot_connectivity():
    """Test that we can reach Takealot.com"""
    try:
        response = requests.get("https://www.takealot.com", timeout=10)
        assert response.status_code == 200
        print("✅ Takealot.com is accessible")
    except requests.exceptions.RequestException as e:
        pytest.skip(f"Takealot.com not accessible: {e}")

def test_required_packages():
    """Test that all required packages are available"""
    packages = [
        'selenium',
        'pytest', 
        'flask',
        'requests',
        'webdriver_manager'
    ]
    
    missing = []
    for package in packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        pytest.fail(f"Missing packages: {', '.join(missing)}")
    
    print(f"✅ All {len(packages)} required packages available")

if __name__ == "__main__":
    print("🔍 Running basic connectivity tests...")
    test_python_environment()
    test_selenium_import()
    test_flask_import()
    test_takealot_connectivity()
    test_required_packages()
    print("🎉 All basic tests passed!")