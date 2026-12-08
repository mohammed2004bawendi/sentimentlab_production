"""Optional Playwright checks against a running local Streamlit instance."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

APP = Path(__file__).resolve().parents[1]
OUT = APP / ".test-artifacts"
PAGES = (
    "Genel Bakış", "Canlı Duygu Analizi", "Canlı Model Karşılaştırması",
    "Model Performansı", "Model Mimarileri", "Veri Seti ve Metodoloji",
)


def wait_for_idle(page):
    expect(page.get_by_test_id("stApp")).to_have_attribute("data-test-script-state", "notRunning")


def navigate(page, name, mobile):
    sidebar = page.get_by_test_id("stSidebar")
    button = sidebar.get_by_role("button", name=name, exact=True)
    expand = page.get_by_test_id("stExpandSidebarButton")
    if expand.is_visible():
        expand.click()
    assert button.evaluate("""el => {
        const icon = getComputedStyle(el, '::before');
        return parseFloat(icon.width) >= 16 && icon.maskImage.startsWith('url(');
    }""")
    button.click()
    expect(page.locator(".sl-heading h1")).to_have_text(name)
    if mobile:
        collapse = page.get_by_test_id("stSidebarCollapseButton")
        if collapse.is_visible():
            collapse.click()
    wait_for_idle(page)
    page.locator(".sl-heading").scroll_into_view_if_needed()
    expect(page.get_by_test_id("stException")).to_have_count(0)


def layout(page, width):
    result = page.evaluate("""() => {
        const main = document.querySelector('.stMain');
        const heading = document.querySelector('.sl-heading h1');
        const rect = heading.getBoundingClientRect();
        return {
            width: window.innerWidth,
            viewport: document.documentElement.clientWidth,
            documentWidth: document.documentElement.scrollWidth,
            mainClient: main.clientWidth,
            mainScroll: main.scrollWidth,
            headingWidth: rect.width,
            headingContent: heading.scrollWidth,
            headingHeight: rect.height,
        };
    }""")
    assert result["width"] == width, result
    assert result["documentWidth"] <= result["viewport"] + 2, result
    assert result["mainScroll"] <= result["mainClient"] + 2, result
    assert result["headingContent"] <= result["headingWidth"] + 2, result
    assert result["headingHeight"] > 20, result
    return result


def run():
    expect.set_options(timeout=30_000)
    url = os.environ.get("SENTIMENTLAB_TEST_URL", "http://127.0.0.1:8501")
    assert urlsplit(url).hostname in ("127.0.0.1", "localhost")
    OUT.mkdir(parents=True, exist_ok=True)
    evidence = {}
    with sync_playwright() as playwright:
        executable = os.environ.get("SENTIMENTLAB_TEST_CHROMIUM")
        browser = playwright.chromium.launch(headless=True, executable_path=executable)
        for width, height in ((1440, 960), (1024, 900), (390, 844)):
            context = browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
            page = context.new_page()
            page.set_default_timeout(30_000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(url, wait_until="domcontentloaded")
            expect(page.locator(".sl-heading h1")).to_have_text("Genel Bakış")
            wait_for_idle(page)
            observed = {}
            for name in PAGES:
                navigate(page, name, width < 600)
                observed[name] = layout(page, width)
                if name == "Genel Bakış":
                    page.locator(".st-key-panel_overview_chart .js-plotly-plot").wait_for(state="visible")
                    page.screenshot(path=OUT / f"overview-{width}.png", animations="disabled")
                elif name == "Canlı Duygu Analizi":
                    expect(page.get_by_role("button", name="TAPT-BERTürk", exact=True)).to_be_visible()
                    example = page.get_by_role("button", name="Olumlu örnek", exact=True)
                    example.focus()
                    page.keyboard.press("Tab")
                    page.keyboard.press("Shift+Tab")
                    expect(example).to_be_focused()
                    assert example.evaluate("el => getComputedStyle(el).outlineStyle") != "none"
                    example.press("Enter")
                    expect(page.get_by_role("textbox", name="Ürün yorumu")).not_to_have_value("")
                    wait_for_idle(page)
                    page.get_by_role("button", name="Analiz Et", exact=True).click()
                    expect(page.locator(".sl-result strong")).to_be_visible(timeout=60_000)
                    expect(page.get_by_role("progressbar")).to_have_count(3)
                    editor = page.locator(".st-key-panel_analysis_editor").bounding_box()
                    result = page.locator(".st-key-panel_analysis_result").bounding_box()
                    if width == 1440:
                        assert result["x"] > editor["x"] and abs(result["y"] - editor["y"]) < 4
                    if width == 390:
                        assert abs(result["x"] - editor["x"]) < 4 and result["y"] > editor["y"]
                    observed[name]["editor_and_result"] = "side by side" if result["x"] > editor["x"] + 5 else "stacked"
                    observed[name]["with_results"] = layout(page, width)
                    wait_for_idle(page)
                    if width == 390:
                        page.locator(".st-key-panel_analysis_result").evaluate("el => el.scrollIntoView({block:'center'})")
                    page.screenshot(path=OUT / f"analysis-{width}.png", animations="disabled")
                elif name == "Canlı Model Karşılaştırması":
                    page.get_by_role("button", name="Altı modeli seç", exact=True).click()
                    expect(page.get_by_text("6 / 6 model seçili", exact=True)).to_be_visible()
                    wait_for_idle(page)
                    page.get_by_role("button", name="Nötr örnek", exact=True).click()
                    expect(page.get_by_role("textbox", name="Ürün yorumu")).not_to_have_value("")
                    wait_for_idle(page)
                    page.get_by_role("button", name="Karşılaştır", exact=True).click()
                    try:
                        expect(page.locator(".sl-mini-result")).to_have_count(6, timeout=60_000)
                    except AssertionError:
                        print(page.locator(".stMain").inner_text()[-2500:], flush=True)
                        raise
                    observed[name]["with_results"] = layout(page, width)
                    page.get_by_text("Logaritmik ölçek", exact=True).click()
                    expect(page.get_by_text("Çıkarım (ms) · log ölçek", exact=True)).to_be_visible()
                elif name == "Model Performansı":
                    expect(page.locator(".js-plotly-plot")).to_have_count(4)
                elif name == "Model Mimarileri":
                    expect(page.locator(".sl-flow li")).to_have_count(6)
                else:
                    expect(page.locator(".js-plotly-plot")).to_have_count(2)
                print(f"PASS {width}px · {name}", flush=True)
            assert not errors, errors
            evidence[str(width)] = observed
            context.close()
        browser.close()
    (OUT / "responsive-results.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    run()
