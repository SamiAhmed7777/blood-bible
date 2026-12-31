import os
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    page = browser.new_page(offline=True,viewport={"width":360,"height":800})
    page.set_default_timeout(3000)
    page.goto(Path("Blood-Bible.html").resolve().as_uri())
    assert page.locator("#book option").count()==66
    assert page.locator("p").count()==31
    assert page.is_disabled("#prev")
    page.select_option("#book","19")
    page.select_option("#ch","119")
    assert page.locator("p").count()==176
    for q,n in [("John 14:16–21",6),("Acts 8:37",1),("John 14:31-32",0),
                ("1 John 1:1",1),("Revelation 22",21)]:
        page.fill("#q",q)
        page.press("#q","Enter")
        assert page.locator("p").count()==n,q
    assert page.is_disabled("#next")
    page.click("#prev")
    assert page.inner_text("h1")=="Revelation 21"
    page.fill("#q","In the beginning")
    page.press("#q","Enter")
    page.locator("article a").first.click()
    assert page.inner_text("h1")=="Genesis 1"
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    browser.close()
    print("Offline reader passed")
