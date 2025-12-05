import os
import time
from playwright.sync_api import Page

THRESH_MS = float(os.environ.get("EMOJI_PERF_THRESHOLD_MS", "300"))

def _read_int(page: Page, test_id: str) -> int:
    return int(page.get_by_test_id(test_id).inner_text())

def test_click_to_update_latency(page: Page, reset):
    reset()
    # Measure latency for heart vote
    before = _read_int(page, "count-heart")
    start = time.perf_counter()

    page.get_by_test_id("btn-heart").click()

    # Wait until the counter increments
    page.wait_for_function(
        f"""() => {{
            const el = document.querySelector('[data-testid="count-heart"]');
            return el && parseInt(el.textContent, 10) >= {before + 1};
        }}""",
        timeout=THRESH_MS * 5
    )

    elapsed_ms = (time.perf_counter() - start) * 1000.0
