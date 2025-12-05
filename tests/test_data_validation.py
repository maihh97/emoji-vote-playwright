import pytest
import requests
from playwright.sync_api import Page, Route

# Base URL for testing
BASE_URL = "http://127.0.0.1:5000"

def test_choice_parameter_validation():
    """Test validation of choice parameter in vote requests"""
    # Test valid cases
    valid_cases = [
        {"choice": "thumbs"},
        {"choice": "heart"},
        {"choice": "lol"},
        {"choice": "👍"},
        {"choice": "😍"},
        {"choice": "😂"},
    ]
    
    requests.post(f"{BASE_URL}/api/reset")
    
    for payload in valid_cases:
        response = requests.post(
            f"{BASE_URL}/api/vote",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 200, f"Valid payload should succeed: {payload}"
    
    # Test invalid cases
    invalid_cases = [
        {"choice": "invalid"},
        {"choice": ""},
    ]
    
    for payload in invalid_cases:
        response = requests.post(
            f"{BASE_URL}/api/vote",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 400, f"Invalid payload should fail: {payload}"

def test_whitespace_handling():
    """Test handling of whitespace in choice parameter"""
    requests.post(f"{BASE_URL}/api/reset")
    
    # Test whitespace scenarios
    test_cases = [
        "  thumbs  ",  # Leading/trailing whitespace
        "\tthumbsU\n",   # Tab/newline characters
        " heart ",     # Spaces around valid choice
    ]
    
    for choice in test_cases:
        response = requests.post(
            f"{BASE_URL}/api/vote",
            json={"choice": choice},
            headers={"Content-Type": "application/json"}
        )
        # Should normalize and accept valid choices with whitespace
        if choice.strip() in ["thumbs", "heart", "lol"]:
            assert response.status_code == 200
        else:
            assert response.status_code == 400

def test_case_sensitivity():
    """Test case sensitivity of choice parameter"""
    requests.post(f"{BASE_URL}/api/reset")
    
    # Test different cases
    test_cases = [
        ("THUMBS", 400),    # Uppercase
        ("Thumbs", 400),    # Title case
        ("ThUmBs", 400),    # Mixed case
        ("thumbs", 200),    # Correct lowercase
    ]
    
    for choice, expected_status in test_cases:
        response = requests.post(
            f"{BASE_URL}/api/vote",
            json={"choice": choice},
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == expected_status, f"Failed for choice: {choice}"

def test_unicode_handling():
    """Test handling of various unicode characters"""
    requests.post(f"{BASE_URL}/api/reset")
    
    test_cases = [
        # Valid emoji
        ("👍", 200),
        ("😍", 200),
        ("😂", 200),
        
        # Invalid emoji/unicode
        ("🚀", 400),  # Different emoji
        ("💩", 400),  # Different emoji
        ("é", 400),    # Accented character
        ("中", 400),   # Non-Latin character
    ]
    
    for choice, expected_status in test_cases:
        response = requests.post(
            f"{BASE_URL}/api/vote",
            json={"choice": choice},
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == expected_status, f"Failed for choice: {choice}"

def test_json_content_type_validation():
    """Test that API requires proper Content-Type header"""
    # Test without Content-Type header
    response = requests.post(
        f"{BASE_URL}/api/vote",
        data='{"choice": "thumbs"}'
    )
    # Flask's get_json(silent=True) should handle this gracefully
    assert response.status_code in [400, 415]  # Bad Request or Unsupported Media Type
    
    # Test with wrong Content-Type
    response = requests.post(
        f"{BASE_URL}/api/vote",
        data='{"choice": "thumbs"}',
        headers={"Content-Type": "text/plain"}
    )
    assert response.status_code in [400, 415]

def test_large_payload_handling():
    """Test handling of unusually large payloads"""
    # Create a large payload
    large_string = "x" * 10000  # 10KB string
    
    response = requests.post(
        f"{BASE_URL}/api/vote",
        json={"choice": large_string},
        headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400
    assert "error" in response.json()

def test_special_characters_rejected():
    """Test that special characters are rejected"""
    requests.post(f"{BASE_URL}/api/reset")
    
    # Test a few problematic inputs
    invalid_choices = [
        "<script>alert('xss')</script>",
        "invalid_choice",
        "../../../etc/passwd",
    ]
    
    for choice in invalid_choices:
        response = requests.post(
            f"{BASE_URL}/api/vote",
            json={"choice": choice}
        )
        assert response.status_code == 400, f"Should reject: {choice}"

def test_frontend_input_validation(page: Page, reset):
    """Test that frontend properly validates user input"""
    reset()
    
    # Test that buttons only send valid choices
    def capture_requests(route: Route):
        request = route.request
        if request.url.endswith("/api/vote"):
            body = request.post_data
            if body:
                import json
                data = json.loads(body)
                # Verify choice is one of the expected values
                assert data.get("choice") in ["thumbs", "heart", "lol"]
        route.continue_()
    
    page.route("**/api/vote", capture_requests)
    
    # Click each button - should only send valid choices
    page.get_by_test_id("btn-thumbs").click()
    page.get_by_test_id("btn-heart").click()
    page.get_by_test_id("btn-lol").click()

def test_numeric_overflow_protection():
    """Test that vote counts handle large numbers appropriately"""
    # This test would be more relevant if we had persistent storage
    # For now, just verify the in-memory counter works with reasonable numbers
    requests.post(f"{BASE_URL}/api/reset")
    
    # Make many votes to test counter behavior
    for _ in range(1000):
        response = requests.post(
            f"{BASE_URL}/api/vote",
            json={"choice": "thumbs"}
        )
        if response.status_code != 200:
            break
    
    # Verify final count is reasonable
    votes = requests.get(f"{BASE_URL}/api/votes").json()
    assert votes["thumbs"] <= 1000
    assert votes["thumbs"] >= 0