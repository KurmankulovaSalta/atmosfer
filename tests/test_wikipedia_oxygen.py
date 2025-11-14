import re
import os
from pathlib import Path
from playwright.sync_api import Page, expect


def _go_to_earth_article_via_search(page: Page) -> None:
    page.goto(
        "https://ru.wikipedia.org/wiki/%D0%97%D0%B0%D0%B3%D0%BB%D0%B0%D0%B2%D0%BD%D0%B0%D1%8F_%D1%81%D1%82%D1%80%D0%B0%D0%BD%D0%B8%D1%86%D0%B0",
        wait_until="domcontentloaded",
        timeout=60000,
    )
    page.wait_for_selector("#searchInput", timeout=60000)
    page.fill("#searchInput", "Земля")
    page.keyboard.press("Enter")
    page.wait_for_load_state("domcontentloaded", timeout=60000)
    # If we landed on search results, click the Земля article link
    if "/%D0%97%D0%B5%D0%BC%D0%BB%D1%8F" not in page.url:
        result_link = page.locator("a[href='/wiki/%D0%97%D0%B5%D0%BC%D0%BB%D1%8F']").first
        expect(result_link).to_be_visible(timeout=30000)
        result_link.click()
        page.wait_for_load_state("domcontentloaded", timeout=60000)
    # Now on Земля article, navigate to Атмосфера Земли
    expect(page).to_have_url(re.compile(r"/wiki/%D0%97%D0%B5%D0%BC%D0%BB%D1%8F"))
    atmos_link = page.locator("a[href='/wiki/%D0%90%D1%82%D0%BC%D0%BE%D1%81%D1%84%D0%B5%D1%80%D0%B0_%D0%97%D0%B5%D0%BC%D0%BB%D0%B8']").first
    expect(atmos_link).to_be_visible(timeout=30000)
    atmos_link.click()
    page.wait_for_selector("h1#firstHeading", timeout=60000)
    expect(page).to_have_url(
        re.compile(r"/wiki/%D0%90%D1%82%D0%BC%D0%BE%D1%81%D1%84%D0%B5%D1%80%D0%B0_%D0%97%D0%B5%D0%BC%D0%BB%D0%B8")
    )
    page.wait_for_selector("#mw-content-text", timeout=60000)


def test_oxygen_content_positive(page: Page) -> None:
    _go_to_earth_article_via_search(page)
    artifacts_dir = Path(__file__).parent / "artifacts"
    os.makedirs(artifacts_dir, exist_ok=True)
    html_path = artifacts_dir / "ru_atmosfera.html"
    img_path = artifacts_dir / "ru_atmosfera.png"
    html = page.content()
    html_path.write_text(html, encoding="utf-8")
    try:
        page.wait_for_timeout(500)
        page.screenshot(path=str(img_path), full_page=True, timeout=5000)
    except Exception:
        pass
    # Assert numeric value in the composition table row for Oxygen
    row = page.locator(
        "xpath=//tr[.//a[contains(@href,'/%D0%9A%D0%B8%D1%81%D0%BB%D0%BE%D1%80%D0%BE%D0%B4')]]"
    ).first
    expect(row).to_be_visible(timeout=30000)
    cells = row.locator("td")
    count = cells.count()
    assert count > 0
    found = False
    for i in range(count):
        t = cells.nth(i).inner_text().strip()
        if re.search(r"^\s*20[,.]9\d\s*%?\s*$", t):
            found = True
            break
    assert found, "Expected ~20.9x% value for Oxygen in composition table row"


def test_oxygen_content_negative_wrong_value_absent(page: Page) -> None:
    _go_to_earth_article_via_search(page)
    # Проверяем, что заведомо неверное значение не встречается в тексте (как видимый контент)
    wrong_pattern = re.compile(r"\b21\s*%\b")
    expect(page.get_by_text(wrong_pattern)).not_to_be_visible()
