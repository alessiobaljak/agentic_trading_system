"""Controllo dell'installazione: con le librerie appena messe carica il modello vero e sceglie 25 e 25 su numeri finti. Nessuna rete, nessuna chiave, nessun ordine.
Con --stato STATO_DEMO2 CARTELLA crea lo stato iniziale della parte (10.000 $ finti) con l'impronta del secondo conto demo."""
import json, sys
from datetime import datetime
from pathlib import Path
import numpy as np, pandas as pd
from stock.demo2 import esegui as E
from stock.demo_notte import avvia, decidi as D, esegui as N


def finti(n=1450):
    c = np.random.default_rng(1); nomi = ["".join(chr(65 + i // 26 ** k % 26) for k in range(3)) for i in range(n)]
    return pd.DataFrame({k: c.uniform(-.5, .5, n).astype("float32") for k in D.T.F}).assign(sim=nomi, g=pd.Timestamp("2026-12-23"), P1=c.uniform(5, 400, n), giu=0.0).assign(rif=lambda x: x.P1)


def principale() -> int:
    anni = sorted(int(f.stem[3:]) for f in D.MODELLI.glob("v2_*.joblib")); f = D.scegli(finti(), set(), N.CAPITALE, D.modello(anni[-1])); N.controlla_scelta(f, N.CAPITALE)
    print(f"controllo del codice nuovo: bene (Python {sys.version.split()[0]}, modelli {anni})"); return 0


def stato(demo2: Path, cartella: Path) -> int:
    if (cartella / N.F_STATO).exists(): print("lo stato c'è già"); return 1
    N.scrivi_stato(cartella, {"creato": datetime.now(E.A.NY).isoformat(timespec="seconds"), "impronta_conto": json.loads(demo2.read_text(encoding="utf-8"))["impronta_conto"], "valore": N.CAPITALE, "notti": {}, "aperta": None})
    N.leggi_stato(cartella); print("stato creato: 10.000 $ finti"); return 0


if __name__ == "__main__": sys.exit(stato(Path(sys.argv[2]), Path(sys.argv[3])) if len(sys.argv) == 4 and sys.argv[1] == "--stato" else principale())
