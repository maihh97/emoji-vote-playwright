# Emoji Vote (Flask + Playwright)

A tiny app to learn Playwright end-to-end testing with Python. 

Documentation: https://playwright.dev/python/

## How to run this repo

```bash
python -python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install
```

## Test Suite Summary

This project includes comprehensive end-to-end tests covering functionality, accessibility, performance, error handling, and browser compatibility. All tests use Playwright for browser automation.

| Test Name | Description | Expected Result |
|-----------|-------------|-----------------|
| **Page Display Tests** | | |
| `test_docs_title` | Verify page title is correct | Page title should be "Emoji Vote" |
| `test_emoji_display` | Check emoji buttons are visible and have correct content | All three emoji buttons (👍, ❤️, 😂) should be visible |
| `test_emoji_count` | Verify vote counters display correctly | All counters should display count text |
| `test_counter_start` | Confirm counters start at zero after reset | All counters should show "0" |
| **Click Functionality Tests** | | |
| `test_click_increments_only_target` | Verify clicking a button increments only that counter | Only the clicked button's counter increases by 1 |
| **Visual Regression Tests** | | |
| `test_votes_section_visual` | Compare votes section visual appearance | Visual should match baseline screenshot |
| `test_counters_section_visual` | Compare counters section visual appearance | Visual should match baseline screenshot |
| **Persistence Tests** | | |
| `test_persistence_after_reload` | Test vote counts survive page reload | Counts should remain after browser reload |
| **Accessibility Tests** | | |
| `test_accessible_names` | Verify all interactive elements have accessible names | All buttons should have proper aria-labels or text |
| **Performance Tests** | | |
| `test_click_to_update_latency` | Measure UI update speed after click | Counter should update within 500ms |
| **Error Handling Tests** | | |
| `test_button_disabled_during_vote` | Test buttons show feedback during API calls | Buttons should be temporarily disabled during requests |
| `test_api_error_shows_message` | Test error messages appear when API fails | Error message should be displayed to user |
| `test_network_timeout_handling` | Test app behavior during network timeouts | App should handle timeouts gracefully |
| `test_malformed_json_response_handling` | Test handling of invalid JSON from backend | App should not crash on malformed responses |
| `test_error_message_clears_on_success` | Test error messages clear after successful operations | Error messages should disappear after successful vote |
| `test_rapid_clicking_prevention` | Test that app handles rapid clicking gracefully | App should prevent duplicate submissions |
| `test_server_unavailable_initialization` | Test app behavior when server is unavailable | App should show appropriate error state |
| **API Endpoint Tests** | | |
| `test_healthz_endpoint` | Test /healthz returns correct status | Should return 200 status with "ok" |
| `test_get_votes_endpoint_structure` | Test /api/votes returns correct JSON structure | Should return object with thumbs, heart, lol counts |
| `test_post_vote_valid_choices` | Test /api/vote with valid choices | Should accept thumbs, heart, lol and increment counters |
| `test_post_vote_invalid_choice` | Test /api/vote with invalid choice returns 400 | Should return 400 error for invalid choices |
| `test_post_vote_no_json_body` | Test /api/vote without request body | Should return 400 error |
| `test_post_vote_empty_json` | Test /api/vote with empty JSON body | Should return 400 error |
| `test_post_vote_malformed_json` | Test /api/vote with malformed JSON | Should return 400 error |
| `test_reset_endpoint` | Test /api/reset endpoint functionality | Should reset all counters to 0 |
| `test_vote_increments_correctly` | Test that votes increment by exactly 1 | Each vote should increase counter by exactly 1 |
| `test_concurrent_votes` | Test multiple concurrent vote requests | Should handle concurrent requests correctly |
| `test_http_methods_not_allowed` | Test that incorrect HTTP methods return appropriate errors | Should return 405 for unsupported methods |
| **Browser Compatibility Tests** | | |
| `test_responsive_design_viewports` | Test app works correctly across different viewport sizes | App should be functional on mobile, tablet, and desktop |
| `test_touch_friendly_buttons_mobile` | Test buttons are touch-friendly on mobile devices | Buttons should be easy to tap on mobile |
| `test_keyboard_navigation` | Test keyboard navigation and accessibility | App should be navigable using keyboard |
| `test_focus_indicators_visible` | Test focus indicators are visible for keyboard users | Elements should show focus states |
| `test_emoji_rendering_consistency` | Test emoji display consistency across viewports | Emojis should render consistently |
| `test_text_scaling_compatibility` | Test app works with increased text size | App should remain functional with 150% text scaling |
| `test_reduced_motion_compatibility` | Test app respects reduced motion preferences | App should function with reduced motion settings |
| `test_dark_mode_compatibility` | Test app works in dark mode | App should remain functional in dark color scheme |
| `test_high_contrast_mode` | Test app works in high contrast mode | App should remain functional in high contrast |
| `test_javascript_disabled_fallback` | Test graceful degradation without JavaScript | App should show appropriate message if JS disabled |
| `test_slow_network_simulation` | Test app performance on slow networks | App should remain responsive on slow connections |
| **Data Validation Tests** | | |
| `test_choice_parameter_validation` | Test API validates choice parameter correctly | Should accept valid choices, reject invalid ones |
| `test_whitespace_handling` | Test handling of whitespace in choice parameter | Should handle leading/trailing whitespace appropriately |
| `test_case_sensitivity` | Test choice parameter case sensitivity | Should handle uppercase/lowercase choices correctly |
| `test_unicode_handling` | Test handling of unicode characters in requests | Should reject unicode characters in choice parameter |
| `test_json_content_type_validation` | Test API validates JSON content type | Should require proper Content-Type header |
| `test_large_payload_handling` | Test handling of oversized request payloads | Should reject excessively large requests |
| `test_special_characters_rejected` | Test rejection of special characters | Should reject special characters in choice parameter |
| `test_frontend_input_validation` | Test frontend validates user input | Frontend should prevent invalid choices |
| `test_numeric_overflow_protection` | Test protection against numeric overflow | Should handle very large vote counts safely |

### Test Categories

- **55 total tests** across 10 test files
- **Page Display**: Core UI functionality and element visibility
- **API Endpoints**: Direct HTTP API testing (12 tests)
- **Browser Compatibility**: Cross-platform and accessibility testing (11 tests)
- **Data Validation**: Input validation and security (9 tests)
- **Error Handling**: Error scenarios and user feedback (7 tests)
- **Visual Regression**: Screenshot comparison testing (2 tests)
- **Performance**: Response time and efficiency (1 test)
- **Accessibility**: Screen reader and keyboard support (1 test)
- **Persistence**: Data persistence across page reloads (1 test)

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_api_endpoints.py -v

# Run with coverage
python -m pytest tests/ --cov=app
```