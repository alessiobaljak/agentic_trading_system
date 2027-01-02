"""Prova 91: scambi e posizioni aperte di ogni giorno sulla borsa finanziaria di Tokyo (Click365, piccoli risparmiatori), coppia per coppia.

Fonte: www.tfx.co.jp, pagina dei dati storici, un file al giorno, gratis e senza registrazione (robots.txt: tutto permesso).
  python3 -m forex.ricerca.prova_091.scarica_tokyo 2015-07-01 2024-12-31      # circa 2.480 file da 5 mila caratteri, mezz'ora; riprende da dove era
Il giorno di Click365 finisce alle 17:00 di New York, come il nostro giorno di scambio. Il file dice quando è stato scritto (colonne `scritto` e `ora`, di Tokyo).
I file restano nella cartella dei dati, mai nel repository. Niente dopo il 31 dicembre 2024 se la prova non è aperta."""
from __future__ import annotations
import csv, io, sys, time, urllib.error, urllib.request
from pathlib import Path
import pandas as pd
from forex.ricerca.vault import FINE_CHIUSO, FINE_SVILUPPO, aperta

PROVA, PAUSA = 91, 0.4
USCITA = Path(__file__).resolve().parents[1] / "dati" / "p091" / "tokyo.parquet"
COLONNE = ["giorno", "scritto", "ora", "coppia", "chiusura", "variazione", "interesse", "scambi", "aperte"]


def giorno(g: pd.Timestamp) -> list:
    """Una riga per coppia; lista vuota se quel giorno la borsa era chiusa."""
    u = f"https://www.tfx.co.jp/kawase/document/PRT-010-CSV-003-{g:%Y%m%d}.CSV"
    for k in range(4):
        try:
            t = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ricerca-personale/1.0"}), timeout=40).read().decode("cp932", "replace"); break
        except urllib.error.HTTPError as e:
            if e.code == 404: return []
            if k == 3: raise
        except Exception:
            if k == 3: raise
        time.sleep(15 * (k + 1))
    r = list(csv.reader(io.StringIO(t))); testa = r[0]
    return [(pd.Timestamp(x[1]), pd.Timestamp(testa[2]), testa[5].zfill(6)[:4], x[3].replace("/", ""), *map(float, x[-5:])) for x in r if x[0].startswith("D") and len(x) > 10]


def main(da: str, a: str) -> None:
    fine = min(pd.Timestamp(a), FINE_CHIUSO if aperta(PROVA) else FINE_SVILUPPO); USCITA.parent.mkdir(parents=True, exist_ok=True)
    fatti = pd.read_parquet(USCITA) if USCITA.exists() else pd.DataFrame(columns=COLONNE); gia, righe = set(fatti["giorno"]), []
    for k, g in enumerate(x for x in pd.bdate_range(da, fine) if x not in gia):
        righe += giorno(g); time.sleep(PAUSA)
        if k % 200 == 199: pd.concat([fatti, pd.DataFrame(righe, columns=COLONNE)]).to_parquet(USCITA); print(g.date(), len(righe), flush=True)
    d = pd.concat([fatti, pd.DataFrame(righe, columns=COLONNE)]).sort_values(["giorno", "coppia"]); d.to_parquet(USCITA); print(d["giorno"].nunique(), "giorni")


if __name__ == "__main__":
    main(*sys.argv[1:3])
