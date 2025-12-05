import pytest
import time
from playwright.sync_api import Page, expect, Route

def test_button_disabled_during_vote(page: Page, reset):
    """Test buttons show proper feedback during API calls"""
    reset()
    
    # Slow down the API response to test disabled state
    def handle_vote_route(route: Route):
        time.sleep(0.2)  # Shorter delay
        route.continue_()
    
    page.route("**/api/vote", handle_vote_route)
    
    # Click thumbs button and check it gets disabled
    thumbs_btn = page.get_by_test_id("btn-thumbs")
    thumbs_btn.click()
    
    # Check that at least the clicked button is disabled briefly
    expect(thumbs_btn).to_be_disabled()
    
    # Wait for request to complete and button to re-enable
    expect(thumbs_btn).to_be_enabled(timeout=3000)
    
    # Verify the vote was counted
    expect(page.get_by_test_id("count-thumbs")).to_have_text("1")

def test_api_error_shows_message(page: Page, reset):
    """Test error messages appear when API fails"""
    reset()
    
    # Mock API failure
    page.route("**/api/vote", lambda route: route.fulfill(status=500, body="Server Error"))
    
    page.get_by_test_id("btn-heart").click()
    
    # Check error message appears
    status_element = page.get_by_test_id("status")
    expect(status_element).to_have_attribute("data-visible", "1")
    expect(status_element).to_contain_text("Failed to submit 😍 vote")

def test_network_timeout_handling(page: Page, reset):
    """Test app behavior during network timeouts"""
    reset()
    
    # Mock slow/timeout response
    def handle_slow_route(route: Route):
        time.sleep(2)  # Longer than typical timeout
        route.abort()
    
    page.route("**/api/vote", handle_slow_route)
    
    page.get_by_test_id("btn-lol").click()
    
    # Should show error message
    expect(page.get_by_test_id("status")).to_have_attribute("data-visible", "1")
    expect(page.get_by_test_id("status")).to_contain_text("Failed")

def test_malformed_json_response_handling(page: Page, reset):
    """Test handling of invalid JSON from backend"""
    reset()
    
    # Mock invalid JSON response
    page.route("**/api/vote", lambda route: route.fulfill(
        status=200, 
        body="{invalid json}",
        headers={"content-type": "application/json"}
    ))
    
    page.get_by_test_id("btn-thumbs").click()
    
    # Should show error message
    expect(page.get_by_test_id("status")).to_have_attribute("data-visible", "1")
    expect(page.get_by_test_id("status")).to_contain_text("Failed")

def test_error_message_clears_on_success(page: Page, reset):
    """Test error messages clear after successful operations"""
    reset()
    
    # First cause an error
    page.route("**/api/vote", lambda route: route.fulfill(status=500))
    page.get_by_test_id("btn-heart").click()
    
    # Verify error appears
    expect(page.get_by_test_id("status")).to_have_attribute("data-visible", "1")
    
    # Remove route to allow normal operation
    page.unroute("**/api/vote")
    
    # Make successful request
    page.get_by_test_id("btn-heart").click()
    
    # Error should clear
    expect(page.get_by_test_id("status")).to_have_attribute("data-visible", "0")

def test_rapid_clicking_prevention(page: Page, reset):
    """Test that app handles rapid clicking gracefully"""
    reset()
    
    # Get initial count
    initial_count = int(page.get_by_test_id("count-thumbs").inner_text())
    
    # Click rapidly multiple times with delays
    btn = page.get_by_test_id("btn-thumbs")
    for i in range(3):
        btn.click()
        page.wait_for_timeout(100)  # Small delay between clicks
        
    # Wait for all requests to complete
    page.wait_for_timeout(1000)
    
    # Verify count increased (should be at least initial + 1)
    final_count = int(page.get_by_test_id("count-thumbs").inner_text())
    assert final_count > initial_count, "Count should have increased"

def test_server_unavailable_initialization(page: Page):
    """Test app behavior when server is unavailable during initialization"""
    # Mock all API calls to fail
    page.route("**/api/**", lambda route: route.abort())
    page.route("**/healthz", lambda route: route.abort())
    
    page.goto("http://127.0.0.1:5000")
    
    # Should show error message
    expect(page.get_by_test_id("status")).to_have_attribute("data-visible", "1")
    expect(page.get_by_test_id("status")).to_contain_text("Failed to load votes")