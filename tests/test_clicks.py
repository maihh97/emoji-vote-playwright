import pytest
from playwright.sync_api import Page

CASES = [
    ("btn-thumbs", "count-thumbs"),
    ("btn-heart",  "count-heart"),
    ("btn-lol",    "count-lol"),
]

@pytest.mark.parametrize("btn_id,count_id", CASES)
def test_click_increments_only_target(page: Page, reset, get_counts, btn_id, count_id):
    reset()
    before = get_counts()           # <-- FIX: no (page) here

    page.get_by_test_id(btn_id).click()

    after = get_counts()            # <-- FIX: no (page) here
    delta = tuple(a - b for a, b in zip(after, before))

    idx_map = {"count-thumbs": 0, "count-heart": 1, "count-lol": 2}
    target_idx = idx_map[count_id]

    assert delta[target_idx] == 1, f"{count_id} should increase by 1"