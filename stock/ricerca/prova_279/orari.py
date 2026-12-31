"""Prova 279, primo passo: ora di pubblicazione (Last-Modified) e peso di 12 file GKG presi a caso, seme 279."""
import email.utils
import random
import urllib.request
from pathlib import Path
import pandas as pd

QUI = Path(__file__).resolve().parent
AGENTE = {"User-Agent": "ricerca-azioni contatto@example.com"}

giorni = pd.date_range("2013-04-01", "2024-12-31", freq="D")
random.seed(279)
scelti = sorted(random.sample(list(giorni), 12))
righe = []
for g in scelti:
    url = f"https://data.gdeltproject.org/gkg/{g:%Y%m%d}.gkg.csv.zip"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE, method="HEAD"), timeout=60) as r:
            lm = pd.Timestamp(email.utils.parsedate_to_datetime(r.headers["Last-Modified"]))
            ny = lm.tz_convert("America/New_York")
            dopo = (ny.normalize().tz_localize(None) - g).days
            righe.append((f"{g:%Y-%m-%d}", r.status, int(r.headers["Content-Length"]), ny.strftime("%Y-%m-%d %H:%M"), dopo))
    except Exception as e:
        righe.append((f"{g:%Y-%m-%d}", getattr(e, "code", type(e).__name__), 0, "", -1))
d = pd.DataFrame(righe, columns=["file", "stato", "byte", "ultima_modifica_new_york", "giorni_dopo"])
d.to_csv(QUI / "orari_campione.csv", index=False)
print(d.to_string(index=False))
