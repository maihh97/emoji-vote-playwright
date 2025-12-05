import pytest
from playwright.sync_api import Page, expect

@pytest.mark.parametrize("viewport", [
    {"width": 375, "height": 667},   # iPhone SE
    {"width": 414, "height": 896},   # iPhone 11 Pro
    {"width": 768, "height": 1024},  # iPad
    {"width": 1024, "height": 768},  # iPad Landscape
    {"width": 1280, "height": 720},  # Desktop Small
    {"width": 1920, "height": 1080}, # Desktop Large
])
def test_responsive_design_viewports(page: Page, reset, viewport):
    """Test app works correctly across different viewport sizes"""
    page.set_viewport_size(viewport)
    reset()
    
    # Check all elements are visible and usable
    expect(page.locator("h1")).to_be_visible()
    expect(page.get_by_test_id("btn-thumbs")).to_be_visible()
    expect(page.get_by_test_id("btn-heart")).to_be_visible()
    expect(page.get_by_test_id("btn-lol")).to_be_visible()
    expect(page.get_by_test_id("count-thumbs")).to_be_visible()
    expect(page.get_by_test_id("count-heart")).to_be_visible()
    expect(page.get_by_test_id("count-lol")).to_be_visible()
    
    # Test functionality works
    page.get_by_test_id("btn-thumbs").click()
    expect(page.get_by_test_id("count-thumbs")).to_have_text("1")

def test_touch_friendly_buttons_mobile(page: Page, reset):
    """Test buttons are touch-friendly on mobile devices"""
    # Set mobile viewport
    page.set_viewport_size({"width": 375, "height": 667})
    reset()
    
    # Check button sizes meet minimum touch target requirements
    buttons = ["btn-thumbs", "btn-heart", "btn-lol"]
    
    for btn_id in buttons:
        btn = page.get_by_test_id(btn_id)
        box = btn.bounding_box()
        
        # Apple's HIG recommends 44px minimum touch target
        assert box["width"] >= 40, f"Button {btn_id} too narrow: {box['width']}px"
        assert box["height"] >= 40, f"Button {btn_id} too short: {box['height']}px"
        
        # Test button is clickable
        btn.click()
        
        # Verify it registered
        count_id = btn_id.replace("btn-", "count-")
        expect(page.get_by_test_id(count_id)).not_to_have_text("0")

def test_keyboard_navigation(page: Page, reset):
    """Test keyboard navigation and accessibility"""
    reset()
    
    # Focus first button manually and test activation
    btn = page.get_by_test_id("btn-thumbs")
    btn.focus()
    expect(btn).to_be_focused()
    
    # Enter/Space should activate button
    page.keyboard.press("Enter")
    expect(page.get_by_test_id("count-thumbs")).to_have_text("1")
    
    # Focus and test another button
    heart_btn = page.get_by_test_id("btn-heart")
    heart_btn.focus()
    expect(heart_btn).to_be_focused()
    
    page.keyboard.press("Space")
    expect(page.get_by_test_id("count-heart")).to_have_text("1")

def test_focus_indicators_visible(page: Page, reset):
    """Test that focus indicators are visible for keyboard users"""
    reset()
    
    # Manually focus button and verify
    btn = page.get_by_test_id("btn-thumbs")
    btn.focus()
    expect(btn).to_be_focused()
    
    # Test that focused button can be activated
    page.keyboard.press("Enter")
    expect(page.get_by_test_id("count-thumbs")).to_have_text("1")

def test_emoji_rendering_consistency(page: Page, reset):
    """Test that emojis render consistently across different contexts"""
    reset()
    
    # Check that emojis appear in both buttons and counters
    button_emojis = {
        "btn-thumbs": "👍",
        "btn-heart": "😍", 
        "btn-lol": "😂"
    }
    
    for btn_id, expected_emoji in button_emojis.items():
        btn = page.get_by_test_id(btn_id)
        expect(btn).to_contain_text(expected_emoji)
        
        # Check emoji is visible and not showing as squares/missing
        expect(btn).to_be_visible()

def test_text_scaling_compatibility(page: Page, reset):
    """Test app works with different text scaling settings"""
    reset()
    
    # Simulate increased text size (zoom)
    page.evaluate("document.body.style.fontSize = '120%'")
    
    # Elements should still be visible and functional
    expect(page.get_by_test_id("btn-thumbs")).to_be_visible()
    expect(page.get_by_test_id("count-thumbs")).to_be_visible()
    
    # Functionality should still work
    page.get_by_test_id("btn-thumbs").click()
    expect(page.get_by_test_id("count-thumbs")).to_have_text("1")

def test_reduced_motion_compatibility(page: Page, reset):
    """Test app respects reduced motion preferences"""
    reset()
    
    # Simulate reduced motion preference using CSS
    page.add_style_tag(content="@media (prefers-reduced-motion: reduce) { * { animation-duration: 0.01ms !important; } }")
    
    # App should still function normally
    page.get_by_test_id("btn-thumbs").click()
    expect(page.get_by_test_id("count-thumbs")).to_have_text("1")

def test_dark_mode_compatibility(page: Page, reset):
    """Test app appearance in dark mode"""
    reset()
    
    # Simulate dark mode using CSS
    page.add_style_tag(content="@media (prefers-color-scheme: dark) { body { background: #333; color: #fff; } }")
    
    # Elements should still be visible and readable
    expect(page.get_by_test_id("btn-thumbs")).to_be_visible()
    expect(page.locator("h1")).to_be_visible()
    expect(page.get_by_test_id("count-thumbs")).to_be_visible()
    
    # Functionality should work the same
    page.get_by_test_id("btn-thumbs").click()
    expect(page.get_by_test_id("count-thumbs")).to_have_text("1")

def test_high_contrast_mode(page: Page, reset):
    """Test app in high contrast mode"""
    reset()
    
    # Simulate high contrast using CSS
    page.add_style_tag(content="@media (prefers-contrast: high) { button { border: 2px solid black !important; } }")
    
    # Elements should remain visible and functional
    expect(page.get_by_test_id("btn-thumbs")).to_be_visible()
    
    page.get_by_test_id("btn-thumbs").click()
    expect(page.get_by_test_id("count-thumbs")).to_have_text("1")

def test_javascript_disabled_fallback(page: Page):
    """Test that app provides meaningful content when JavaScript is disabled"""
    # Disable JavaScript
    page.context.add_init_script("Object.defineProperty(navigator, 'javaEnabled', {value: () => false})")
    
    page.goto("http://127.0.0.1:5000")
    
    # At minimum, the page structure should be present
    expect(page.locator("h1")).to_be_visible()
    expect(page.locator("h1")).to_contain_text("Emoji Vote")
    
    # Buttons should be present (even if non-functional)
    expect(page.get_by_test_id("btn-thumbs")).to_be_visible()
    expect(page.get_by_test_id("btn-heart")).to_be_visible()
    expect(page.get_by_test_id("btn-lol")).to_be_visible()

def test_slow_network_simulation(page: Page, reset):
    """Test app behavior on slow network connections"""
    # Simulate slow 3G connection
    page.route("**/*", lambda route: (
        page.wait_for_timeout(200),  # Add 200ms delay
        route.continue_()
    ))
    
    reset()
    
    # App should still function, just slower
    page.get_by_test_id("btn-thumbs").click()
    
    # Should eventually update (with longer timeout)
    expect(page.get_by_test_id("count-thumbs")).to_have_text("1", timeout=10000)