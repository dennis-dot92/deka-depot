# Mein Deka-Depot

Ein Link mit den aktuellen Rücknahmepreisen und dem Preisdatum der vier
Deka-Fonds – direkt aus der offiziellen Deka-API:

| Fonds | ISIN |
|---|---|
| Deka-ESG Renten CF (A) | LU0703711035 |
| Deka-BasisAnlage offensiv | DE000DK2CFT3 |
| Deka-ImmobilienGlobal | DE0007483612 |
| Deka-DividendenStrategie CF (A) | DE000DK2CDS0 |

**Geprüfte Quelle:** `https://www.deka.de/fonds/api/fonds/<ISIN>/hero`
(Felder: `ruecknahmepreis`, `preisdatum`, `ausgabepreis`,
`veraenderungZumVortagProzent`). Der Browser-Fetch direkt von `deka.de`
scheitert an fehlenden CORS-Headern – deshalb holt `fetch.py` die Daten
und schreibt sie in `data.json`, die `index.html` lädt.

## Selbstständig aktualisieren

- Lokal: `py fetch.py` (Python 3.11+, nur Standardbibliothek)
- Automatik: GitHub Actions läuft alle 30 Minuten und committet
  `data.json` bei Änderung (`.github/workflows/update-funds.yml`).

## Auf GitHub veröffentlichen (einmalig, braucht deinen Account)

```powershell
cd "C:\Users\dsn\Documents\Glimmer-Projekte\Deka-Depot"
git init -b main
git add .
git commit -m "Deka-Depot initial"
# GitHub-Repo z. B. über https://github.com/new anlegen, dann:
git remote add origin https://github.com/<DEIN-NAME>/deka-depot.git
git push -u origin main
```

Danach in GitHub: **Settings → Pages → Source: Deploy from a branch →
`main` / root**. Die GitHub Actions müssen einmalig aktiviert sein
(Repository → Actions → Enable). Fertig ist der Link:

`https://<DEIN-NAME>.github.io/deka-depot/`

## Hinweis

Fondspreise ändern sich nur börsentäglich (nicht fortlaufend wie Aktien).
Die 30-Minuten-Aktualisierung hält die Seite trotzdem stets am
neuesten veröffentlichten Preis – auch am Wochenende bleibt der
letzte Preis sichtbar.
