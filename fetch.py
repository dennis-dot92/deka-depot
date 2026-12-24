#!/usr/bin/env python3
"""Holt die aktuellen Rücknahmepreise von deka.de (offizielle hero-API).

Nur Python-Standardbibliothek. Schreibt data.json und setzt darin
den Stand der Abfrage fest. Bei einem einzelnen Fehler bleibt der
letzte bekannte Wert erhalten (kein Absturz der Seite).
"""
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
API = "https://www.deka.de/fonds/api/fonds/{isin}/hero"


def fetch_hero(isin: str) -> dict:
    """Ruft eine hero-Antwort ab. Die API liefert Windows-1252-Bytes."""
    req = urllib.request.Request(
        API.format(isin=isin),
        headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status}")
        return json.loads(response.read().decode("cp1252"))


def main() -> None:
    config = json.loads((ROOT / "fonds.json").read_text(encoding="utf-8"))
    previous = {}
    if (ROOT / "data.json").exists():
        try:
            previous = {
                f["isin"]: f
                for f in json.loads((ROOT / "data.json").read_text(encoding="utf-8"))["fonds"]
            }
        except Exception:
            previous = {}

    fonds = []
    for entry in config:
        isin = entry["isin"]
        try:
            hero = fetch_hero(isin)
            fonds.append(
                {
                    "isin": isin,
                    "name": hero.get("fondsname") or entry["name"],
                    "url": entry["url"],
                    "wkn": hero.get("wkn"),
                    "waehrung": hero.get("fondswaehrung", "EUR"),
                    "ruecknahmepreis": hero.get("ruecknahmepreis"),
                    "ausgabepreis": hero.get("ausgabepreis"),
                    "preisdatum": hero.get("preisdatum"),
                    "veraenderungZumVortagAbsolut": hero.get("veraenderungZumVortagAbsolut"),
                    "veraenderungZumVortagProzent": hero.get("veraenderungZumVortagProzent"),
                    "fehlt": False,
                }
            )
        except Exception as exc:  # noqa: BLE001 - Anzeige soll weiterlaufen
            print(f"{isin}: FEHLER {exc}")
            old = previous.get(isin)
            if old:
                old = dict(old, fehlt=True)
            else:
                old = {
                    "isin": isin,
                    "name": entry["name"],
                    "url": entry["url"],
                    "wkn": None,
                    "waehrung": "EUR",
                    "ruecknahmepreis": None,
                    "ausgabepreis": None,
                    "preisdatum": None,
                    "veraenderungZumVortagAbsolut": None,
                    "veraenderungZumVortagProzent": None,
                    "fehlt": True,
                }
            fonds.append(old)

    data = {
        "quelle": "deka.de (offizielle hero-API)",
        "abgerufenAm": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "fonds": fonds,
    }
    (ROOT / "data.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    try:
        from overlay_png import render

        render(data)
    except Exception as exc:  # noqa: BLE001 - PNG darf den Update nicht blockieren
        print(f"overlay.png: FEHLER {exc}")
    print(f"{len(fonds)} Fonds -> data.json")


if __name__ == "__main__":
    main()
