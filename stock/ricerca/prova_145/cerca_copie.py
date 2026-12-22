"""Cerca copie vecchie del file DIX.csv di SqueezeMetrics in depositi pubblici di GitHub (ricerca nel codice di `gh api`).
web.archive.org e' bloccato dalla regola d'uscita di questo ambiente: non si usa per altre vie."""
import json, subprocess, time, urllib.parse
from pathlib import Path

QUI = Path(__file__).resolve().parent
RICERCHE = ["filename:DIX.csv", "filename:DIX.csv gex", "date,price,dix,gex in:file extension:csv", "1361.219971 in:file",
            "filename:dix_gex", "filename:squeeze gex extension:csv", "filename:DIX_GEX.csv", "squeezemetrics dix extension:csv",
            "dix gex 2011-05-02 extension:csv", "1897312571 in:file"]
trovati = {}
for q in RICERCHE:
    for pagina in (1, 2, 3):
        r = subprocess.run(["gh", "api", f"search/code?q={urllib.parse.quote(q)}&per_page=100&page={pagina}"], capture_output=True, text=True)
        if r.returncode != 0:
            print("errore", q, r.stderr[:100]); time.sleep(30); break
        items = json.loads(r.stdout)["items"]
        for i in items:
            trovati[(i["repository"]["full_name"], i["path"])] = i["sha"]
        time.sleep(7)
        if len(items) < 100:
            break
(QUI / "dati" / "copie" / "trovati.json").write_text(json.dumps([[a, b, c] for (a, b), c in sorted(trovati.items())]))
dati = [k for k in trovati if k[1].lower().endswith((".csv", ".parquet", ".json", ".tsv", ".xlsx", ".txt"))]
print(len(trovati), "risultati,", len(dati), "file di dati")
for k in sorted(dati)[:80]:
    print(k[0], k[1])
