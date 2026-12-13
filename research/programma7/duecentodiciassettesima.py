"""Prova 217 (DUECENTODICIASSETTESIMA.md, regole c799051): gli aggiornamenti di rete annunciati da Binance.
Long la moneta e short il Bitcoin per 72 ore dalla prima ora piena dopo l'annuncio. Solo periodo di sviluppo (fino al 31 dicembre 2024).
Uso: python3 -m research.programma7.duecentodiciassettesima  (un solo processore)"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import annunci as an
from research.programma6 import seconda as sc
from research.programma7.centonovantottesima import funding_sviluppo
from research.programma6.motore import TAKER  # noqa: F401
from research.src import vault
from research.src.prove import registra

QUI = Path(__file__).parent
RIS = QUI / "risultati_duecentodiciassettesima"
ID = "duecentodiciassettesima"
SEME, N_BOOT, N_CTRL = 217, 10000, 5
MS_H = 3_600_000
DURATA, DISTANZA_GG, MAX_APERTI, FINESTRA_CTRL = 72, 7, 5, 720
H_FINE = vault.ORA_FINE - 1            # ultima ora (23:00 del 31 dicembre 2024) del periodo di sviluppo
CUT_MS = (vault.GIORNO_FINE + 1) * 86_400_000
ESCL = re.compile(r"Stock|Margin|Futures|Trading Services|System", re.I)
INCL = re.compile(r"Network Upgrade|Hard Fork", re.I)


class Dati:
    def __init__(self):
        pan = vault.pannello_sviluppo()
        self.sim = pan["simboli"]
        self.costo = dict(zip(self.sim, sc.costi_moneta(self.sim)))
        self.fund = funding_sviluppo(pan)
        self._o, self._f = {}, {}

    def ore(self, s):
        if s not in self._o:
            o = vault.ore_sviluppo(s)
            self._o[s] = (o.index.to_numpy(np.int64), o["open"].to_numpy(float), o["close"].to_numpy(float)) if len(o) else None
        return self._o[s]

    def fsum(self, s, a, b):
        if s not in self._f:
            d = self.fund.get(s)
            self._f[s] = (np.array([], np.int64), np.array([0.0])) if d is None else (
                d.ts.to_numpy(np.int64), np.concatenate([[0.0], np.cumsum(d.tasso.to_numpy(float))]))
        ts, cs = self._f[s]
        return float(cs[np.searchsorted(ts, b, "left")] - cs[np.searchsorted(ts, a, "left")])


def prezzo(d, s, h, fine=False):
    """Apertura della candela dell'ora h; se h e' oltre l'ultima ora di sviluppo, la chiusura dell'ultima (23:00 del 31/12/2024)."""
    x = d.ore(s)
    if x is None:
        return np.nan
    idx, o, c = x
    if h > H_FINE:
        k = np.searchsorted(idx, H_FINE)
        return float(c[k]) if k < len(idx) and idx[k] == H_FINE else np.nan
    k = np.searchsorted(idx, h)
    return float(o[k]) if k < len(idx) and idx[k] == h else np.nan


def operazione(d, s, h_in):
    """Netto per unita' di gamba: (lungo moneta, corto BTC) e solo moneta. h_in = ora (dall'epoca) dell'entrata."""
    h_out = h_in + DURATA
    p0, p1, b0, b1 = prezzo(d, s, h_in), prezzo(d, s, h_out), prezzo(d, "BTCUSDT", h_in), prezzo(d, "BTCUSDT", h_out)
    if not all(np.isfinite([p0, p1, b0, b1])):
        return None
    ms_in, ms_out = h_in * MS_H, min(h_out * MS_H, CUT_MS)
    rc, rb = p1 / p0 - 1, b1 / b0 - 1
    fc, fb = d.fsum(s, ms_in, ms_out), d.fsum("BTCUSDT", ms_in, ms_out)
    cc, cb = 2 * d.costo[s], 2 * d.costo["BTCUSDT"]
    return {"rc": rc, "rb": rb, "fc": fc, "fb": fb, "costo": cc + cb, "costo_moneta": cc,
            "netto": rc - rb - fc + fb - cc - cb, "solo_moneta": rc - fc - cc, "chiuso_a_fine_dati": bool(h_out > H_FINE)}


def eventi(d):
    """Gli eventi (annuncio, moneta, ora) con tutti i filtri delle regole; restituisce (tabella eventi, conteggi dei filtri)."""
    ann = json.loads((an.DATI / "manutenzione.json").read_text(encoding="utf-8"))
    ann = sorted(ann, key=lambda x: (x["ms"], x["id"]))
    tolti = Counter()
    ultimo = {}                                  # moneta -> ora dell'ultimo annuncio visto (anche saltato per i 7 giorni)
    ultimo_ok = {}
    righe = []
    for x in ann:
        t = x["titolo"]
        if x["ms"] >= CUT_MS or not INCL.search(t) or ESCL.search(t):
            continue
        h_ann = x["ms"] // MS_H
        for sig in re.findall(r"\(([A-Za-z0-9]+)\)", t):
            tolti["sigle_totali"] += 1
            p = an.perpetuo(sig.upper(), d.sim)
            if not p or p == "BTCUSDT":
                tolti["senza perpetuo USDT o e' BTC"] += 1
                continue
            o = d.ore(p)
            if o is None or o[0][0] > h_ann:
                tolti["perpetuo non ancora attivo all'ora dell'annuncio"] += 1
                continue
            if p in ultimo_ok and x["ms"] - ultimo_ok[p] < DISTANZA_GG * 86_400_000:
                tolti["stessa moneta entro 7 giorni (saltato)"] += 1
                continue
            ultimo_ok[p] = x["ms"]
            righe.append({"annuncio": x["id"], "ms": x["ms"], "titolo": t, "sigla": sig, "simbolo": p, "h_ann": h_ann,
                          "hard_fork": bool(re.search("Hard Fork", t, re.I))})
    return pd.DataFrame(righe), tolti


def opera(d, ev, tolti):
    out, aperti = [], []                        # aperti = ore di uscita degli eventi ancora aperti
    for r in ev.itertuples():
        h_in = r.h_ann + 1
        aperti = [u for u in aperti if u > h_in]
        if len(aperti) >= MAX_APERTI:
            tolti["oltre 5 eventi aperti insieme (saltato)"] += 1
            continue
        res = operazione(d, r.simbolo, h_in)
        if res is None:
            tolti["senza candela di entrata o di uscita"] += 1
            continue
        aperti.append(h_in + DURATA)
        out.append(r._asdict() | res | {"h_in": h_in, "data": pd.Timestamp(r.ms, unit="ms").strftime("%Y-%m-%d %H:%M"),
                                        "anno": pd.Timestamp(r.ms, unit="ms").year,
                                        "giorno": int(r.ms // 86_400_000)})
    return pd.DataFrame(out).drop(columns=["Index"])


def boot(df, col, n=N_BOOT, seme=SEME):
    gr = [g[col].to_numpy() for _, g in df.groupby("annuncio")]
    rng = np.random.default_rng(seme)
    m = np.empty(n)
    for b in range(n):
        s = rng.integers(0, len(gr), len(gr))
        m[b] = np.concatenate([gr[i] for i in s]).mean()
    return {"media": float(df[col].mean()), "basso": float(np.percentile(m, 2.5)), "alto": float(np.percentile(m, 97.5)),
            "p": float((np.sum(m <= 0) + 1) / (n + 1)), "p_negativo": float((np.sum(m >= 0) + 1) / (n + 1)), "annunci": len(gr)}


def misure(df, col):
    x = df[col]
    srt = x.sort_values(ascending=False)
    meta = len(df) // 2
    d = df.sort_values("ms")[col]
    b = boot(df, col)
    return b | {"eventi": int(len(df)), "mediana": float(x.median()), "vinti": float((x > 0).mean()),
                "per_anno": {int(a): {"eventi": int(len(g)), "media": float(g[col].mean())} for a, g in df.groupby("anno")},
                "senza_3_migliori": float(srt.iloc[3:].mean()), "prima_meta": float(d.iloc[:meta].mean()), "seconda_meta": float(d.iloc[meta:].mean())}


def controllo(d, df):
    """Per ogni evento: 5 ore di partenza a caso fra 720 ore prima e 720 dopo l'ora di entrata (senza esclusioni; ore con tutte e quattro
    le candele nel periodo di sviluppo); stessa posizione di 72 ore, stessi costi. Valore dell'evento = media delle sue 5 ore."""
    rng = np.random.default_rng(SEME)
    righe = []
    for r in df.itertuples():
        cand = [r.h_in + k for k in range(-FINESTRA_CTRL, FINESTRA_CTRL + 1)]
        ok = []
        for h in rng.permutation(cand):
            res = operazione(d, r.simbolo, int(h)) if int(h) + DURATA <= H_FINE else None
            if res is not None:
                ok.append(res)
            if len(ok) == N_CTRL:
                break
        righe.append({"annuncio": r.annuncio, "simbolo": r.simbolo, "ore_valide": len(ok),
                      "netto_ctrl": float(np.mean([o["netto"] for o in ok])) if ok else np.nan,
                      "solo_moneta_ctrl": float(np.mean([o["solo_moneta"] for o in ok])) if ok else np.nan})
    c = pd.DataFrame(righe)
    z = df.reset_index(drop=True).join(c[["netto_ctrl", "solo_moneta_ctrl", "ore_valide"]])
    z = z[np.isfinite(z.netto_ctrl)].copy()
    z["diff"] = z["netto"] - z["netto_ctrl"]
    z["diff_sm"] = z["solo_moneta"] - z["solo_moneta_ctrl"]
    return z, {"eventi_con_controllo": int(len(z)), "media_controllo": float(z.netto_ctrl.mean()), "differenza": boot(z, "diff"),
               "media_controllo_solo_moneta": float(z.solo_moneta_ctrl.mean()), "differenza_solo_moneta": boot(z, "diff_sm")}


def esegui(log=print):
    RIS.mkdir(exist_ok=True)
    d = Dati()
    ev, tolti = eventi(d)
    tolti_n = Counter(tolti)
    con_perp = int(len(ev))
    anno = lambda f: {int(a): int(n) for a, n in f.groupby(pd.to_datetime(f.ms, unit="ms").dt.year).size().items()}
    out = {"eventi_con_perpetuo": con_perp, "eventi_con_perpetuo_per_anno": anno(ev), "filtri": dict(tolti_n), "cancello_0_minimo": 50}
    par = {"posizione": "A: long moneta, short BTC, 72 ore", "quota_gamba": 0.10, "controllo": "5 ore a caso +-720 ore", "seme": SEME,
           "sviluppo_fino_al": "2024-12-31"}
    if con_perp < 50:
        out["esito"] = "inconcludente"
        registra(ID, "A", par, "eventi, 72 ore", con_perp, {"eventi_con_perpetuo": con_perp}, "inconcludente", "cancello 0 non superato (sotto 50)", seme=SEME)
        (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        ev.to_csv(RIS / "eventi_candidati.csv", index=False)
        return out
    df = opera(d, ev, tolti_n)
    out["filtri"] = dict(tolti_n)
    out["eventi_eseguiti"] = int(len(df))
    out["chiusi_a_fine_dati"] = int(df.chiuso_a_fine_dati.sum())
    df = df.copy()
    df.insert(0, "idx", df["giorno"])
    df.set_index("giorno", drop=False).to_csv(RIS / "eventi_A.csv")
    vault.controlla_serie(df.set_index("giorno")["netto"], "giorni")
    A = misure(df, "netto")
    S = misure(df, "solo_moneta")
    z, C = controllo(d, df)
    z.set_index("giorno", drop=False).to_csv(RIS / "eventi_controllo_A.csv")
    out |= {"A": A, "solo_moneta": S, "controllo": C, "costo_medio": float(df.costo.mean()), "funding_medio_netto": float((df.fb - df.fc).mean()),
            "prezzo_medio": float((df.rc - df.rb).mean()), "hard_fork": misure(df[df.hard_fork], "netto") if df.hard_fork.sum() > 5 else {"eventi": int(df.hard_fork.sum())},
            "solo_upgrade": misure(df[~df.hard_fork], "netto") if (~df.hard_fork).sum() > 5 else {"eventi": int((~df.hard_fork).sum())}}
    cond = {"almeno_50": len(df) >= 50, "media_ge_0_8": A["media"] >= 0.008, "intervallo_sopra_zero": A["basso"] > 0, "p_le_0_02": A["p"] <= 0.02,
            "mediana_positiva": A["mediana"] > 0, "ogni_anno_positivo": all(A["per_anno"].get(a, {"media": -1})["media"] > 0 for a in (2022, 2023, 2024)),
            "senza_3_migliori_positiva": A["senza_3_migliori"] > 0, "diff_controllo_ge_0_6": C["differenza"]["media"] >= 0.006,
            "p_controllo_le_0_05": C["differenza"]["p"] <= 0.05}
    out["condizioni"] = cond
    out["promettente"] = bool(all(cond.values()))
    out["negativo_p_le_0_02"] = bool(A["media"] < 0 and A["p_negativo"] <= 0.02)
    out["esito"] = "promettente" if out["promettente"] else "non promettente"
    registra(ID, "A", par, "eventi, 72 ore", len(df), {"media": A["media"], "p": A["p"], "mediana": A["mediana"], "diff_controllo": C["differenza"]["media"],
                                                        "promettente": out["promettente"]}, out["esito"], "variante unica", seme=SEME)
    (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    return out


if __name__ == "__main__":
    o = esegui()
    print(json.dumps({k: o[k] for k in ("eventi_con_perpetuo", "eventi_eseguiti", "esito") if k in o}, ensure_ascii=False))
    if "A" in o:
        a = o["A"]
        print(f"media {a['media']:.4%} [{a['basso']:.4%}, {a['alto']:.4%}] p {a['p']:.4f} mediana {a['mediana']:.4%} controllo diff {o['controllo']['differenza']['media']:.4%} p {o['controllo']['differenza']['p']:.4f}")
        print(o["condizioni"])
