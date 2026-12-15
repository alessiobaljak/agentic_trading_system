"""Revisione del programma del periodo chiuso della 224 (207 A accanto a G1), `duecentoventiquattresima_chiuso.py` commit b4be2c5, prima
dell'apertura. Esegue il `main` del programma con le cartelle dei risultati dirottate nella cartella temporanea e `prove.registra` spento
(voce 11): nessun file fuori da `audits/` e dalla cartella temporanea. Modo `chiuso`: deve fermarsi con PeriodoChiuso prima di leggere dati.

Uso: python3 -I audits/repro/prova224_chiuso_2026-12-15.py [secco|chiuso|buchi] [--cartella <cartella>]
  buchi: i giorni con molte monete senza chiusura nello sviluppo, contati come fa `quote_buchi` (vicini presenti) e contando anche i buchi
         di piu' giorni (moneta con prezzi prima e dopo)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[1]))
ARG = argparse.ArgumentParser()
ARG.add_argument("modo")
ARG.add_argument("--cartella", default="/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/chiuso224")
A = ARG.parse_args()
OUT = Path(A.cartella)
OUT.mkdir(parents=True, exist_ok=True)
assert "research" not in str(OUT.resolve())

from research.programma7 import duecentosettesima as d207  # noqa: E402
from research.programma7 import duecentoventiquattresima as d224  # noqa: E402
from research.programma7 import duecentoventiquattresima_chiuso as ch  # noqa: E402
from research.src import prove, vault  # noqa: E402


def dirotta():
    (OUT / "r207").mkdir(exist_ok=True)
    (OUT / "r224").mkdir(exist_ok=True)
    for f in ("settimane_A.csv.gz", "conto_A.csv.gz"):
        (OUT / "r207" / f).write_bytes((d207.RIS / f).read_bytes())
    (OUT / "r224" / "miscela_G1_207_A.csv.gz").write_bytes((d224.RIS / "miscela_G1_207_A.csv.gz").read_bytes())
    d207.RIS = OUT / "r207"
    d224.RIS = OUT / "r224"
    prove.registra = lambda *a, **k: None


esito = {}
if A.modo == "secco":
    dirotta()
    rc = ch.main("secco")
    r = json.loads((OUT / "r224" / "vault_secco.json").read_text())
    vero = json.loads((QUI.parents[1] / "research/programma7/risultati_duecentoventiquattresima/vault_secco.json").read_text())
    esito = {"ritorno": rc, "differenze": r["differenze_massime"], "impronta": r["impronta_pannello"], "impronta_committata": vero["impronta_pannello"],
             "criterio_uguale_al_committato": r["criterio_224_sullo_sviluppo"] == vero["criterio_224_sullo_sviluppo"],
             "quote_buchi": r["quote_buchi_sviluppo"]}
elif A.modo == "chiuso":
    dirotta()
    try:
        ch.main("chiuso")
        esito = {"chiuso": "ESEGUITO (non doveva)"}
    except vault.PeriodoChiuso as e:
        esito = {"chiuso": f"fermato: {e}", "file_scritti": sorted(p.name for p in (OUT / "r224").iterdir())}
elif A.modo == "buchi":
    pan = vault.pannello_sviluppo()
    C = pan["close"]
    fin = np.isfinite(C)
    vive = np.cumsum(fin, axis=0) > 0
    poi = np.flip(np.cumsum(np.flip(fin, 0), axis=0) > 0, 0)
    t0 = int(pan["t0"])
    come_programma, con_piu_giorni = [], []
    for g in range(1, C.shape[0] - 1):
        v = fin[g - 1] & fin[g + 1]
        if v.sum() >= 20 and (v & ~fin[g]).sum() / v.sum() >= ch.SOGLIA_BUCO:
            come_programma.append(d224.sc.data(g + t0))
        dentro = vive[g] & poi[g]
        if dentro.sum() >= 20 and (dentro & ~fin[g]).sum() / dentro.sum() >= ch.SOGLIA_BUCO:
            con_piu_giorni.append((d224.sc.data(g + t0), round(float((dentro & ~fin[g]).sum() / dentro.sum()), 3)))
    esito = {"giorni_come_quote_buchi": come_programma, "giorni_contando_i_buchi_di_piu_giorni": con_piu_giorni}
(QUI / f"prova224_chiuso_2026-12-15_esito_{A.modo}.json").write_text(json.dumps(esito, indent=1, ensure_ascii=False, default=str))
print(json.dumps(esito, default=str)[:1500])
