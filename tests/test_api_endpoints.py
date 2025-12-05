import pytest
import requests
import json
import os

# Base URL for API testing - use same default as conftest.py
BASE_URL = os.environ.get("EMOJI_BASE_URL", "http://127.0.0.1:5000")

def test_healthz_endpoint():
    """Test /healthz returns correct status"""
    response = requests.get(f"{BASE_URL}/healthz")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"

def test_get_votes_endpoint_structure():
    """Test /api/votes returns correct JSON structure"""
    # Reset first
    requests.post(f"{BASE_URL}/api/reset")
    
    response = requests.get(f"{BASE_URL}/api/votes")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, dict)
    assert "thumbs" in data
    assert "heart" in data
    assert "lol" in data
    assert all(isinstance(v, int) for v in data.values())

def test_post_vote_valid_choices():
    """Test /api/vote with valid choices"""
    requests.post(f"{BASE_URL}/api/reset")
    
    valid_choices = ["thumbs", "heart", "lol", "👍", "😍", "😂"]
    
    for choice in valid_choices:
        response = requests.post(
            f"{BASE_URL}/api/vote",
            json={"choice": choice},
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert all(key in data for key in ["thumbs", "heart", "lol"])

def test_post_vote_invalid_choice():
    """Test /api/vote with invalid choice returns 400"""
    response = requests.post(
        f"{BASE_URL}/api/vote",
        json={"choice": "invalid"},
        headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400
    data = response.json()
    assert "error" in data
    assert data["error"] == "unknown choice"

def test_post_vote_no_json_body():
    """Test /api/vote without request body"""
    response = requests.post(f"{BASE_URL}/api/vote")
    assert response.status_code == 400
    data = response.json()
    assert "error" in data

def test_post_vote_empty_json():
    """Test /api/vote with empty JSON body"""
    response = requests.post(
        f"{BASE_URL}/api/vote",
        json={},
        headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400
    data = response.json()
    assert "error" in data

def test_post_vote_malformed_json():
    """Test /api/vote with malformed JSON"""
    response = requests.post(
        f"{BASE_URL}/api/vote",
        data="{invalid json}",
        headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 400

def test_reset_endpoint():
    """Test /api/reset endpoint functionality"""
    # First, add some votes
    requests.post(f"{BASE_URL}/api/vote", json={"choice": "thumbs"})
    requests.post(f"{BASE_URL}/api/vote", json={"choice": "heart"})
    
    # Verify votes were added
    response = requests.get(f"{BASE_URL}/api/votes")
    data = response.json()
    assert data["thumbs"] > 0 or data["heart"] > 0
    
    # Reset
    response = requests.post(f"{BASE_URL}/api/reset")
    assert response.status_code == 200
    
    # Verify reset worked
    data = response.json()
    assert data["thumbs"] == 0
    assert data["heart"] == 0
    assert data["lol"] == 0

def test_vote_increments_correctly():
    """Test that votes increment by exactly 1"""
    requests.post(f"{BASE_URL}/api/reset")
    
    # Get initial counts
    initial = requests.get(f"{BASE_URL}/api/votes").json()
    
    # Vote for thumbs
    requests.post(f"{BASE_URL}/api/vote", json={"choice": "thumbs"})
    
    # Check increment
    after = requests.get(f"{BASE_URL}/api/votes").json()
    assert after["thumbs"] == initial["thumbs"] + 1
    assert after["heart"] == initial["heart"]  # Should be unchanged
    assert after["lol"] == initial["lol"]      # Should be unchanged

def test_concurrent_votes():
    """Test multiple concurrent vote requests"""
    requests.post(f"{BASE_URL}/api/reset")
    
    import threading
    import time
    
    results = []
    
    def make_vote(choice):
        try:
            response = requests.post(f"{BASE_URL}/api/vote", json={"choice": choice})
            results.append(response.status_code)
        except Exception as e:
            results.append(f"error: {e}")
    
    # Create multiple threads
    threads = []
    for _ in range(5):
        t = threading.Thread(target=make_vote, args=("thumbs",))
        threads.append(t)
    
    # Start all threads
    for t in threads:
        t.start()
    
    # Wait for completion
    for t in threads:
        t.join()
    
    # All requests should succeed
    assert all(result == 200 for result in results)
    
    # Check final count
    final = requests.get(f"{BASE_URL}/api/votes").json()
    assert final["thumbs"] == 5

def test_http_methods_not_allowed():
    """Test that incorrect HTTP methods return appropriate errors"""
    # GET on vote endpoint (should be POST)
    response = requests.get(f"{BASE_URL}/api/vote")
    assert response.status_code == 405  # Method Not Allowed
    
    # POST on votes endpoint (should be GET)
    response = requests.post(f"{BASE_URL}/api/votes")
    assert response.status_code == 405  # Method Not Allowed