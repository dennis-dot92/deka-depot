#!/usr/bin/env python3
"""Erzeugt overlay.png (1200x630) aus data.json für die WhatsApp-Vorschau.

Benötigt Pillow. Alle vier Fonds, Preis, Vortag und Preisdatum – so
ändert sich die Vorschau automatisch, wenn sich die Preise ändern.
"""
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def _fmt_price(v):
    if v is None:
        return "—"
    return f"{float(str(v).replace(',', '.')):,.2f}".replace(",", "X").replace(".", ",").replace("X", ",") + " EUR"


def _fmt_change(v):
    if v is None or v == "":
        return ""
    n = float(str(v).replace(",", "."))
    return f"Vortag: {'+' if n > 0 else ''}{n:.2f} %".replace(".", ",").replace("+", "+").replace("−", "-")


def _fmt_date(iso):
    if not iso:
        return ""
    try:
        d = date.fromisoformat(iso)
    except ValueError:
        return iso
    return d.strftime("%A, %d. %B %Y").replace("Januar", "Januar").replace("Februar", "Februar")


def render(data, out=ROOT / "overlay.png"):
    from PIL import Image, ImageDraw

    W, H = 1200, 630
    img = Image.new("RGB", (W, H), "#f4f4f2")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 54], fill="#004d3d")
    d.text((40, 18), "Mein Deka-Depot", fill="#ffffff")
    d.text((40, 74), "Vier Fonds · offizieller Rücknahmepreis", fill="#666666")
    y = 140
    for f in data.get("fonds", [])[:4]:
        d.rounded_rectangle([40, y, W - 40, y + 96], radius=12, fill="#ffffff", outline="#dddddd", width=1)
        d.text((64, y + 16), f.get("name") or f.get("isin", ""), fill="#111111")
        d.text((64, y + 44), f"{f.get('isin', '')} · WKN {f.get('wkn') or ''}", fill="#666666")
        price = _fmt_price(f.get("ruecknahmepreis"))
        d.text((W - 340, y + 16), price, fill="#111111")
        change = _fmt_change(f.get("veraenderungZumVortagProzent"))
        if change:
            d.text((W - 340, y + 54), change, fill="#007a33" if "+" in change else "#c0392b")
        date_text = _fmt_date(f.get("preisdatum"))
        if date_text:
            d.text((64, y + 68), f"Stand: {date_text}", fill="#666666")
        y += 108
    img.save(out)
    print(f"overlay.png -> {out}")


if __name__ == "__main__":
    render(json.loads((ROOT / "data.json").read_text(encoding="utf-8")))
