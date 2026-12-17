"""Programma 7, prova 244 (DUECENTOQUARANTAQUATTRESIMA.md): HN, le monete nuove di Hyperliquid senza perpetuo su Binance, short la moneta
e long il Bitcoin (la regola N3 della prova 30), A al giorno 7, B al giorno 2, uscita a +30% o dopo 30 giorni.
Solo periodo di sviluppo: nessun dato dopo il 31 dicembre 2024.

Uso (due passi, come scritto al punto 4 del cancello 0):
  python3 -m research.programma7.duecentoquarantaquattresima conteggio   # scarica, conta gli eventi, quote di F5 e N3; si ferma
  python3 -m research.programma7.duecentoquarantaquattresima calcolo     # rendimenti, esame, registro delle varianti
"""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from research.programma6 import seconda as sc
from research.programma6.motore import TAKER
from research.src import vault

QUI = Path(__file__).parent
RIS = QUI / "risultati_duecentoquarantaquattresima"
DATI = QUI.parents[1] / "research" / "data" / "hyperliquid_quotazioni"
GATE = QUI.parents[1] / "research" / "data" / "gate"
URL = "https://api.hyperliquid.xyz/info"
MS = 86400000
G_INIZIO = sc.giorno(2023, 1, 1)
G_FINE = vault.GIORNO_FINE                       # 31 dicembre 2024
EV_DA, EV_A = sc.giorno(2023, 6, 12), sc.giorno(2024, 11, 30)
STOP, SCARTO_STOP, GIORNI = 0.30, 0.01, 30
COSTO_BTC = 2 * (TAKER + 0.0001)
SCARTO = {"base": 0.0010, "severo": 0.0025}
QUOTA, MAX_APERTI = 0.05, 20
STABILI_EXTRA = {"USDC", "USDT", "FDUSD", "USDE", "DAI", "PYUSD"}
VARIANTI = {"A": 7, "B": 2}
SEME = 2026
PROVA = "duecentoquarantaquattresima"


# ----------------------------------------------------------------------------- scarico (solo fino al 31 dicembre 2024)
def _post(corpo: dict) -> object:
    for t in range(6):
        try:
            r = requests.post(URL, json=corpo, timeout=40)
            if r.status_code == 200:
                return r.json()
        except requests.RequestException:
            pass
        time.sleep(2 + 3 * t)
    raise RuntimeError(f"Hyperliquid non risponde per {corpo.get('type')}")


def _sicuro(nome: str) -> str:
    return "".join(c if c.isalnum() else f"_{ord(c):x}_" for c in nome)


def elenco() -> list:
    f = DATI / "meta.json"
    if not f.exists():
        DATI.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(_post({"type": "meta"})), encoding="utf-8")
    return json.loads(f.read_text())["universe"]


def candele_giorni(nome: str) -> pd.DataFrame:
    """Candele giornaliere dal 1 gennaio 2023 al 31 dicembre 2024 (indice = giorno dall'epoca)."""
    f = DATI / "candele_1d" / f"{_sicuro(nome)}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        corpo = {"type": "candleSnapshot", "req": {"coin": nome, "interval": "1d", "startTime": G_INIZIO * MS,
                                                   "endTime": (G_FINE + 1) * MS - 1}}
        f.write_text(json.dumps(_post(corpo)), encoding="utf-8")
        time.sleep(0.25)
    raw = json.loads(f.read_text())
    if not raw:
        return pd.DataFrame(columns=["open", "high", "low", "close"])
    d = pd.DataFrame([(int(r["t"]) // MS, float(r["o"]), float(r["h"]), float(r["l"]), float(r["c"])) for r in raw],
                     columns=["giorno", "open", "high", "low", "close"]).drop_duplicates("giorno", keep="last")
    d = d[(d["giorno"] >= G_INIZIO) & (d["giorno"] <= G_FINE)]            # taglio duro: niente dopo il 31 dicembre 2024
    d = d.set_index("giorno").sort_index()
    vault.controlla_serie(d)
    return d


def funding_giorni(nome: str, g_da: int, g_a: int) -> pd.Series:
    """Funding orario di Hyperliquid sommato per giorno (indice = giorno dall'epoca), fra i due giorni inclusi (max 31 dicembre 2024)."""
    g_a = min(g_a, G_FINE)
    f = DATI / "funding" / f"{_sicuro(nome)}_{g_da}_{g_a}.json"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        righe, t, fine = [], g_da * MS, (g_a + 1) * MS - 1
        while t <= fine:
            blocco = _post({"type": "fundingHistory", "coin": nome, "startTime": t, "endTime": fine})
            if not blocco:
                break
            righe += blocco
            ultimo = max(int(r["time"]) for r in blocco)
            if ultimo + 1 <= t or len(blocco) < 500:
                break
            t = ultimo + 1
            time.sleep(0.2)
        f.write_text(json.dumps(righe), encoding="utf-8")
        time.sleep(0.2)
    raw = json.loads(f.read_text())
    if not raw:
        return pd.Series(dtype=float)
    d = pd.DataFrame([(int(r["time"]), float(r["fundingRate"])) for r in raw], columns=["ts", "tasso"]).drop_duplicates("ts")
    d = d[d["ts"] < (G_FINE + 1) * MS]
    return pd.Series(d["tasso"].to_numpy(), index=d["ts"].to_numpy() // MS).groupby(level=0).sum()


def impronte() -> dict:
    out = {}
    for f in sorted(DATI.rglob("*.json")):
        out[str(f.relative_to(DATI))] = hashlib.sha256(f.read_bytes()).hexdigest()
    return out


# ----------------------------------------------------------------------------- eventi
def candidati_binance(nome: str) -> list:
    c = [f"{nome}USDT"]
    if nome.startswith("k") and len(nome) > 1 and nome[1].isupper():
        c.append(f"1000{nome[1:]}USDT")
    c.append(f"1000{nome}USDT")
    return c


def primo_giorno_binance(pan: dict) -> dict:
    """Simbolo di Binance -> primo giorno con una riga di prezzo o di funding (pannello di sviluppo)."""
    ok = np.isfinite(pan["close"]) | np.isfinite(pan["funding"])
    primo = ok.argmax(axis=0) + pan["t0"]
    return {s: int(primo[j]) for j, s in enumerate(pan["simboli"]) if ok[:, j].any()}


def sigla_gate(nome: str) -> str:
    return nome[1:] if nome.startswith("k") and len(nome) > 1 and nome[1].isupper() else nome


def costruisci() -> dict:
    """Tutti i contratti con le esclusioni e gli eventi per variante. Nessun rendimento."""
    uni = elenco()
    pan = vault.pannello_sviluppo()
    pb = primo_giorno_binance(pan)
    nomi = [u["name"] for u in uni]
    tolti = {u["name"] for u in uni if u.get("isDelisted")}
    righe, cand = [], {}
    for n in nomi:
        d = candele_giorni(n)
        if len(d) == 0:
            righe.append({"nome": n, "motivo": "nessuna candela nel 2023-2024"})
            continue
        g0 = int(d.index[0])
        cand[n] = d
        base = {"nome": n, "g0": g0, "data0": sc.data(g0), "candele": len(d), "tolto": n in tolti}
        sigla = sigla_gate(n)
        if g0 == G_INIZIO:
            righe.append({**base, "motivo": "prima candela il 1 gennaio 2023 (gia' presente)"})
        elif g0 < EV_DA or g0 > EV_A:
            righe.append({**base, "motivo": "prima candela fuori dalla finestra 12 giugno 2023 - 30 novembre 2024"})
        elif f"{sigla}USDT" in sc.ESCLUSI or f"{n}USDT" in sc.ESCLUSI or sigla in STABILI_EXTRA or n in STABILI_EXTRA:
            righe.append({**base, "motivo": "non moneta o moneta stabile"})
        elif len(d) < 20:
            righe.append({**base, "motivo": "meno di 20 candele in tutto"})
        else:
            righe.append({**base, "motivo": "candidato"})
    df = pd.DataFrame(righe)
    ev = {}
    for v, eta in VARIANTI.items():
        lista = []
        for r in df[df["motivo"] == "candidato"].itertuples():
            e = r.g0 + eta
            sim = [(s, pb[s]) for s in candidati_binance(r.nome) if s in pb]
            if any(p <= e for _, p in sim):
                df.loc[df["nome"] == r.nome, f"binance_{v}"] = "esiste su Binance all'ingresso: " + ",".join(s for s, p in sim if p <= e)
                continue
            if e > G_FINE or e not in cand[r.nome].index:
                df.loc[df["nome"] == r.nome, f"binance_{v}"] = "nessuna candela nel giorno d'ingresso"
                continue
            lista.append((r.nome, r.g0, e, [s for s, _ in sim]))
        ev[v] = lista
    return {"df": df, "ev": ev, "cand": cand, "pan": pan, "pb": pb}


# ----------------------------------------------------------------------------- cancello 0
def n3_eventi() -> pd.DataFrame:
    f = QUI.parent / "programma6" / "risultati_trentesima" / "eventi_N3.csv"
    d = pd.read_csv(f)
    d = d[d["data"] <= "2024-12-31"].copy()                       # niente dopo il 2024
    d["g"] = (pd.to_datetime(d["data"]) - pd.Timestamp("1970-01-01")).dt.days
    d["sigla"] = d["simbolo"].str.replace("_USDT", "", regex=False).str.replace(r"^1000+", "", regex=True)
    return d[["g", "sigla"]]


def quota_n3(ev: list, n3: pd.DataFrame) -> tuple:
    n = 0
    for nome, g0, e, _ in ev:
        s = sigla_gate(nome)
        m = n3[(n3["sigla"] == s) & ((n3["g"] - e).abs() <= 30)]
        n += len(m) > 0
    return n, len(ev)


def f5_pesi(pan: dict) -> tuple:
    """F5 su pannello di sviluppo, come robustezza_F5._f5: restituisce i pesi del lunedi e la serie settimanale netta."""
    from research.programma6 import ottava as ot
    from research.programma6 import sesta as se
    from research.programma6 import terza as te
    from research.programma6 import ventiquattresima as vq
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    ct = np.where(np.isfinite(sig), -se.funding_7(pan, lun), np.nan)
    W = vq.pesi_banda(ct, ps["U"], sig)
    df = te.conto(W, ps["R"], ps["F"], sc.costi_moneta(ps["simboli"]))
    df.index = ps["lunedi"]
    return W, ps, df


def quota_f5(ev: list, pan: dict, W: np.ndarray, ps: dict) -> tuple:
    lun = np.asarray(ps["lunedi"])
    sim = pan["simboli"]
    sullo_stesso, valutabili = 0, 0
    for nome, g0, e, simboli in ev:
        k = np.searchsorted(lun, e, side="right") - 1           # lunedi della settimana d'ingresso
        if k < 0:
            continue
        js = [sim.index(s) for s in simboli if s in sim]
        if not js:
            continue                                            # moneta senza colonna in F5: non puo' stare nelle sue liste
        valutabili += 1
        sullo_stesso += any(W[k, j] < 0 for j in js)
    return sullo_stesso, valutabili


def conteggio() -> dict:
    RIS.mkdir(exist_ok=True)
    c = costruisci()
    df, ev, pan = c["df"], c["ev"], c["pan"]
    df.to_csv(RIS / "contratti_ed_esclusioni.csv", index=False)
    (RIS / "impronte_dati.json").write_text(json.dumps(impronte(), indent=0), encoding="utf-8")
    out = {"contratti_in_meta": int(len(df)), "motivi": df["motivo"].value_counts().to_dict()}
    n3 = n3_eventi()
    W, ps, _ = f5_pesi(pan)
    for v, lista in ev.items():
        a, b = quota_f5(lista, pan, W, ps)
        q, tot = quota_n3(lista, n3)
        out[v] = {"eventi": len(lista), "f5_stesso_lato": a, "f5_valutabili": b, "n3_vicini": q}
        pd.DataFrame([{"nome": n, "data0": sc.data(g0), "ingresso": sc.data(e), "simboli_binance_poi": ",".join(s)}
                      for n, g0, e, s in lista]).to_csv(RIS / f"elenco_eventi_{v}.csv", index=False)
    (RIS / "cancello0_conteggio.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "conteggio":
        print(json.dumps(conteggio(), ensure_ascii=False, indent=1))
    else:
        print(__doc__)
