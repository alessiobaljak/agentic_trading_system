"""Cerca copie piu' vecchie del 24/11/2021: altri nomi di file e righe di anni passati (file di oggi, nessuna pagina di storia)."""
import json, re, subprocess, time, urllib.parse
from pathlib import Path

QUI = Path(__file__).resolve().parent
COPIE = QUI / "dati" / "copie"
RICERCHE = ["1897312571.4860", "1897312571.486", "1897312571", "1361.219971,0.37884209915686345", "0.37884209915686345", "0.37884209915686345 extension:ipynb",
            "0.378842 1897312571", "squeezemetrics extension:csv", "filename:gex.csv dix", "filename:spx_gex.csv", "filename:sqzme", "filename:squeezemetrics",
            "1859730656", "1717763844", "date,dix,gex extension:csv", "price,dix,gex extension:csv", "filename:dix.csv gex 2019", "filename:DIX.txt gex"]
gia = {(r, p) for r, p, _ in json.loads((COPIE / "trovati.json").read_text())}
trovati = {}
for q in RICERCHE:
    for pagina in (1, 2):
        r = subprocess.run(["gh", "api", f"search/code?q={urllib.parse.quote(q)}&per_page=100&page={pagina}"], capture_output=True, text=True)
        if r.returncode != 0:
            print("errore", q, r.stderr[:80]); time.sleep(40); break
        items = json.loads(r.stdout)["items"]
        for i in items:
            trovati[(i["repository"]["full_name"], i["path"])] = q
        time.sleep(7)
        if len(items) < 100:
            break
(COPIE / "trovati2.json").write_text(json.dumps([[a, b, c] for (a, b), c in sorted(trovati.items())]))
dati = sorted(k for k in trovati if k[1].lower().endswith((".csv", ".ipynb", ".txt", ".tsv", ".json", ".parquet", ".xlsx")))
print(len(trovati), "risultati;", len(dati), "file di dati")
for k in dati:
    print(k[0], k[1], "" if k not in gia else "(gia')")
