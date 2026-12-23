"""WEB-01 browser journey, run inside the pinned Playwright container.

journey.py BASE_URL SPKI_PIN. Prints one JSON record of what two isolated users
saw. The certificate is pinned by its public key; no other error is ignored.
"""
import json
import sys

from playwright.sync_api import expect, sync_playwright


def journey(browser, base, user, note, seen):
    context = browser.new_context()
    page = context.new_page()
    page.on("requestfailed", lambda r: seen["broken"].append([user, r.method, r.url.replace(base, ""), r.failure]))
    page.on("pageerror", lambda e: seen["errors"].append(str(e)))
    page.on("response", lambda r: seen["responses"].append(
        [user, r.request.method, r.url.replace(base, ""), r.status]))
    page.on("framenavigated", lambda f: seen["navigations"].append([user, f.url.replace(base, "")]))
    page.goto(f"{base}/app")
    expect(page.locator("#login")).to_be_visible()
    page.fill("#user", user)
    page.click("#login button")
    expect(page.locator("#who")).to_have_text(user)
    before = page.locator("#notes li").all_inner_texts()
    page.fill("#note", note)
    page.click("#add button")
    expect(page.locator("#notes li")).to_have_count(len(before) + 1)
    page.reload()
    expect(page.locator("#who")).to_have_text(user)
    expect(page.locator("#notes li")).to_have_count(len(before) + 1)
    seen["users"][user] = {"before": before, "after": page.locator("#notes li").all_inner_texts(),
                           "styled": page.locator("h1").evaluate("e => getComputedStyle(e).color")}
    return context, page


def main(base, pin):
    seen = {"broken": [], "errors": [], "responses": [], "navigations": [], "users": {}}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(args=[f"--ignore-certificate-errors-spki-list={pin}"])
        first, page = journey(browser, base, "alice", "O'Brien's goat", seen)
        second, other = journey(browser, base, "bob", "Zoë 山羊", seen)
        page.click("#logout")
        expect(page.locator("#login")).to_be_visible()
        page.reload()
        expect(page.locator("#login")).to_be_visible()
        seen["first_after_logout"] = page.evaluate(
            "fetch('/app/notes').then(async r => (await r.text(), r.status))")
        other.reload()
        expect(other.locator("#who")).to_have_text("bob")
        seen["second_cookie_count"] = len(second.cookies())
        seen["first_cookie_count"] = len(first.cookies())
        browser.close()
    print(json.dumps(seen))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
