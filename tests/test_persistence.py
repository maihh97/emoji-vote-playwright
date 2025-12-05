from playwright.sync_api import Page

def test_persistence_after_reload(page: Page, reset, get_counts):
    reset()
    page.get_by_test_id("btn-thumbs").click()
    page.get_by_test_id("btn-heart").click()

    before_reload = get_counts()
    page.reload()
    after_reload = get_counts()

    assert after_reload == before_reload, "Counts should persist after reload in same server process"
