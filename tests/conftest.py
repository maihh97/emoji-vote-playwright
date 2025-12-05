import os
import pytest
from playwright.sync_api import Page

import sys
from pathlib import Path

TESTS_DIR = Path(__file__).parent.resolve()
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

# Base URL of your app (override via env: EMOJI_BASE_URL)
DEFAULT_BASE_URL = os.environ.get("EMOJI_BASE_URL", "http://127.0.0.1:5000")
# Default timeout (ms) for page operations and assertions (override via env)
DEFAULT_TIMEOUT_MS = int(os.environ.get("EXPECT_TIMEOUT_MS", "5000"))

@pytest.fixture(scope="session")
def base_url():
    """Base URL of the app under test."""
    return DEFAULT_BASE_URL

@pytest.fixture(autouse=True)
def set_default_timeouts(page: Page):
    """
    Set default timeouts on every test page.
    In Python, use page.set_default_timeout / set_default_navigation_timeout,
    not expect.set_timeout (which exists only in the JS runner).
    """
    page.set_default_timeout(DEFAULT_TIMEOUT_MS)
    page.set_default_navigation_timeout(DEFAULT_TIMEOUT_MS)

@pytest.fixture
def goto(page: Page, base_url):
    """Navigate to a path on the app."""
    def _goto(path="/"):
        page.goto(f"{base_url}{path}", wait_until="domcontentloaded")
    return _goto

@pytest.fixture
def reset(page: Page, goto):
    """
    Reset counters to zero via UI to ensure deterministic start.
    Requires a Reset button with data-testid='btn-reset'.
    """
    def _reset():
        goto("/")
        page.get_by_test_id("btn-reset").click()
    return _reset

@pytest.fixture
def get_counts(page: Page):
    """Read counters (thumbs, heart, lol) as integers."""
    def _get():
        t = int(page.get_by_test_id("count-thumbs").inner_text())
        h = int(page.get_by_test_id("count-heart").inner_text())
        l = int(page.get_by_test_id("count-lol").inner_text())
        return t, h, l
    return _get

@pytest.fixture
def api_base_url():
    """Base URL for API testing."""
    return "http://127.0.0.1:5000"