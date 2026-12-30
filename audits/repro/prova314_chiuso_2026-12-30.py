#!/usr/bin/env python3
"""Audit del programma del periodo chiuso della prova 314 (`trecentoquattordicesima_chiuso.py`), 30 dicembre 2026. **Solo sviluppo**: niente si
apre, si legge o si scarica dal 2025 in poi. L'apertura e' finta e solo in memoria, i risultati e il registro sono dirottati nella cartella di cache.
Uso (dalla radice): python3 -I audits/repro/prova314_chiuso_2026-12-30.py PARTE --cache CACHE
  `secco`    `calcola` intero sul 1° gennaio 2023 - 29 dicembre 2024 trattato come periodo chiuso, contro il motore dell'auditor sulla stessa finestra; poi
             una seconda corsa (deve rifiutarsi) e una corsa interrotta a meta' (cosa resta sul disco, se riparte).
  `verdetto` il criterio punto per punto con numeri finti intorno alle soglie.
  `buco`     un giorno mancante nel pannello giornaliero: il programma se ne accorge prima di calcolare?
  `funding`  il passo `funding` su tre monete, novembre-dicembre 2024, con l'interfaccia fermata al 31 dicembre 2024."""
from __future__ import annotations

import argparse
import json
import sys
import types
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(RADICE))
pa = argparse.ArgumentParser()
pa.add_argument("parte")
pa.add_argument("--cache", required=True)
arg = pa.parse_args()
CACHE = Path(arg.cache) / "chiuso"
CACHE.mkdir(parents=True, exist_ok=True)
warnings.filterwarnings("ignore")

from research.programma6 import seconda as sc  # noqa: E402
from research.programma7 import trecentoquattordicesima_chiuso as C  # noqa: E402
from research.src import vault  # noqa: E402

t = C.t
SCRITTE = []
C.prove = types.SimpleNamespace(registra=lambda *a, **k: SCRITTE.append(a))        # mai il registro vero
PAN = vault.pannello_sviluppo()                                                     # fino al 31 dicembre 2024
D0, FINE = sc.giorno(2022, 12, 31), sc.giorno(2024, 12, 29)


def finta(ris, dati, pan=PAN, d0=D0, fine=FINE):
    """Apertura finta in memoria: il «periodo chiuso» e' un pezzo dello sviluppo."""
    C.vault = types.SimpleNamespace(_deve_essere_aperto=lambda p: None, pannello_aperto=lambda p: pan, GIORNO_FINE=vault.GIORNO_FINE,
                                    pannello_sviluppo=lambda: pan)
    C.D0, C.FINE, C.SETTIMANE, C.ANNI = d0, fine, (sc.giorno(2023, 1, 2), sc.giorno(2024, 12, 23)), (2023, 2024)
    C.RIS, C.DATI_CHIUSO = ris, dati
    ris.mkdir(parents=True, exist_ok=True)
    dati.mkdir(parents=True, exist_ok=True)


def collega(dati):
    """Collegamenti alle sole cartelle delle monete dell'universo (nomi dal codice), piu' l'esito finto del funding."""
    U, _ = t.universo()
    for s in {"BTCUSDT"} | {sc.simbolo_base(n)[0] for v in U.values() for n in v}:
        q = dati / s
        if not q.exists():
            q.symlink_to(C.DATI_SVILUPPO / s)
    (dati / "funding_esito.json").write_text(json.dumps({"finto": True, "richieste_fallite": []}))


def mio_motore(cache):
    """Il motore dell'auditor (scritto da zero per la prima revisione) sulla stessa finestra, con il conto che riparte da 1."""
    import importlib.util as u
    s = u.spec_from_file_location("aud314", QUI / "prova314_2026-12-30.py")
    m = u.module_from_spec(s)
    s.loader.exec_module(m)
    m.G0, m.G1 = D0, FINE
    m.T.D0 = D0                                                                     # `_funding` della prova conta i minuti da qui
    m.T._funding.cache_clear()
    m.ND = FINE - D0 + 1
    m.NM = m.ND * 1440
    m.ANNI = (2023, 2024)
    m.ANNO_G = pd.to_datetime(np.arange(D0, FINE + 1) * 86400, unit="s").year.to_numpy()
    r = m.corri([("B", {**m.BASE}), ("G", {**m.BASE, "uscita": "G"})])
    out = {}
    for n in ("B", "G"):
        D, vc, vm = m.conto(r[n][0], r[n][2])
        v = vc[1439::1440]
        g = pd.Series(v[1:] / v[:-1] - 1, index=np.arange(D0 + 1, FINE + 1))
        lun = g.index - (g.index + 3) % 7
        w = (1 + g).groupby(lun).prod() - 1
        w = w[(w.index >= sc.giorno(2023, 1, 2)) & (w.index <= sc.giorno(2024, 12, 23))]
        pk = np.maximum.accumulate(np.concatenate([[1.0], vc[:-1]]))
        out[n] = {"entrate": len(D), "netto": float(vc[-1] - 1), "sharpe": float(w.mean() / w.std() * np.sqrt(52)), "settimane": len(w),
                  "discesa": float((1 - vm / pk).max()), "minimo": float(vm.min()), "D": D}
    return out


def secco():
    # monkeypatch della libreria dell'auditor: T._funding e T._blocco sono quelli della prova, quindi prima il mio motore, poi il programma
    mio = mio_motore(CACHE)
    ris, dati = CACHE / "ris", CACHE / "dati"
    finta(ris, dati)
    C.configura_chiuso()
    collega(dati)
    for f in ris.glob("vault_*"):
        f.unlink()
    C.calcola()
    e = json.loads((ris / "vault_esito.json").read_text())
    p = e["verdetto"]["punti"]
    o = pd.read_csv(ris / "vault_operazioni_B.csv.gz")
    D = mio["B"]["D"].assign(e=lambda x: x.t + D0 * 1440, mon=lambda x: x.col.str.split("_prima").str[0]).set_index(["e", "mon"]).sort_index()
    q = o.set_index(["entrata_utc_minuto", "moneta"]).sort_index()
    com = D.index.intersection(q.index)
    out = {"entrate_programma": len(q), "entrate_mie": len(D), "comuni": len(com), "scarto_netto": float((D.loc[com].netto - q.loc[com].netto).abs().max()),
           "netto": [p["netto_positivo"]["valore"], mio["B"]["netto"]], "sharpe": [p["sharpe_settimanale"]["valore"], mio["B"]["sharpe"]],
           "discesa": [p["discesa_ai_minimi"]["valore"], mio["B"]["discesa"]], "minimo": [p["conto_mai_sotto_zero"]["valore"], mio["B"]["minimo"]],
           "al_livello": [p["netto_con_uscita_al_livello_positivo"]["valore"], mio["G"]["netto"]], "settimane": [e["conti"]["B"]["settimane"]["numero"], mio["B"]["settimane"]],
           "esito": e["verdetto"]["esito"], "righe_registro": len(SCRITTE), "fuori": e["conti"]["B"]["fuori_dalle_settimane"],
           "prima_entrata": str(pd.Timestamp(int(o.entrata_utc_minuto.min()) * 60, unit="s")), "anni": list(e["conti"]["B"]["anni"])}
    try:
        C.calcola()
        out["seconda_corsa"] = "NON SI E' FERMATA"
    except SystemExit as x:
        out["seconda_corsa"] = f"si ferma: {x}"
    # corsa interrotta fra i file e l'esito
    r2 = CACHE / "ris2"
    finta(r2, dati)
    for f in r2.glob("vault_*"):
        f.unlink()
    vera = C.accanto

    def rotta(*a):
        raise RuntimeError("interrotta")
    C.accanto = rotta
    try:
        C.calcola()
    except RuntimeError:
        pass
    C.accanto = vera
    out["interrotta_restano"] = sorted(f.name for f in r2.glob("vault_*"))
    out["interrotta_riparte"] = "si', nessun segno dell'inizio" if not (r2 / "vault_esito.json").exists() else "no"
    print(json.dumps(out, indent=1, ensure_ascii=False))
    (QUI / "prova314_2026-12-30_esito_chiuso_secco.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


def verdetto():
    def m(f, s, d, b):
        return {"finale": 1 + f, "settimane": {"sharpe": s}, "prezzi_peggiori": {"discesa_massima": d, "minimo_conto": b}}
    casi = {"tutto buono": (m(.2, 1.03, .101, .9), m(.1, 0, 0, 0)), "netto zero": (m(0, 2, .05, .9), m(.1, 0, 0, 0)), "sharpe 1,029": (m(.2, 1.029, .05, .9), m(.1, 0, 0, 0)),
            "discesa 10,11%": (m(.2, 2, .1011, .9), m(.1, 0, 0, 0)), "conto a zero": (m(.2, 2, .05, 0), m(.1, 0, 0, 0)), "livello negativo": (m(.2, 2, .05, .9), m(-.001, 0, 0, 0)),
            "sharpe non calcolabile": (m(.2, float("nan"), .05, .9), m(.1, 0, 0, 0))}
    out = {k: C.verdetto(*v)["esito"] for k, v in casi.items()}
    print(out)
    (QUI / "prova314_2026-12-30_esito_chiuso_verdetto.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


def buco():
    """Il pannello con il 15 maggio 2024 vuoto per tutte le monete: universo dei 30 giorni dopo, e il programma non si ferma (solo i conteggi)."""
    pan = dict(PAN)
    pan["quote_volume"] = PAN["quote_volume"].copy()
    pan["quote_volume"][sc.giorno(2024, 5, 15) - PAN["t0"]] = np.nan
    finta(CACHE / "ris3", CACHE / "dati", pan)
    C.configura_chiuso()
    C._pannello_completo()                                                           # non si ferma
    U, _ = t.universo()
    vuoti = [sc.data(g) for g, v in U.items() if g > D0 and len(v) < 100]
    out = {"controllo del pannello": "passa", "giorni con meno di 100 monete": len(vuoti), "da": vuoti[0], "a": vuoti[-1], "monete in quei giorni": max(len(U[sc.giorno(*map(int, x.split('-')))]) for x in vuoti)}
    print(out)
    (QUI / "prova314_2026-12-30_esito_chiuso_buco.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


def funding():
    """Tre monete, 1 novembre - 29 dicembre 2024; la cartella e' vuota e fuori dal repository; `scarica_moneta` non chiede mai oltre il 2024."""
    import requests
    dati = CACHE / "dati_funding"
    finta(CACHE / "ris4", dati, d0=sc.giorno(2024, 10, 31))
    C.configura_chiuso()
    nomi = ["ICPUSDT", "BTCUSDT", "SOLUSDT"]
    t.universo = lambda: ({g: nomi for g in range(t.D0, t.FINE + 1)}, {})
    limite = (vault.GIORNO_FINE + 1) * 86_400_000 - 1
    chieste = []

    def chiedi(p):
        chieste.append(p["symbol"])
        assert p["startTime"] <= limite
        r = requests.get(C.fa.URL, params={**p, "endTime": limite}, headers=C.fa.TESTATA, timeout=30)
        return r.json() if r.status_code == 200 else r.status_code
    vera, prendi = C.fa.scarica_moneta, t._prendi
    C.fa.scarica_moneta = lambda s, da, a: vera(s, da, limite + 1, chiedi=chiedi)
    t._prendi = lambda chiave, info: None if chiave.endswith("2024-12.zip") else prendi(chiave, info)      # dicembre «non ancora pubblicato»
    C.funding()
    e = json.loads((dati / "funding_esito.json").read_text())
    out = {"mensili_mancanti": e["mensili_non_pubblicati"], "chieste": chieste, "senza_funding": e["giorni_senza_funding"], "monete": {}}
    for s in nomi:
        m, r, g = C._funding(s)
        k = m >= (sc.giorno(2024, 12, 1) - t.D0) * 1440
        ar = sc._regolamenti(s, api=False)[0]
        ar = ar[(ar.ts >= sc.giorno(2024, 12, 1) * 86_400_000) & (ar.ts <= limite)].sort_values("ts")
        api = C.fa.leggi(dati / s / C.fa.CARTELLA)[0]
        mm = pd.merge(ar.assign(m=(ar.ts + 30000) // 60000), api.assign(m=(api.ts + 30000) // 60000), on="m")
        out["monete"][s] = {"dicembre_archivio": len(ar), "interfaccia": len(api), "comuni": len(mm), "scarto_massimo": float((mm.tasso_x - mm.tasso_y).abs().max()) if len(mm) else None,
                            "crescente": bool((np.diff(m) > 0).all())}
    # una moneta tolta dal listino: cosa risponde l'interfaccia
    out["tolte dal listino"] = {}
    for s in ("SRMUSDT", "ANTUSDT", "RNDRUSDT", "MATICUSDT", "NONESISTEUSDT"):
        r = requests.get(C.fa.URL, params={"symbol": s, "startTime": sc.giorno(2022, 6, 1) * 86_400_000, "endTime": sc.giorno(2022, 6, 3) * 86_400_000, "limit": 1000}, headers=C.fa.TESTATA, timeout=30)
        out["tolte dal listino"][s] = [r.status_code, len(r.json()) if r.status_code == 200 else r.text[:80]]
    print(json.dumps(out, indent=1, ensure_ascii=False))
    (QUI / "prova314_2026-12-30_esito_chiuso_funding.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    globals()[arg.parte]()
