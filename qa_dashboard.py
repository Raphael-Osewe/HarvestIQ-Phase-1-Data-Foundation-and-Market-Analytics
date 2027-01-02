import argparse
import csv
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright


PAGES = [
    ("Home", "Home", "Turmeric Trading Dashboard"),
    ("R12 Purchase Price", "R12 Purchase", "Purchase Price Analysis"),
    ("R13 Buyer Sale Price", "R13 Buyer Sales", "Buyer Sale Price Analysis"),
    ("R14 Payment Delays", "R14 Payments", "Payment Delay Analysis"),
    ("R15 Market Trends", "R15 Market", "Turmeric Market Intelligence"),
    ("R16 Month-End Stock", "R16 Stock", "Month-End Stock Analysis"),
    ("R17 Holding Gain", "R17 Holding Gain", "Holding Gain Analysis"),
    ("R18 Old-Crop Stock", "R18 Old Crop", "Old-Crop Stock Analysis"),
    ("Data Quality & Run Logs", "Data Quality", "Data Quality & Run Logs"),
]

EXPECTED_GRID_ROWS = {
    "R12 Purchase Price": 537,
    "R13 Buyer Sale Price": 184,
    "R14 Payment Delays": 5,
    "R16 Month-End Stock": 756,
    "R18 Old-Crop Stock": 221,
}

EXPECTED_QUALITY_METRICS = {
    "Numeric Measurements": "1,354",
    "Recoverable from Remarks": "231",
    "Missing Measurements": "534",
    "Qualitative High": "357",
}

PHONE_PATTERN = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)")
SENSITIVE_HEADER_PATTERN = re.compile(
    r"\b(farmer|mobile|phone|contact|personal\s+name|buyer\s+name)\b",
    re.IGNORECASE,
)
APP_ERROR_PATTERN = re.compile(
    r"script execution error|application error|traceback \(most recent call last\)|"
    r"uncaught exception",
    re.IGNORECASE,
)
EMPTY_STATE_PATTERN = re.compile(
    r"data unavailable|no matching .*records|no market records available|"
    r"quality report not found|annual summary file unavailable",
    re.IGNORECASE,
)


def grid_details(page):
    details = []
    for frame in page.frames:
        grids = frame.locator('[role="grid"]')
        for index in range(grids.count()):
            grid = grids.nth(index)
            rowcount = grid.get_attribute("aria-rowcount")
            colcount = grid.get_attribute("aria-colcount")
            try:
                data_rows = max(int(rowcount) - 1, 0) if rowcount else None
            except ValueError:
                data_rows = None
            headers = grid.locator('[role="columnheader"]').all_text_contents()
            details.append(
                {
                    "data_rows": data_rows,
                    "columns": int(colcount) if colcount and colcount.isdigit() else None,
                    "sensitive_header": any(
                        SENSITIVE_HEADER_PATTERN.search(header or "")
                        for header in headers
                    ),
                    "phone_like_values": len(PHONE_PATTERN.findall(grid.inner_text())),
                }
            )
    return details


def metric_details(page):
    result = {}
    metrics = page.locator('[data-testid="stMetric"]')
    for index in range(metrics.count()):
        metric = metrics.nth(index)
        label = metric.locator('[data-testid="stMetricLabel"]').inner_text().strip()
        value = metric.locator('[data-testid="stMetricValue"]').inner_text().strip()
        if label:
            result[label] = value
    return result


def selected_period_caption(page):
    captions = page.locator(
        '[data-testid="stCaptionContainer"]:visible'
    ).all_text_contents()
    for caption in captions:
        normalized = re.sub(r"\s+", " ", caption).strip()
        if normalized.lower().startswith("showing reporting period"):
            return normalized
    return None


def market_source_summary(filename):
    source_path = Path(__file__).resolve().parent / "data" / "analytics" / "market" / filename
    with source_path.open("r", newline="", encoding="utf-8-sig") as source_file:
        rows = list(csv.DictReader(source_file))
    week_starts = [
        row["Week Start"]
        for row in rows
        if row.get("Week Start")
    ]
    return {
        "source_rows": len(rows),
        "unique_week_starts": len(set(week_starts)),
        "first_week_start": min(week_starts) if week_starts else None,
        "last_week_start": max(week_starts) if week_starts else None,
    }


def page_state(page, expected_heading):
    heading = page.locator("h1").first
    heading_text = heading.inner_text().strip() if heading.count() else ""
    body_text = page.locator("body").inner_text()
    grids = grid_details(page)
    charts = page.locator('[data-testid="stPlotlyChart"]:visible')
    chart_boxes = []
    for index in range(charts.count()):
        box = charts.nth(index).bounding_box()
        if box:
            chart_boxes.append(
                {"width": round(box["width"]), "height": round(box["height"])}
            )

    nav = page.locator('[data-testid="stRadio"]').first
    nav_box = nav.bounding_box() if nav.count() else None
    nav_clipped_labels = []
    if nav_box:
        for label in nav.locator("label").all():
            label_text = label.inner_text().strip()
            label_box = label.bounding_box()
            if label_text and label_box and (
                label_box["x"] < nav_box["x"] - 1
                or label_box["x"] + label_box["width"]
                > nav_box["x"] + nav_box["width"] + 1
            ):
                nav_clipped_labels.append(label_text)
    nav_scroll_info = (
        nav.evaluate(
            "(el) => { const group = el.querySelector('[role=\"radiogroup\"]'); "
            "return {scrollWidth: group.scrollWidth, clientWidth: group.clientWidth, "
            "overflowX: getComputedStyle(group).overflowX, "
            "flexWrap: getComputedStyle(group).flexWrap}; }"
        )
        if nav.count()
        else None
    )
    heading_box = heading.bounding_box() if heading.count() else None
    nav_heading_overlap = False
    if nav_box and heading_box:
        nav_heading_overlap = (
            nav_box["x"] < heading_box["x"] + heading_box["width"]
            and nav_box["x"] + nav_box["width"] > heading_box["x"]
            and nav_box["y"] < heading_box["y"] + heading_box["height"]
            and nav_box["y"] + nav_box["height"] > heading_box["y"]
        )

    dimensions = page.evaluate(
        "() => ({"
        "width: document.documentElement.clientWidth,"
        "documentWidth: document.documentElement.scrollWidth,"
        "bodyWidth: document.body.scrollWidth"
        "})"
    )
    metrics = metric_details(page)
    dataframe_count = page.locator('[data-testid="stDataFrame"]:visible').count()
    table_count = page.locator('[data-testid="stTable"]:visible').count()
    phone_count = len(PHONE_PATTERN.findall(body_text)) + sum(
        grid["phone_like_values"] for grid in grids
    )
    sensitive_headers = any(grid["sensitive_header"] for grid in grids)

    return {
        "heading": heading_text,
        "heading_matches": heading_text == expected_heading,
        "description_visible": page.locator(
            '[data-testid="stCaptionContainer"]:visible'
        ).count()
        > 0,
        "metrics": metrics,
        "chart_count": charts.count(),
        "chart_sizes": chart_boxes,
        "charts_rendered_and_sized": (
            charts.count() == len(chart_boxes)
            and all(
                box["width"] >= 250 and box["height"] >= 200
                for box in chart_boxes
            )
        ),
        "dataframe_count": dataframe_count,
        "table_count": table_count,
        "grid_data_rows": [grid["data_rows"] for grid in grids],
        "grid_column_counts": [grid["columns"] for grid in grids],
        "filter_control_count": sum(
            page.locator(f'[data-testid="{test_id}"]:visible').count()
            for test_id in (
                "stSelectbox",
                "stMultiSelect",
                "stSlider",
                "stDateInput",
                "stCheckbox",
                "stRadio",
            )
        ),
        "empty_state_messages": len(EMPTY_STATE_PATTERN.findall(body_text)),
        "application_exception_visible": bool(APP_ERROR_PATTERN.search(body_text)),
        "horizontal_overflow": (
            dimensions["documentWidth"] > dimensions["width"] + 1
            or dimensions["bodyWidth"] > dimensions["width"] + 1
        ),
        "viewport_width": dimensions["width"],
        "document_width": dimensions["documentWidth"],
        "nav_heading_overlap": nav_heading_overlap,
        "nav_clipped_labels": nav_clipped_labels,
        "nav_scroll_info": nav_scroll_info,
        "phone_like_value_count": phone_count,
        "sensitive_table_header_detected": sensitive_headers,
    }


def attach_browser_diagnostics(page, active_page, report):
    page.on(
        "console",
        lambda message: report["console_errors"].append(
            {"page": active_page["name"], "type": message.type}
        )
        if message.type == "error"
        else None,
    )
    page.on(
        "pageerror",
        lambda error: report["page_exceptions"].append(
            {"page": active_page["name"], "type": type(error).__name__}
        ),
    )
    page.on(
        "requestfailed",
        lambda request: report["failed_requests"].append(
            {
                "page": active_page["name"],
                "method": request.method,
                "path": urlsplit(request.url).path,
                "failure": request.failure,
            }
        ),
    )
    page.on(
        "response",
        lambda response: report["http_errors"].append(
            {
                "page": active_page["name"],
                "status": response.status,
                "path": urlsplit(response.url).path,
            }
        )
        if response.status >= 400
        else None,
    )


def click_navigation(page, label, expected_heading, active_page):
    active_page["name"] = label
    page.locator('[data-testid="stRadio"]').first.get_by_text(
        label, exact=True
    ).click(timeout=10000)
    page.get_by_role("heading", name=expected_heading, exact=True).wait_for(
        state="visible", timeout=25000
    )
    page.wait_for_timeout(900)


def interact_with_safe_filter(page, label):
    selectboxes = page.locator('[data-testid="stSelectbox"]:visible')
    if selectboxes.count():
        textbox = selectboxes.first.locator("input").first
        if textbox.count() and not textbox.is_disabled():
            textbox.click()
            textbox.press("ArrowDown")
            textbox.press("Enter")
            page.wait_for_timeout(900)
            return "Changed the first visible selectbox; no form was submitted."

    if label == "Data Quality & Run Logs":
        expander = page.get_by_text(
            "View complete monthly validation audit", exact=True
        )
        if expander.count():
            expander.click()
            page.wait_for_timeout(500)
            opened = page.get_by_text(
                "Full pipeline output, including unique failed rows", exact=False
            ).is_visible()
            return f"Opened read-only audit expander: {opened}."
    return "No safe filter control was available to change."


def check_chart_tooltip_privacy(page, chart_index):
    chart = page.locator('[data-testid="stPlotlyChart"]').nth(chart_index)
    point = chart.locator(".point").first
    if not point.count():
        return {"point_available": False}
    point.hover(force=True, timeout=5000)
    page.wait_for_timeout(350)
    tooltip_text = " ".join(page.locator(".hoverlayer").all_text_contents())
    return {
        "point_available": True,
        "tooltip_visible": bool(tooltip_text.strip()),
        "phone_like_value_count": len(PHONE_PATTERN.findall(tooltip_text)),
        "sensitive_terms_detected": bool(
            SENSITIVE_HEADER_PATTERN.search(tooltip_text)
        ),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Read-only Playwright QA for the local HarvestIQ Streamlit dashboard."
    )
    parser.add_argument("--port", type=int, choices=(8501, 8502), default=8501)
    args = parser.parse_args()
    base_url = f"http://127.0.0.1:{args.port}"
    screenshot_dir = Path(__file__).resolve().parent / "qa_screenshots"
    screenshot_dir.mkdir(exist_ok=True)

    report = {
        "base_url": base_url,
        "desktop": {},
        "mobile": {},
        "data_accuracy": {},
        "privacy": {
            "phone_like_value_count": 0,
            "sensitive_table_header_detected": False,
            "chart_tooltips": {},
            "screenshots_skipped_for_phone_like_values": [],
        },
        "caveats": {},
        "console_errors": [],
        "page_exceptions": [],
        "failed_requests": [],
        "http_errors": [],
    }
    erode_source = market_source_summary("erode_weekly.csv")
    nizamabad_source = market_source_summary("nizamabad_weekly.csv")
    report["data_accuracy"]["Erode weekly market source rows"] = {
        "expected": 100,
        "observed": erode_source["source_rows"],
        "matches": erode_source["source_rows"] == 100,
        "unique_week_starts": erode_source["unique_week_starts"],
    }
    report["data_accuracy"]["Nizamabad weekly market source rows"] = {
        "expected": 106,
        "observed": nizamabad_source["source_rows"],
        "matches": nizamabad_source["source_rows"] == 106,
        "unique_week_starts": nizamabad_source["unique_week_starts"],
    }
    active_page = {"name": "startup"}
    screenshots = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        desktop = browser.new_page(viewport={"width": 1440, "height": 1100})
        attach_browser_diagnostics(desktop, active_page, report)
        response = desktop.goto(
            base_url, wait_until="domcontentloaded", timeout=30000
        )
        if not response or response.status != 200:
            raise RuntimeError(
                f"Local dashboard did not return HTTP 200 at {base_url}."
            )
        desktop.wait_for_selector("h1", timeout=30000)
        desktop.wait_for_timeout(1500)
        report["http_status"] = response.status
        report["browser_title"] = desktop.title()

        for index, (name, nav_label, expected_heading) in enumerate(PAGES, start=1):
            try:
                click_navigation(desktop, nav_label, expected_heading, active_page)
                state = page_state(desktop, expected_heading)
                state["status"] = (
                    "PASS"
                    if state["heading_matches"]
                    and not state["application_exception_visible"]
                    and state["empty_state_messages"] == 0
                    and state["charts_rendered_and_sized"]
                    else "FAIL"
                )

                report["privacy"]["phone_like_value_count"] += state[
                    "phone_like_value_count"
                ]
                report["privacy"]["sensitive_table_header_detected"] = (
                    report["privacy"]["sensitive_table_header_detected"]
                    or state["sensitive_table_header_detected"]
                )

                if state["phone_like_value_count"]:
                    report["privacy"]["screenshots_skipped_for_phone_like_values"].append(
                        name
                    )
                else:
                    screenshot_path = screenshot_dir / (
                        f"{index:02d}-{re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')}.png"
                    )
                    masks = desktop.locator(
                        '[data-testid="stDataFrame"], [data-testid="stTable"]'
                    )
                    screenshot_options = {
                        "path": str(screenshot_path),
                        "full_page": True,
                        "animations": "disabled",
                    }
                    if masks.count():
                        screenshot_options["mask"] = [masks]
                        screenshot_options["mask_color"] = "#777777"
                    log_blocks = desktop.locator("pre:visible")
                    if log_blocks.count():
                        screenshot_options["mask"] = screenshot_options.get(
                            "mask", []
                        ) + [log_blocks]
                    desktop.screenshot(**screenshot_options)
                    screenshots.append(str(screenshot_path))
                    state["screenshot"] = str(screenshot_path)

                report["desktop"][name] = state

                if name == "Home":
                    report["caveats"]["Home blank filter panel removed"] = (
                        desktop.locator(".hq-filter-panel").count() == 0
                    )

                if name in EXPECTED_GRID_ROWS:
                    rows = state["grid_data_rows"]
                    observed = max((row for row in rows if row is not None), default=None)
                    report["data_accuracy"][name] = {
                        "expected_rows": EXPECTED_GRID_ROWS[name],
                        "observed_grid_rows": observed,
                        "matches": observed == EXPECTED_GRID_ROWS[name],
                    }

                if name == "R14 Payment Delays":
                    report["data_accuracy"]["R14 buyer groups"] = {
                        "expected": "5",
                        "observed": state["metrics"].get("Buyer Groups"),
                        "matches": state["metrics"].get("Buyer Groups") == "5",
                    }
                    report["privacy"]["chart_tooltips"][name] = (
                        check_chart_tooltip_privacy(desktop, 0)
                    )

                if name == "R13 Buyer Sale Price":
                    report["privacy"]["chart_tooltips"][name] = (
                        check_chart_tooltip_privacy(desktop, 1)
                    )

                if name == "R16 Month-End Stock":
                    report["data_accuracy"]["R16 Stock Records metric"] = {
                        "expected": "756",
                        "observed": state["metrics"].get("Stock Records"),
                        "matches": state["metrics"].get("Stock Records") == "756",
                    }
                    closing_stock = state["metrics"].get(
                        "Total Closing Stock", ""
                    )
                    page_text = re.sub(
                        r"\s+", " ", desktop.locator("body").inner_text()
                    )
                    negative_total = closing_stock.startswith("-")
                    report["caveats"]["R16 negative closing-stock total"] = {
                        "observed": closing_stock,
                        "negative": negative_total,
                        "model_output_caveat_visible": (
                            "assumes zero opening stock" in page_text
                            and "verified physical count" in page_text
                        ),
                        "reconciliation_warning_visible": (
                            "filtered stock records have negative closing stock "
                            "and require reconciliation" in page_text.lower()
                            and "values are retained without adjustment" in page_text.lower()
                        ),
                    }
                    if negative_total:
                        state["status"] = "WARNING"

                if name == "R18 Old-Crop Stock":
                    report["data_accuracy"]["R18 Stock Records metric"] = {
                        "expected": "221",
                        "observed": state["metrics"].get("Stock Records"),
                        "matches": state["metrics"].get("Stock Records") == "221",
                    }
                    page_text = re.sub(
                        r"\s+", " ", desktop.locator("body").inner_text()
                    )
                    negative_rows = re.search(
                        r"(\d+) filtered old-crop stock records have negative closing stock",
                        page_text,
                        re.IGNORECASE,
                    )
                    report["caveats"]["R18 negative stock notice"] = {
                        "negative_records": (
                            int(negative_rows.group(1))
                            if negative_rows
                            else None
                        ),
                        "warning_visible": negative_rows is not None,
                    }
                    if negative_rows:
                        state["status"] = "WARNING"

                if name == "R15 Market Trends":
                    body = re.sub(r"\s+", " ", desktop.locator("body").inner_text())
                    erode_display_rows = max(
                        (row for row in state["grid_data_rows"] if row is not None),
                        default=None,
                    )
                    report["data_accuracy"]["Erode grouped weeks displayed"] = {
                        "expected": erode_source["unique_week_starts"],
                        "observed": erode_display_rows,
                        "matches": erode_display_rows
                        == erode_source["unique_week_starts"],
                    }
                    report["caveats"]["R15 Erode coverage disclosed"] = bool(
                        re.search(
                            r"coverage: Erode observations are available from "
                            r"25 March 2026 to 30 November 2026",
                            body,
                            re.IGNORECASE,
                        )
                    )
                    before_market_switch = re.sub(
                        r"\s+",
                        " ",
                        desktop.locator('[data-testid="stDateInput"]').inner_text(),
                    )
                    before_caption = selected_period_caption(desktop)

                    market_radio = desktop.locator(
                        '[data-testid="stRadio"]'
                    ).nth(1)
                    market_radio.get_by_text("Nizamabad", exact=True).click()
                    desktop.wait_for_timeout(1000)
                    nizamabad_grids = grid_details(desktop)
                    nizamabad_rows = [
                        grid["data_rows"]
                        for grid in nizamabad_grids
                        if grid["data_rows"] is not None
                    ]
                    nizamabad_display_rows = max(nizamabad_rows, default=None)
                    after_market_switch = re.sub(
                        r"\s+",
                        " ",
                        desktop.locator('[data-testid="stDateInput"]').inner_text(),
                    )
                    nizamabad_caption = selected_period_caption(desktop)
                    nizamabad_state = page_state(
                        desktop, "Turmeric Market Intelligence"
                    )
                    report["data_accuracy"]["Nizamabad grouped weeks displayed"] = {
                        "expected": nizamabad_source["unique_week_starts"],
                        "observed": nizamabad_display_rows,
                        "matches": nizamabad_display_rows
                        == nizamabad_source["unique_week_starts"],
                    }
                    report["data_accuracy"]["R15 Nizamabad dashboard consistency"] = {
                        "weekly_rows_match_source_week_starts": (
                            nizamabad_display_rows
                            == nizamabad_source["unique_week_starts"]
                        ),
                        "charts_rendered": nizamabad_state["chart_count"] == 3,
                        "weekly_table_present": nizamabad_state["dataframe_count"] == 2,
                        "kpi_present": bool(
                            nizamabad_state["metrics"].get("Total Arrivals")
                        ),
                        "selected_period_caption": nizamabad_caption,
                    }
                    report["caveats"]["R15 date range after switching market"] = {
                        "erode_date_filter": before_market_switch,
                        "nizamabad_date_filter": after_market_switch,
                        "unchanged": before_market_switch == after_market_switch,
                        "nizamabad_start_week": nizamabad_source["first_week_start"],
                        "erode_period_caption": before_caption,
                        "nizamabad_period_caption": nizamabad_caption,
                        "all_nizamabad_weeks_included": (
                            nizamabad_display_rows
                            == nizamabad_source["unique_week_starts"]
                        ),
                    }
                    if not report["data_accuracy"][
                        "Nizamabad grouped weeks displayed"
                    ]["matches"]:
                        state["status"] = "WARNING"

                    market_radio.get_by_text("Erode", exact=True).click()
                    desktop.wait_for_timeout(1200)
                    erode_return_range = re.sub(
                        r"\s+",
                        " ",
                        desktop.locator('[data-testid="stDateInput"]').inner_text(),
                    )
                    erode_return_caption = selected_period_caption(desktop)
                    erode_return_rows = [
                        grid["data_rows"]
                        for grid in grid_details(desktop)
                        if grid["data_rows"] is not None
                    ]

                    market_radio.get_by_text("Nizamabad", exact=True).click()
                    desktop.wait_for_timeout(1200)
                    nizamabad_return_range = re.sub(
                        r"\s+",
                        " ",
                        desktop.locator('[data-testid="stDateInput"]').inner_text(),
                    )
                    nizamabad_return_caption = selected_period_caption(desktop)
                    nizamabad_return_rows = [
                        grid["data_rows"]
                        for grid in grid_details(desktop)
                        if grid["data_rows"] is not None
                    ]
                    report["caveats"]["R15 Erode-Nizamabad-Erode round trip"] = {
                        "erode_range_restored": (
                            erode_return_range == before_market_switch
                        ),
                        "erode_caption_restored": (
                            erode_return_caption == before_caption
                        ),
                        "nizamabad_full_period_restored": (
                            "2025 / 12 / 01" in nizamabad_return_range
                            and max(nizamabad_return_rows, default=None)
                            == nizamabad_source["unique_week_starts"]
                        ),
                        "nizamabad_caption_restored": (
                            nizamabad_return_caption == nizamabad_caption
                        ),
                        "nizamabad_reporting_period": nizamabad_return_range,
                        "nizamabad_caption": nizamabad_return_caption,
                    }

                    alternate_screenshot = screenshot_dir / "05-r15-nizamabad.png"
                    nizamabad_masks = desktop.locator(
                        '[data-testid="stDataFrame"], [data-testid="stTable"]'
                    )
                    nizamabad_screenshot_masks = (
                        [nizamabad_masks] if nizamabad_masks.count() else []
                    )
                    nizamabad_logs = desktop.locator("pre:visible")
                    if nizamabad_logs.count():
                        nizamabad_screenshot_masks.append(nizamabad_logs)
                    desktop.screenshot(
                        path=str(alternate_screenshot),
                        full_page=True,
                        animations="disabled",
                        mask=nizamabad_screenshot_masks,
                        mask_color="#777777",
                    )
                    screenshots.append(str(alternate_screenshot))
                    report["desktop"][name]["nizamabad_grid_data_rows"] = (
                        [grid["data_rows"] for grid in nizamabad_grids]
                    )

                    date_picker = desktop.locator('[data-testid="stDateInput"]')
                    date_picker.get_by_role(
                        "button", name="Choose date range"
                    ).click()
                    date_dialog = desktop.locator('[role="dialog"]')
                    date_dialog.get_by_role(
                        "button", name="Next month"
                    ).click()
                    january_first = date_dialog.locator(
                        '[role="gridcell"]'
                    ).filter(has_text=re.compile(r"^\s*1\s*$"))
                    if not january_first.count():
                        raise RuntimeError(
                            "January 1 was not available in the R15 date picker."
                        )
                    january_first.first.click()
                    date_dialog = desktop.locator('[role="dialog"]')
                    date_dialog.get_by_role(
                        "button", name="Next month"
                    ).click()
                    february_twenty_eighth = date_dialog.locator(
                        '[role="gridcell"]'
                    ).filter(has_text=re.compile(r"^\s*28\s*$"))
                    if not february_twenty_eighth.count():
                        raise RuntimeError(
                            "February 28 was not available in the R15 date picker."
                        )
                    february_twenty_eighth.first.click()
                    desktop.wait_for_timeout(1200)
                    manual_date_inputs = desktop.locator(
                        '[data-testid="stDateInput"] input[type="date"]'
                    )
                    manual_dates = [
                        manual_date_inputs.nth(index).input_value()
                        for index in range(manual_date_inputs.count())
                    ]
                    manual_caption = selected_period_caption(desktop)
                    manual_grids = [
                        grid["data_rows"]
                        for grid in grid_details(desktop)
                        if grid["data_rows"] is not None
                    ]
                    manual_metrics = metric_details(desktop)
                    manual_state = page_state(
                        desktop, "Turmeric Market Intelligence"
                    )
                    manual_metric_changed = (
                        manual_metrics.get("Total Arrivals")
                        != nizamabad_state["metrics"].get("Total Arrivals")
                    )
                    manual_range_matches = (
                        manual_dates == ["2026-01-01", "2026-02-28"]
                        and manual_caption
                        == "Showing reporting period 01 Jan 2026 – 28 Feb 2026."
                    )
                    report["data_accuracy"][
                        "R15 manual date range updates dashboard"
                    ] = {
                        "selected_dates": manual_dates,
                        "selected_period_caption": manual_caption,
                        "weekly_rows": max(manual_grids, default=None),
                        "charts_rendered": manual_state["chart_count"] == 3,
                        "weekly_table_present": manual_state["dataframe_count"] == 2,
                        "kpi_changed_for_range": manual_metric_changed,
                        "matches": (
                            manual_range_matches
                            and max(manual_grids, default=None) == 8
                            and manual_state["chart_count"] == 3
                            and manual_state["dataframe_count"] == 2
                            and manual_metric_changed
                        ),
                    }
                    manual_screenshot = (
                        screenshot_dir / "05-r15-nizamabad-manual-range.png"
                    )
                    desktop.screenshot(
                        path=str(manual_screenshot),
                        full_page=True,
                        animations="disabled",
                        mask=nizamabad_screenshot_masks,
                        mask_color="#777777",
                    )
                    screenshots.append(str(manual_screenshot))
                    if not report["data_accuracy"][
                        "R15 manual date range updates dashboard"
                    ]["matches"]:
                        state["status"] = "FAIL"

                if name == "R17 Holding Gain":
                    text = re.sub(r"\s+", " ", desktop.locator("body").inner_text())
                    report["caveats"]["R17 benchmark and FIFO blocker disclosed"] = (
                        "historical Erode benchmark prices are unavailable" in text
                        and "FIFO matching are available" in text
                    )

                if name == "Data Quality & Run Logs":
                    metrics = state["metrics"]
                    report["data_accuracy"]["CURCUMIN quality metrics"] = {
                        label: {
                            "expected": expected,
                            "observed": metrics.get(label),
                            "matches": metrics.get(label) == expected,
                        }
                        for label, expected in EXPECTED_QUALITY_METRICS.items()
                    }
                    text = re.sub(r"\s+", " ", desktop.locator("body").inner_text())
                    issue_notice = re.search(
                        r"(\d+) monthly files have validation issues requiring review",
                        text,
                        re.IGNORECASE,
                    )
                    report["caveats"]["monthly validation issues shown as issues"] = {
                        "notice_visible": issue_notice is not None,
                        "affected_months": (
                            int(issue_notice.group(1)) if issue_notice else None
                        ),
                        "not_reported_as_all_pass": (
                            issue_notice is not None
                            and "All monthly files report PASS." not in text
                        ),
                    }

                state["filter_interaction"] = interact_with_safe_filter(
                    desktop, name
                )
                post_interaction_state = page_state(desktop, expected_heading)
                report["privacy"]["phone_like_value_count"] += max(
                    0,
                    post_interaction_state["phone_like_value_count"]
                    - state["phone_like_value_count"],
                )
                report["privacy"]["sensitive_table_header_detected"] = (
                    report["privacy"]["sensitive_table_header_detected"]
                    or post_interaction_state[
                        "sensitive_table_header_detected"
                    ]
                )
                state["after_interaction"] = {
                    "chart_count": post_interaction_state["chart_count"],
                    "dataframe_count": post_interaction_state["dataframe_count"],
                    "empty_state_messages": post_interaction_state[
                        "empty_state_messages"
                    ],
                    "application_exception_visible": post_interaction_state[
                        "application_exception_visible"
                    ],
                }
                if post_interaction_state["application_exception_visible"]:
                    state["status"] = "FAIL"
            except PlaywrightTimeoutError as error:
                report["desktop"][name] = {
                    "status": "FAIL",
                    "failure_type": type(error).__name__,
                    "expected_heading": expected_heading,
                }

        mobile = browser.new_page(viewport={"width": 390, "height": 844})
        attach_browser_diagnostics(mobile, active_page, report)
        mobile_response = mobile.goto(
            base_url, wait_until="domcontentloaded", timeout=30000
        )
        if not mobile_response or mobile_response.status != 200:
            raise RuntimeError(
                f"Local dashboard did not return HTTP 200 at mobile viewport."
            )
        mobile.wait_for_selector("h1", timeout=30000)
        mobile.wait_for_timeout(1000)

        for name, nav_label, expected_heading in PAGES:
            try:
                click_navigation(mobile, nav_label, expected_heading, active_page)
                state = page_state(mobile, expected_heading)
                state["status"] = (
                    "PASS"
                    if state["heading_matches"]
                    and not state["application_exception_visible"]
                    and state["empty_state_messages"] == 0
                    and state["charts_rendered_and_sized"]
                    else "FAIL"
                )
                if state["nav_clipped_labels"]:
                    state["status"] = "WARNING"
                report["mobile"][name] = state
                if name == "Home" and not state["phone_like_value_count"]:
                    screenshot_path = screenshot_dir / "mobile-home.png"
                    mobile.screenshot(
                        path=str(screenshot_path),
                        full_page=True,
                        animations="disabled",
                    )
                    screenshots.append(str(screenshot_path))
                    report["mobile"][name]["screenshot"] = str(screenshot_path)
                report["privacy"]["phone_like_value_count"] += state[
                    "phone_like_value_count"
                ]
                report["privacy"]["sensitive_table_header_detected"] = (
                    report["privacy"]["sensitive_table_header_detected"]
                    or state["sensitive_table_header_detected"]
                )
            except PlaywrightTimeoutError as error:
                report["mobile"][name] = {
                    "status": "FAIL",
                    "failure_type": type(error).__name__,
                    "expected_heading": expected_heading,
                }

        browser.close()

    report["screenshots"] = screenshots
    print(json.dumps(report, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
