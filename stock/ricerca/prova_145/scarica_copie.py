"""Scarica da depositi pubblici di GitHub le copie di DIX.csv / GEX (file di oggi) e la copia di oggi dal fornitore."""
import json, urllib.parse, urllib.request
from pathlib import Path

QUI = Path(__file__).resolve().parent
COPIE = QUI / "dati" / "copie"
FONTI = [("PravinderSamra/CTrader-Bots", "Vanessa Algo Bots/research/data/squeezemetrics_dix_gex.csv"),
         ("ManULoreN14/nq-unified", "DIX.csv"), ("ManULoreN14/nq-unified", "DATOS_CSV/DIX.csv"),
         ("Segoy1/springboot-trading", "tensorflow-learning/data/DIX.csv"), ("Segoy1/springboot-trading", "tensorflow-learning/data/DIX - Copy.csv"),
         ("TheBlock98/Thesis", "FeatureEngineering&DATA/DIX.csv"), ("ahsub/ko-aggregator", "data/raw_data/DIX_GEX_History.csv"),
         ("caribbel/DIX", "DIX.csv"), ("fjin5144-netizen/wsb-attention-archiver", "data/DIX.csv"),
         ("hidevscommunity/gen-ai-apps", "Dashboard-Trader/Operativa/processed/DIX.csv"),
         ("mattmoniz/trading-journal", "data/external/squeezemetrics_DIX.csv"), ("ralphite/alphatrade", "data/dix_gex_history.csv"),
         ("HaggertyBU/NUProject3", "DATA/DIX.csv"), ("HaggertyBU/NUProject3", "DATA/Gex_Sp500.csv"),
         ("Dragonlogesh/Awesome-Trading-Algorithm", "DIX.csv")]


indice, falliti = [], []
for n, (repo, path) in enumerate(FONTI):
    # solo il file com'e' oggi: la data della copia si ricava dalla sua ultima riga (nessuna pagina di storia)
    url = f"https://raw.githubusercontent.com/{repo}/HEAD/{urllib.parse.quote(path)}"
    try:
        dati = urllib.request.urlopen(url, timeout=60).read()
    except Exception as e:
        falliti.append(f"{repo} {path}: {e}")
        continue
    nome = f"f{n:02d}.csv"
    (COPIE / nome).write_bytes(dati)
    indice.append({"file": nome, "repo": repo, "path": path})


req = urllib.request.urlopen("https://squeezemetrics.com/monitor/static/DIX.csv", timeout=60)
(COPIE / "oggi.csv").write_bytes(req.read())
indice.append({"file": "oggi.csv", "repo": "fornitore", "path": "DIX.csv", "salvato_il": req.headers.get("Last-Modified")})
(COPIE / "indice.json").write_text(json.dumps(indice, indent=1))
(COPIE / "falliti.txt").write_text("\n".join(falliti))
print(len(indice), "copie,", len(falliti), "falliti")
