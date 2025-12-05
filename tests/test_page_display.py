
from turtle import reset
from playwright.sync_api import Page, expect

BASE = "http://127.0.0.1:5000"

def test_docs_title(page: Page, goto):
    goto()
    # Web-first assertions auto-wait until the condition is met
    expect(page).to_have_title("Emoji Vote")
    
def test_emoji_display(page: Page, goto):
    goto()
    emoji_buttons = [
        ("btn-thumbs", "👍"),
        ("btn-heart", "😍"),
        ("btn-lol", "😂"),
    ]
    for test_id, emoji in emoji_buttons:
        btn = page.get_by_test_id(test_id)
        expect(btn).to_be_visible()
        expect(btn).to_contain_text(emoji)


def test_emoji_count(page: Page, goto):
    goto()
    emoji_counts = [
        "count-thumbs",
        "count-heart",
        "count-lol",
    ]
    for count_id in emoji_counts:
        count = page.get_by_test_id(count_id)
        expect(count).to_be_visible()
        
def test_counter_start(page:Page, reset):
    reset()
    expect(page.get_by_test_id("count-thumbs")).to_have_text("0")
    expect(page.get_by_test_id("count-heart")).to_have_text("0")
    expect(page.get_by_test_id("count-lol")).to_have_text("0")
