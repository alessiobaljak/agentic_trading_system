"""Prova 053, passo 2: quote e conto. Usa solo i file di prepara.py (dati/p053)."""
import sys
from pathlib import Path
RADICE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RADICE))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from forex.ricerca import spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI, SCANDINAVE, EMERGENTI, LEGATE, ASIA
from forex.ricerca.dati import calendario
from prepara import TMP, W, CAL, forti

VERSIONI = {"A": (1, 3, 6, 9, 12), "B": (1, 3, 12), "C": (12,)}
GRUPPI = {"48": list(TUTTE), "28": [c for c in TUTTE if c in PRINCIPALI + INCROCI]}
GRUPPI["20"] = [c for c in TUTTE if c not in GRUPPI["28"]]
CONTO, LEVA = 10_000.0, 5.0
PREP = {c: pd.read_pickle(TMP / f"prep_{c}.pkl") for c in TUTTE}
T, POS = len(CAL), {g: i for i, g in enumerate(CAL)}


def cambi():
    """Dollari per unità di ogni valuta, ultimo prezzo prima delle 17:00 del giorno prima, sui giorni di CAL."""
    out = {}
    for v in {x for c in TUTTE for x in (c[:3], c[3:])}:
        if v == "USD": s = pd.Series(1.0, index=W)
        elif v + "USD" in PREP: s = PREP[v + "USD"]["giorni"]["c17"]
        else: s = 1 / PREP["USD" + v]["giorni"]["c17"]
        out[v] = s.ffill().shift(1).reindex(CAL).to_numpy()
    return out


FX = cambi()


def pesi(coppie, versione, sola=False):
    """Valore voluto, in volte il conto, per mese e coppia; NaN = manca un dato, la coppia resta com'era. Nessun rendimento qui."""
    h = VERSIONI[versione]
    out = np.full((108, len(coppie)), np.nan)
    for j, c in enumerate(coppie):
        m = PREP[c]["mesi"]
        s = m[[f"s{x}" for x in h]].mean(axis=1, skipna=False).to_numpy()
        out[:, j] = s if sola else s * np.minimum(0.40 / m["sigma"].to_numpy(), 8) / len(coppie)
    return out


def simula(coppie, versione, sola=False, diff_per=1.0, lira=0.0, spese_on=1.0, dettagli=False):
    N = len(coppie)
    P = [PREP[c] for c in coppie]
    c17 = np.column_stack([p["giorni"]["c17"].ffill().reindex(CAL).to_numpy() for p in P])
    c9 = np.column_stack([p["giorni"]["c9"].ffill().reindex(CAL).to_numpy() for p in P])
    fx = np.column_stack([FX[c[3:]] for c in coppie])
    voluto = pesi(coppie, versione, sola)
    giorno = np.array([[POS[g] for g in p["mesi"]["giorno"]] for p in P]).T
    prezzo = np.column_stack([p["mesi"]["prezzo"].to_numpy() for p in P])
    forte = np.column_stack([p["mesi"]["forti"].to_numpy(bool) for p in P])
    istante = np.column_stack([p["mesi"]["istante"].to_numpy() for p in P])
    diff = np.column_stack([spese.differenza(c, p["mesi"]["istante"], p["mesi"]["forti"].to_numpy(bool)) for c, p in zip(coppie, P)]) * diff_per * spese_on
    sc = np.array([spese.scarto(c) for c in coppie]) * spese_on
    margine = np.array([max(spese.MARGINE.get(c[:3], spese.MARGINE_BASE), spese.MARGINE.get(c[3:], spese.MARGINE_BASE)) for c in coppie])
    notti = np.column_stack([np.where(CAL.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1) for c in coppie])
    mg = margine * notti / 360 * spese_on
    tassi_diff = np.column_stack([spese.notte(c, CAL, 1) for c in coppie]) * spese_on + mg     # solo differenza dei tassi, per chi compra
    extra = np.array([lira if c in ("USDTRY", "EURTRY") else 0.0 for c in coppie]) * notti / 360

    # chiusura finale
    fin_p = np.array([p["finale"][1] for p in P])
    fin_t = pd.DatetimeIndex([p["finale"][0] for p in P])
    fin_f = forti(fin_t)
    fin_d = np.array([spese.differenza(c, [t], [f])[0] for c, t, f in zip(coppie, fin_t, fin_f)]) * diff_per * spese_on

    voci = ("lordo", "differenza", "scarto", "interessi", "margine")
    R = {v: np.zeros((T, N)) for v in voci}                      # in frazione del conto del giorno prima
    netto, E_serie, lordo_espo = np.zeros(T), np.zeros(T), np.zeros(T)
    valute = sorted({x for c in coppie for x in (c[:3], c[3:])})
    inc = np.array([[(c[:3] == v) - (c[3:] == v) for c in coppie] for v in valute], float)
    netta = np.zeros((T, len(valute)))
    ordini, aperto_max_cambio = [], 0.0
    u, mark, E = np.zeros(N), c17[0].copy(), CONTO
    tracce = {"u0": np.zeros((T, N)), "u1": np.zeros((T, N)), "mark": np.zeros((T, N)), "E0": np.zeros(T), "ex": []} if dettagli else None
    riga_di = {}                                                  # coppia -> ultimo ordine, per i guadagni del periodo

    for t in range(T):
        E0, f = E, fx[t]
        usd = {v: np.zeros(N) for v in voci}
        if dettagli:
            tracce["u0"][t], tracce["mark"][t], tracce["E0"][t] = u, mark, E0
        qui = np.argwhere(giorno == t)
        if len(qui):
            for mese in sorted(set(qui[:, 0])):
                js = qui[qui[:, 0] == mese, 1]
                ora = np.where(np.isnan(c9[t]), mark, c9[t])
                ora[js] = prezzo[mese, js]
                Em = E0 + float(np.sum(u * (ora - mark) * f))
                w = voluto[mese].copy()
                tieni = np.isnan(w)
                w[tieni] = (u * ora * f / Em)[tieni]
                somma = np.abs(w).sum()
                if somma > LEVA:
                    w *= LEVA / somma
                aperto_max_cambio = max(aperto_max_cambio, float(np.abs(w).sum()))
                for j in js:
                    if np.isnan(voluto[mese, j]) and somma <= LEVA:
                        continue
                    nuovo = w[j] * Em / (ora[j] * f[j])
                    d = nuovo - u[j]
                    if d == 0:
                        continue
                    pre = u[j] * (ora[j] - mark[j]) * f[j]
                    valore = abs(d) * ora[j] * f[j]
                    usd["lordo"][j] += pre
                    usd["differenza"][j] -= max(d, 0) * ora[j] * f[j] * diff[mese, j]
                    usd["scarto"][j] -= valore * sc[j] * (3 if forte[mese, j] else 1)
                    if dettagli:
                        costo = max(d, 0) * ora[j] * f[j] * diff[mese, j] + valore * sc[j] * (3 if forte[mese, j] else 1)
                        tracce["ex"].append((t, j, istante[mese, j], ora[j], costo))
                        riga_di[j] = len(ordini)
                        ordini.append({"ora": istante[mese, j], "coppia": coppie[j], "ordine": d * ora[j] * f[j] / Em, "posizione": nuovo * ora[j] * f[j] / Em,
                                       "prima": u[j], "dopo": nuovo, "t": t, "j": j})
                    u[j], mark[j] = nuovo, ora[j]
        if dettagli:
            tracce["u1"][t] = u
        ultimo = t == T - 1
        chiusura = fin_p if ultimo else np.where(np.isnan(c17[t]), mark, c17[t])
        usd["lordo"] += u * (chiusura - mark) * f
        mark = chiusura.copy()
        if ultimo:
            usd["differenza"] -= np.maximum(-u, 0) * fin_p * f * fin_d
            usd["scarto"] -= np.abs(u) * fin_p * f * sc * np.where(fin_f, 3, 1)
            u = np.zeros(N)
        else:
            val = np.abs(u) * chiusura * f
            usd["interessi"] = np.sign(u) * tassi_diff[t] * val - np.where(u > 0, extra[t], 0.0) * val
            usd["margine"] = -mg[t] * val * (u != 0)
        E = E0 + sum(float(usd[v].sum()) for v in voci)
        if E <= 0:
            raise RuntimeError(f"conto azzerato il {CAL[t].date()}")
        for v in voci:
            R[v][t] = usd[v] / E0
        netto[t], E_serie[t] = E / E0 - 1, E
        esp = u * chiusura * f / E
        lordo_espo[t] = np.abs(esp).sum()
        netta[t] = inc @ esp
    idx = CAL
    ris = {"serie": pd.Series(netto, index=idx), "voci": {v: pd.DataFrame(R[v], index=idx, columns=coppie) for v in voci},
           "aperto": pd.Series(lordo_espo, index=idx), "netta": pd.DataFrame(netta, index=idx, columns=valute), "aperto_max_cambio": aperto_max_cambio}
    ris["coppie"] = sum(ris["voci"].values())
    if dettagli:
        ris["ordini"], ris["tracce"] = ordini, tracce
    return ris
