"""Programma del periodo chiuso della prova 357 (`research/insieme/prova_357_chiuso.py`), provato SENZA aprire: le stesse righe sul 2023-2024.
Apertura finta solo in memoria, pannello, ore e funding di sviluppo, cartelle dirottate, registro spento, blocco su ogni dato dal 2025.
Uso (dalla radice):  python3 audits/repro/prova357_chiuso_2027-01-01.py rifiuti|secco <cartella temporanea> [crolli.pkl dello sviluppo]"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from research.insieme import prova_323 as m3
from research.insieme import prova_357 as p
from research.insieme import prova_357_chiuso as c
from research.programma6 import seconda as sc
from research.programma7 import trecentoquarantottesima as m348
from research.programma7 import trecentoquarantottesima_vault as v8
from research.src import prove, vault

passo, T = sys.argv[1], Path(sys.argv[2])
REG = []
prove.registra = lambda *a, **k: REG.append((a[1], a[6]))
LIMITE_MS = 1_735_689_600_000                                # 1 gennaio 2025


def rifiuti():
    def prova(nome):
        try:
            c.pronto_per_aprire()
            print(nome, "-> APRIREBBE")
        except BaseException as e:
            print(nome, "->", type(e).__name__, str(e)[:160])
    prova("com'e' adesso (nessuna apertura)")
    vera = vault.aperture
    vault.aperture = lambda: {**vera(), "357": {"aperto": "finta, solo in memoria"}}
    prova("con un'apertura finta in memoria")
    try:
        c.criterio({"A": dict(finale=1, sharpe=1, discesa=-.1, annuo=.1)}, dict(sharpe=1, discesa=-.1))
    except KeyError as e:
        print("criterio senza F5TL si ferma", e)
    # la tabella del criterio
    b = dict(finale=2.0, sharpe=2.0, discesa=-.30, annuo=1.0)
    for nome, a in (("meglio in tutto", dict(finale=3, sharpe=2.5, discesa=-.25, annuo=1.5)), ("piu' guadagno, discesa 0,1 punti peggiore", dict(finale=3, sharpe=2.5, discesa=-.301, annuo=1.5)),
                    ("pari guadagno, 6 punti in meno", dict(finale=2, sharpe=2, discesa=-.24, annuo=1.0)), ("meno guadagno, 20 punti in meno", dict(finale=1.9, sharpe=2, discesa=-.10, annuo=.99)),
                    ("discesa -54%", dict(finale=3, sharpe=2.5, discesa=-.54, annuo=1.5))):
        print("  criterio,", nome, c.criterio({"A": a, "F5TL_della_prova": b, "F5TL_nel_conto": b}, dict(sharpe=2.90, discesa=-.364)))


def secco():
    sviluppo = json.loads((p.RIS / "riepilogo.json").read_text())["versioni"]["A"]["misure"]
    salvata = pd.read_csv(p.RIS / "giorni_A.csv.gz")["rendimento"].to_numpy()
    conf = pd.read_csv(p.RIS / "giorni_confronti.csv.gz", index_col=0)
    vera = vault.aperture
    vault.aperture = lambda: {**vera(), "357": {"aperto": "finta, solo in memoria"}}
    vault.pannello_aperto = lambda n: vault.pannello_sviluppo()
    vault.ore_aperte = lambda n, s: vault.ore_sviluppo(s)
    casa = {}

    def regolamenti(mesi):
        def leggi(base, api=False):
            if base not in casa:
                a = sc._regolamenti(base, api=False)[0]
                casa[base] = a[a["ts"] < LIMITE_MS]
            return (casa[base],)
        return leggi, casa
    v8.funding_chiuso = regolamenti
    fuori = T / "secco357"
    (fuori / "vuota").mkdir(parents=True, exist_ok=True)
    u = json.loads((m348.RIS / "universo.json").read_text())
    (fuori / "universo.json").write_text(json.dumps({m: x for m, x in u.items() if m >= "2022-12"}))
    v8.OUT, v8.DATIV, c.OUT = fuori, fuori / "vuota", fuori / "esito"
    veri = pd.period_range
    c.pd = type("pd", (), {k: getattr(pd, k) for k in dir(pd) if not k.startswith("__")})
    c.pd.period_range = staticmethod(lambda a, b=None, **k: veri("2023-01", "2024-12", **k))
    c.PRIMO_CHIUSO, c.G0_CROLLI = 19359, 19327                # lunedi' 2 gennaio 2023 e 1 dicembre 2022
    c.pronto_per_aprire = lambda: sviluppo
    for f in (c.OUT / "misure.json",):
        f.unlink(missing_ok=True)
    c.apri()
    e = json.loads((c.OUT / "misure.json").read_text())
    x = pd.read_csv(c.OUT / "vault_giorni.csv.gz")
    k = 19359 - 18631
    w = lambda r: (1 + r).reshape(-1, 7).prod(1) - 1
    for a, b in (("A", salvata[k:]), ("F5TL_della_prova", conf["F5TL_salvata"].to_numpy()[k:]), ("F5TL_nel_conto", conf["F5TL_nel_conto"].to_numpy()[k:])):
        d = np.abs(w(x[a].to_numpy()) - w(b))
        print(f"{a}: settimane {len(d)}, scarto massimo dalle stesse settimane dello sviluppo {d.max() * 100:.3f} punti (settimana {int(d.argmax())}), medio {d.mean() * 100:.4f}, finale {np.prod(1 + x[a]):.3f} contro {np.prod(1 + b):.3f}")
    print("entrate", e["entrate"], e["non_fatte"], "mese-moneta senza candele a 5 minuti", len(e["monete_mese_senza_candele_a_5_minuti"]), "registrate", REG, "chiavi del file", list(e))


globals()[passo]()
