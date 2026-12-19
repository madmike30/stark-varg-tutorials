"""Browser release check. Run against an isolated local preview or deployed Workshop URL."""
import argparse
from playwright.sync_api import sync_playwright


def verify(url):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(url + "?view=Torque+Finder&model=EX&q=oil+level+bolt")
        card = page.locator(".card").filter(has_text="Oil level bolt")
        card.get_by_text("Partial view.", exact=False).wait_for()
        assert card.locator("img").count() == 0
        card.get_by_role("button").click()
        page.get_by_text("This photo shows the filler only.", exact=False).wait_for()
        page.get_by_label("Zoom image").click()
        page.locator("dialog").get_by_text("Reference view only", exact=True).wait_for()
        page.goto(url + "?view=Torque+Finder&model=All+models")
        page.wait_for_selector(".card")
        expected = page.evaluate("""catalog.flatMap(i => i.guide.steps)
            .filter(s => s.torque_source === 'manual' && !s.disputed && s.torque_nm)
            .map(s => !!s.reference_view)""")
        assert len(expected) == page.locator(".card").count()
        for partial, card in zip(expected, page.locator(".card").all(), strict=True):
            assert card.locator("img").count() == (0 if partial else 1)
            assert card.locator(".notice").count() == int(partial)
        print(f"{len(expected)} torque entries, {sum(expected)} partial views withheld, zoom notice OK")
        browser.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", help="Workshop HTML URL without query parameters")
    verify(parser.parse_args().url)
