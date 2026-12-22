"""Optional smoke test. Start the local application before running."""

import csv
import json
import os
from pathlib import Path

from openpyxl import load_workbook
from playwright.sync_api import expect, sync_playwright


def run(browser):
    errors = []
    page = browser.new_page(viewport={"width": 1440, "height": 960})
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.set_default_timeout(9000)
    page.goto(os.getenv("URL", "http://127.0.0.1:8001"))
    expect(page.locator("#body tr")).to_have_count(8)
    page.locator("#before").click()
    expect(page.locator("#body tr").first).to_contain_text("SARA AHMED")
    page.locator("#after").click()
    expect(page.locator("#body tr").first).to_contain_text("Sara Ahmed")
    page.locator("#pick").set_input_files(
        [
            str(f)
            for f in sorted(
                (Path(__file__).resolve().parents[1] / "samples").glob("customers_*")
            )
        ]
    )
    expect(page.locator("#type")).to_have_text("Your files")
    page.locator("#mapping").click()
    expect(page.locator(".maprow")).to_have_count(18)
    page.locator("#save").click()
    expect(page.locator("dialog")).not_to_be_visible()
    first_name = page.locator("#body tr").first.locator("td").nth(3).inner_text()
    page.locator("#edit").click()
    page.locator(".editrow.item select").nth(1).select_option("upper")
    page.locator("#save").click()
    expect(page.locator("#body tr").first).to_contain_text(first_name.upper())
    page.locator("#duplicates").check()
    expect(page.locator("#decision")).to_contain_text("4 to remove")
    page.locator("#filter").select_option("remove")
    expect(page.locator("#body tr")).to_have_count(4)
    page.locator("#body tr").first.click()
    page.locator("#override").click()
    expect(page.locator("#decision")).to_contain_text("3 to remove")
    page.locator("#review").click()
    page.locator("#close").click()
    page.locator("#apply").click()
    assert page.locator("#confirm").is_disabled()
    page.locator("#approve").check()
    page.locator("#confirm").click()
    expect(page.locator(".downloads a")).to_have_count(4)
    for name in ["cleaned.csv", "cleaned.xlsx", "audit.csv", "report.json"]:
        with page.expect_download() as download:
            page.locator(f'a[href$="{name}"]').click()
        f = download.value.path()
        if name == "cleaned.csv":
            assert len(list(csv.reader(f.open(encoding="utf-8-sig")))) == 34
        if name == "cleaned.xlsx":
            with f.open("rb") as stream:
                assert load_workbook(stream).active.max_row == 34
        if name == "audit.csv":
            rows = list(csv.DictReader(f.open(encoding="utf-8-sig")))
            assert len({r["record"] for r in rows if r["action"] == "removed"}) == 3
            assert any(r["action"] == "kept by user" for r in rows)
        if name == "report.json":
            assert json.loads(f.read_bytes())["stats"]["remove"] == 3
    page.locator("#close").click()
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.locator("#edit").click()
    page.locator("#close").click()
    assert not errors, errors
    print("CleanData browser smoke test passed")


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=os.getenv("CHROMIUM_BIN"),
            args=["--disable-gpu", "--no-proxy-server"],
        )
        run(browser)
        browser.close()
