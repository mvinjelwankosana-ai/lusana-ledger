import json
from datetime import date
from pathlib import Path

import pytest

from lusana_ledger.invoice import build, file_name, order_number, totals

EX = Path(__file__).parent.parent / "examples"


def test_totals_and_deposit():
    t = totals([{"description": "a", "qty": 2, "unit_price": 100}, {"description": "b", "unit_price": 50}], 50)
    assert (t.subtotal, t.deposit, t.balance) == (250, 125, 125)


def test_missing_price_is_refused():
    with pytest.raises(ValueError, match="Never invent"):
        totals([{"description": "Smoke machine", "qty": 1}], 50)


def test_order_number_and_file_name():
    assert order_number("INV/{year}/{seq:04d}", 12, date(2026, 12, 14)) == "INV/2026/0012"
    assert file_name("Year-end function!", date(2027, 1, 8)) == "Year-end function January 2027 - Invoice.pdf"


def test_builds_pdf(tmp_path):
    pytest.importorskip("reportlab")
    path = build(json.loads((EX / "business.example.json").read_text()),
                 json.loads((EX / "invoice.example.json").read_text()), tmp_path)
    assert path.exists() and path.read_bytes()[:4] == b"%PDF"
