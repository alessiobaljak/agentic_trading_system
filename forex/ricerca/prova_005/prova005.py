"""Prova 005 (forex): giorni di movimento anomalo, ordini a stop dalle 19:00 alle 15:00 di New York, uscita alle 16:00.
python3 -m forex.ricerca.prova_005.prova005   (letture in AMBIGUITA.md; nessun caso casuale nel calcolo)"""
from __future__ import annotations
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese, esame as E
from forex.ricerca.coppie import PRINCIPALI, INCROCI
from forex.ricerca.vault import controlla_serie

QUI = Path(__file__).parent
COPPIE = sorted(PRINCIPALI + INCROCI)
VERSIONI = {"A": (2.0, True), "B": (1.5, True), "C": (2.0, False)}
CAL = dati.calendario()
QUOTA, TOT, PER_VALUTA = 0.5, 10, 4
I19, I15, I16 = 120, 1320, 1380                 # minuti dalle 17:00 di New York del giorno prima
MODI = ("base", "meta", "cara", "doppia", "tutte3")


def prepara(c: str) -> dict:
    d = dati.minuti(c)
    loc = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)
    giorno = loc.normalize(); s = (loc.hour * 60 + loc.minute).to_numpy()
    codici, primi = np.unique(giorno.to_numpy(), return_index=True)
    fine = np.append(primi[1:], len(d))
    chiusura = dati.giorni(c)["c"].reindex(CAL)
    r = chiusura / chiusura.shift(1) - 1
    finestra = r.shift(1).rolling(50, min_periods=40)
    return dict(t=d.index.to_numpy(), o=d.o.to_numpy(), h=d.h.to_numpy(), l=d.l.to_numpy(), c=d.c.to_numpy(), s=s, g=giorno.to_numpy(),
                giorni=codici, da=primi, a=fine, P=chiusura.shift(1).to_numpy(), m=finestra.mean().to_numpy(), sd=finestra.std().to_numpy())


def uscita(x: dict, j: int, b: int, lato: int, P: float, stop: bool):
    """Dall'entrata (minuto j) all'uscita; b = fine del giorno. Ritorna (indice, prezzo grezzo, allo stop)."""
    e = j + int(np.searchsorted(x["s"][j:b], I16)) ; e = min(e, len(x["t"]) - 1)
    if stop:
        if (x["l"][j] <= P) if lato > 0 else (x["h"][j] >= P): return j, P, True
        tocca = (x["l"][j + 1:e] <= P) if lato > 0 else (x["h"][j + 1:e] >= P)
        if tocca.any():
            k = j + 1 + int(tocca.argmax())
            return k, (min(x["o"][k], P) if lato > 0 else max(x["o"][k], P)), True
    return e, x["o"][e], False


def candidati(c: str, x: dict, n: int, k: float, stop: bool, conta: dict) -> list:
    """L'operazione (al più una) del giorno n-esimo dei dati."""
    giorno, a, b = pd.Timestamp(x["giorni"][n]), x["da"][n], x["a"][n]
    if giorno.dayofweek > 4: return []
    i = CAL.searchsorted(giorno)
    if i < 50 or i >= len(CAL): return []
    P, m, sd = x["P"][i], x["m"][i], x["sd"][i]
    if not (np.isfinite(P) and np.isfinite(m) and np.isfinite(sd)):
        conta["senza_P_o_rendimenti"] += 1; return []
    s = x["s"][a:b]
    i0, i1 = a + int(np.searchsorted(s, I19)), a + int(np.searchsorted(s, I15))
    if i0 >= i1:
        conta["senza_minuti_19_15"] += 1; return []
    if x["s"][i0] == I19: p19 = x["o"][i0]
    else: p19 = x["c"][i0 - 1] if i0 > a else P
    su, giu = P * (1 + m + k * sd), P * (1 + m - k * sd)
    metti = {1: p19 < su, -1: p19 > giu}
    conta["lati_non_messi"] += (not metti[1]) + (not metti[-1])
    tocco = {}
    if metti[1]:
        q = x["h"][i0:i1] >= su
        if q.any(): tocco[1] = i0 + int(q.argmax())
    if metti[-1]:
        q = x["l"][i0:i1] <= giu
        if q.any(): tocco[-1] = i0 + int(q.argmax())
    if not tocco: return []
    j = min(tocco.values()); lati = [l for l, v in tocco.items() if v == j]
    if len(lati) == 2:
        conta["due_livelli_stesso_minuto"] += 1
        if x["o"][j] >= su: lati = [1]
        elif x["o"][j] <= giu: lati = [-1]
    prove = []
    for lato in lati:
        livello = su if lato > 0 else giu
        E0 = max(x["o"][j], livello) if lato > 0 else min(x["o"][j], livello)
        e, X0, allo_stop = uscita(x, j, b, lato, P, stop)
        prove.append(dict(coppia=c, giorno=giorno, lato=lato, j=j, e=e, te=x["t"][j], tx=x["t"][e], se=int(x["s"][j]), sx=int(x["s"][e]),
                          gx=pd.Timestamp(x["g"][e]), P=P, livello=livello, E=E0, X=X0, stop=allo_stop, salto=E0 != livello,
                          P_vecchio=bool(a > 0 and x["s"][a - 1] < I16)))
    return [min(prove, key=lambda q: q["lato"] * (q["X"] / q["E"] - 1))]


def in_finestra(s: int) -> bool:
    return 930 <= s < 935 or 1260 <= s < 1265


def costi(q: dict, d_e: float, d_x: float, sc: float, modo: str):
    """Prezzi effettivi di entrata e uscita: ritorna (entrata, uscita, differenza pagata, scarto pagato)."""
    me, mx = (3 if in_finestra(q["se"]) else 1), (3 if in_finestra(q["sx"]) else 1)
    lato = q["lato"]
    if modo == "tutte3": me = 3
    se, sx = sc * me, sc * mx
    if modo == "meta":
        de, dx = d_e * me / 2, d_x * mx / 2
    else:
        d = max(d_e, d_x) if modo == "cara" else (d_e if lato > 0 else d_x)
        d *= 3 if max(me, mx) == 3 else 1
        d *= 2 if modo == "doppia" else 1
        de, dx = (d, 0.0) if lato > 0 else (0.0, d)
    ent = q["E"] * (1 + lato * de) * (1 + lato * se)
    usc = q["X"] * (1 - lato * dx) * (1 - lato * sx)
    return ent, usc, de + dx, se + sx


def risultato(ops: list, x: dict) -> None:
    """Aggiunge a ogni operazione accettata il guadagno netto e lordo in frazione del valore della posizione."""
    c = ops[0]["coppia"]
    fx = dati.in_dollari(c[3:]); sc = spese.scarto(c)
    d_e = spese.differenza(c, [q["te"] for q in ops]); d_x = spese.differenza(c, [q["tx"] for q in ops])
    for q, a, b in zip(ops, d_e, d_x):
        prima = fx.index.searchsorted(q["giorno"]) - 1
        fin = fx.index.searchsorted(q["gx"], side="right") - 1
        camb = fx.iloc[fin] / fx.iloc[prima]
        notti = np.zeros(0)
        if q["gx"] > q["giorno"]:
            gg = pd.bdate_range(q["giorno"], q["gx"] - pd.Timedelta(days=1))
            if len(gg): notti = spese.notte(c, gg, q["lato"])
        q["notte_pagata"] = float(-notti[notti < 0].sum() * camb); q["notte_incassata"] = float(notti[notti > 0].sum() * camb)
        q["lordo"] = float(q["lato"] * (q["X"] / q["E"] - 1) * camb)
        for modo in MODI:
            ent, usc, diff, sca = costi(q, a, b, sc, modo)
            q["netto_" + modo] = float(q["lato"] * (usc / ent - 1) * camb + q["notte_incassata"] - q["notte_pagata"])
            if modo == "base": q["differenza"], q["scarto"], q["entrata_eff"], q["uscita_eff"] = diff, sca, ent, usc
        q["d_entrata"], q["d_uscita"], q["camb"] = float(a), float(b), float(camb)
        # posizioni che passano le 17:00: valutate all'ultimo prezzo di ogni giorno in mezzo
        q["in_mezzo"] = []
        if q["gx"] > q["giorno"]:
            for n in np.where((x["giorni"] >= np.datetime64(q["giorno"])) & (x["giorni"] < np.datetime64(q["gx"])))[0]:
                q["in_mezzo"].append((pd.Timestamp(x["giorni"][n]), float(q["lato"] * (x["c"][x["a"][n] - 1] / q["entrata_eff"] - 1) * camb)))


def una_coppia(c: str):
    x = prepara(c); out, conte = {}, {}
    for v, (k, stop) in VERSIONI.items():
        conta = dict(senza_P_o_rendimenti=0, senza_minuti_19_15=0, lati_non_messi=0, due_livelli_stesso_minuto=0)
        ops = [q for n in range(len(x["giorni"])) for q in candidati(c, x, n, k, stop, conta)]
        if ops: risultato(ops, x)
        out[v], conte[v] = ops, conta
    return c, out, conte


def tetti(cand: list):
    """Ordine di riempimento, a parità di minuto alfabetico: al più 10 posizioni e 4 per valuta e verso."""
    aperte, si, no, massimo = [], [], dict(totale=0, valuta=0), 0
    for q in sorted(cand, key=lambda q: (q["te"], q["coppia"])):
        aperte = [p for p in aperte if p["tx"] >= q["te"]]
        gambe = lambda p: {(p["coppia"][:3], p["lato"]), (p["coppia"][3:], -p["lato"])}
        if len(aperte) >= TOT: no["totale"] += 1; continue
        if any(sum(g in gambe(p) for p in aperte) >= PER_VALUTA for g in gambe(q)): no["valuta"] += 1; continue
        aperte.append(q); si.append(q); massimo = max(massimo, len(aperte))
    return si, no, massimo


def serie(ops: list, modo: str = "base") -> pd.Series:
    v = np.zeros(len(CAL)); posto = lambda g: min(CAL.searchsorted(g), len(CAL) - 1)
    for q in ops:
        prima = 0.0
        for g, val in q["in_mezzo"]:
            v[posto(g)] += QUOTA * (val - prima); prima = val
        v[posto(q["gx"] if q["gx"] > q["giorno"] else q["giorno"])] += QUOTA * (q["netto_" + modo] - prima)
    return pd.Series(v, index=CAL, name="netto")


def main():
    with ProcessPoolExecutor(2) as ex: ris = list(ex.map(una_coppia, COPPIE))
    acc, info, ss = {}, {}, {}
    for v in VERSIONI:
        cand = [q for _, out, _ in ris for q in out[v]]
        acc[v], no, massimo = tetti(cand)
        conta = {k: sum(cont[v][k] for _, _, cont in ris) for k in ris[0][2][v]}
        info[v] = dict(candidate=len(cand), rifiutate_totale=no["totale"], rifiutate_valuta=no["valuta"], max_aperte=massimo, **conta)
        ss[v] = serie(acc[v]); controlla_serie(ss[v])
    sharpe = [E.sharpe(ss[v]) for v in VERSIONI]
    ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M")
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    righe = []
    for v, (k, stop) in VERSIONI.items():
        e = E.esame(ss[v], sharpe); ops = acc[v]
        ss[v].rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10g")
        t = pd.DataFrame(ops)
        t.assign(entrata=t.te, uscita=t.tx)[["coppia", "giorno", "entrata", "uscita", "lato", "stop", "lordo", "differenza", "scarto",
                                            "notte_pagata", "notte_incassata", "netto_base"]].rename(columns={"netto_base": "netto"}).to_csv(
            QUI / f"operazioni_{v}.csv", index=False, float_format="%.8g")
        righe.append(dict(ora=ora, commit=commit, versione=v, k=k, stop_a_P=stop, operazioni=len(ops), rendimento_annuo=e["rendimento_annuo"],
                          discesa_max=e["discesa_max"], sharpe=e["sharpe"], t_robusto=e["t_robusto"], probabilita=e["probabilita"],
                          anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])), esame=e["scritta"], nota=""))
        info[v]["esame"] = e
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False, float_format="%.6g")
    pd.to_pickle(dict(acc=acc, info=info, serie=ss, sharpe=sharpe), QUI.parent / "dati" / "p005" / "stato.pkl")
    for r in righe: print(r["versione"], r["operazioni"], f"{r['rendimento_annuo']:.4f} dd {r['discesa_max']:.3f} sh {r['sharpe']:.2f}", r["esame"])


if __name__ == "__main__":
    main()
