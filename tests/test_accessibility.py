from playwright.sync_api import Page

def test_accessible_names(page: Page, reset):
    reset()
    assert page.get_by_role("button", name="Vote thumbs up").is_visible()
    assert page.get_by_role("button", name="Vote heart eyes").is_visible()
    assert page.get_by_role("button", name="Vote laugh").is_visible() 