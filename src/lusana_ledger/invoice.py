"""Build a branded invoice PDF from a business file and an invoice file.

Usage:
    ledger-invoice examples/business.example.json examples/invoice.example.json -o out/
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

PLACEHOLDER = re.compile(r"\{[a-z_]+\}")


@dataclass
class Totals:
    subtotal: float
    deposit: float
    balance: float


def totals(items: list[dict], deposit_percent: float) -> Totals:
    if not items:
        raise ValueError("An invoice needs at least one item.")
    sub = 0.0
    for i, item in enumerate(items, 1):
        if "unit_price" not in item or item["unit_price"] is None:
            raise ValueError(f"Item {i} ({item.get('description', '?')}) has no price. Never invent one: ask.")
        qty = item.get("qty", 1)
        if qty <= 0 or item["unit_price"] < 0:
            raise ValueError(f"Item {i} has a bad quantity or price.")
        sub += qty * item["unit_price"]
    dep = round(sub * deposit_percent / 100, 2)
    return Totals(round(sub, 2), dep, round(sub - dep, 2))


def order_number(fmt: str, seq: int, when: date) -> str:
    return fmt.format(year=when.year, month=f"{when.month:02d}", seq=seq)


def money(currency: str, value: float) -> str:
    return f"{currency} {value:,.2f}"


def file_name(event_name: str, event_date: date) -> str:
    safe = re.sub(r"[^\w\- ]", "", event_name).strip() or "Event"
    return f"{safe} {event_date.strftime('%B %Y')} - Invoice.pdf"


def build(business: dict, invoice: dict, out_dir: Path) -> Path:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    col = {k: colors.HexColor(v) for k, v in business["colours"].items()}
    cur = business.get("currency", "")
    inv_date = date.fromisoformat(invoice["date"])
    ev = invoice["event"]
    ev_date = date.fromisoformat(ev["date"])
    number = order_number(business["order_number_format"], invoice["sequence"], inv_date)
    t = totals(invoice["items"], business["deposit_percent"])
    terms = business["terms"].format(**business)
    if PLACEHOLDER.search(terms):
        raise ValueError("The payment terms still contain a {placeholder}.")

    body = ParagraphStyle("body", fontName="Helvetica", fontSize=9.5, leading=13, textColor=col["ink"])
    head = ParagraphStyle("head", parent=body, fontName="Helvetica-Bold", fontSize=10, textColor=col["dark_accent"])
    title = ParagraphStyle("title", parent=body, fontName="Helvetica-Bold", fontSize=26, leading=30)

    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / file_name(ev["name"], ev_date)
    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm, title=f"Invoice {number}")

    logo = business.get("logo")
    left = Image(logo, width=30 * mm, height=30 * mm, kind="proportional") if logo and Path(logo).exists() \
        else Paragraph(f"<b>{business['name']}</b>", head)
    header = Table([[left, Paragraph("INVOICE", title)],
                    ["", Paragraph(f"No. {number}<br/>Date: {inv_date:%d %B %Y}", body)]],
                   colWidths=[100 * mm, 74 * mm])
    header.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))

    contact = "<br/>".join(x for x in [business["name"], business.get("owner"), business.get("phone"),
                                       business.get("email"),
                                       f"Tax no. {business['tax_number']}" if business.get("tax_number") else ""] if x)
    parties = Table([[Paragraph("Invoice from", head), Paragraph("Invoice for", head)],
                     [Paragraph(contact, body), Paragraph(invoice["client"], body)]],
                    colWidths=[87 * mm, 87 * mm])
    parties.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))

    event = Paragraph(f"<b>Event:</b> {ev['name']}, {ev['venue']}, {ev_date:%d %B %Y}", body)

    rows = [["Item", "Qty", "Unit price", "Amount"]]
    for item in invoice["items"]:
        q = item.get("qty", 1)
        rows.append([Paragraph(item["description"], body), str(q), money(cur, item["unit_price"]),
                     money(cur, q * item["unit_price"])])
    rows += [["", "", "Subtotal", money(cur, t.subtotal)],
             ["", "", f"Deposit ({business['deposit_percent']}%)", money(cur, t.deposit)],
             ["", "", "Balance", money(cur, t.balance)]]
    n = len(invoice["items"])
    table = Table(rows, colWidths=[92 * mm, 14 * mm, 34 * mm, 34 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), col["ink"]), ("TEXTCOLOR", (0, 0), (-1, 0), col["paper"]),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, n), [colors.white, col["paper"]]),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"), ("LINEABOVE", (2, n + 1), (-1, n + 1), 0.8, col["accent"]),
        ("FONTNAME", (2, n + 3), (-1, n + 3), "Helvetica-Bold"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    b = business["bank"]
    bank = Paragraph(f"{b['bank_name']}<br/>Account name: {b['account_name']}<br/>Account no. {b['account_number']}"
                     f"<br/>Branch code: {b['branch_code']}<br/>Reference: {number}", body)

    doc.build([header, Spacer(1, 8 * mm), parties, Spacer(1, 6 * mm), event, Spacer(1, 5 * mm), table,
               Spacer(1, 8 * mm), Paragraph("Banking details", head), bank, Spacer(1, 5 * mm),
               Paragraph("Payment terms", head), Paragraph(terms, body)])
    return path


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Build a branded invoice PDF.")
    p.add_argument("business", type=Path)
    p.add_argument("invoice", type=Path)
    p.add_argument("-o", "--out", type=Path, default=Path("out"))
    a = p.parse_args(argv)
    path = build(json.loads(a.business.read_text()), json.loads(a.invoice.read_text()), a.out)
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
