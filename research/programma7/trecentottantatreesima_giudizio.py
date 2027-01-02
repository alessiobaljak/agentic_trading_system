"""Giudizio della prova 383: i controlli che informano e non bloccano («Ricette congelate»), con il programma congelato importato senza cambiarlo.

    python3 -m research.programma7.trecentottantatreesima_giudizio <cartella del giro «tutto»>

La cartella e' quella usata da `trecentottantatreesima tutto`: le previsioni dei modelli gia' salvate si riusano, non si riallena niente.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd

from research.programma7 import trecentottantatreesima as m
from research.src import lettori

DOVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "risultati_trecentottantatreesima")
PERIODI = ("2021", "2022", "2023", "2024", "2021-2024", "2023-2024") + tuple(f"{y}T{q}" for y in (2023, 2024) for q in (1, 2, 3, 4))


def giorno_di(s):
    return pd.to_datetime(np.asarray(s), unit="D")


def dentro(date: pd.DatetimeIndex, p: str) -> np.ndarray:
    y = date.year
    if "T" in p:
        return np.asarray((y == int(p[:4])) & (date.quarter == int(p[-1])))
    a, b = (int(p[:4]), int(p[-4:]))
    return np.asarray((y >= a) & (y <= b))


def mesi_di(x: np.ndarray, d, U) -> dict:
    """{(colonna, mese)} delle monete ammesse almeno un giorno del mese, dal 2021."""
    date = giorno_di(np.arange(d["G"]) + d["t0"]); out = {}
    for g in np.flatnonzero(date.year >= 2021):
        for j in U[g][U[g] >= 0]:
            out.setdefault((int(j), date[g].strftime("%Y-%m")), []).append(int(g))
    return out


def prezzi_due_minuti(d, U):
    """Come ``d['op']``, ma dove ci sono i minuti il prezzo e' l'apertura del minuto HH:02. Rende anche la copertura per anno."""
    P = d["op"].astype(np.float64).copy(); preso = np.zeros((d["G"], d["N"]), bool)
    for (j, mese), giorni in mesi_di(None, d, U).items():
        r = lettori.minuti(d["nomi"][j], mese)
        if r is None:
            continue
        g, x = r
        for k, gg in enumerate(g):
            i = int(gg) - d["t0"]
            if not 0 <= i < d["G"]:
                continue
            v = x[k, 2::60, 0].astype(np.float64); h = slice(i * 24, (i + 1) * 24); ok = np.isfinite(v) & (v > 0) & np.isfinite(P[h, j])
            P[h, j] = np.where(ok, v, P[h, j]); preso[i, j] = ok.any()
    date = giorno_di(np.arange(d["G"]) + d["t0"]); cop = {}
    ammesse = np.zeros((d["G"], d["N"]), bool); a, b = np.nonzero(U >= 0); ammesse[a, U[a, b]] = True
    ammesse &= np.repeat(np.isfinite(d["qv"]) & (d["qv"] > 0), 1, 0)
    for y in (2021, 2022, 2023, 2024):
        s = np.asarray(date.year == y)
        cop[str(y)] = dict(giorni_moneta=float(preso[s][ammesse[s]].mean()), monete_con_tutti_i_giorni=int((ammesse[s].any(0) & ~(ammesse[s] & ~preso[s]).any(0)).sum()), monete=int(ammesse[s].any(0).sum()))
    return P, cop


def misura(z, d, o, p: str, senza5=False) -> dict:
    date = giorno_di(z["giorni"]); s = dentro(date, p); gg = z["gg"][s].copy(); i0 = z["a"] + int(np.flatnonzero(s)[0]) * 24; j0 = i0 + int(s.sum()) * 24
    if senza5:
        # per un trimestre: i cinque giorni migliori del suo anno
        base = dentro(date, p[:4]) if "T" in p else s
        top = np.flatnonzero(base)[np.argsort(-z["gg"][base])[:5]]; gg[np.isin(np.flatnonzero(s), top)] = 0.0
    e = z["eq"][i0:j0]; prima = z["eq"][i0 - 1] if i0 > z["a"] else z["capitale"]; pk = np.maximum(np.maximum.accumulate(e), prima)
    mesi = pd.Series(1 + gg, index=date[s]).groupby(date[s].to_period("M")).prod()
    sp = float((z["sp"][i0:j0] / e).sum()); fn = float((z["fn"][i0:j0] / e).sum())
    tr = z["tr"]; k = (tr[:, 0] >= i0) & (tr[:, 0] < j0); vol = float(np.abs(tr[k, 2] * tr[k, 3]).sum())
    ris = dict(composto=float(np.prod(1 + gg) - 1), somma=float(gg.sum()), sharpe=float(gg.mean() / gg.std() * np.sqrt(365)), mesi=f"{int((mesi > 1).sum())}/{len(mesi)}", giorno_peggiore=float(gg.min()))
    if senza5:
        return ris
    ris.update(discesa=float(1 - (e / pk).min()), discesa_peggiore=float(1 - (z["wo"][i0:j0] / pk).min()), spese=sp, funding=fn, lordo=float(gg.sum()) + sp - fn,
               ordini=int(k.sum()), costo_per_ordine=float(z["sp"][i0:j0].sum() / vol) if vol else 0.0, esposizione=float(z["es"][i0:j0].mean()))
    b = d["dc"][:, d["nomi"].index("BTCUSDT")]; rb = np.r_[np.nan, b[1:] / b[:-1] - 1][z["giorni"][s] - d["t0"]]
    ris["correlazione_bitcoin"] = float(np.corrcoef(gg, np.nan_to_num(rb))[0, 1])
    x = o[dentro(giorno_di(o["giorno"]), p)]; v = x["guadagno"] > 0
    ris["operazioni"] = dict(quante=len(x), vinte=float(v.mean()), vincita_media=float(x.loc[v, "sul_conto"].mean()), perdita_media=float(x.loc[~v, "sul_conto"].mean()), durata_mediana=float(x["durata_ore"].median()), durata_media=float(x["durata_ore"].mean()),
                             peggiore=float(x["sul_conto"].min()), comprate=float(x.loc[x["lato"] > 0, "sul_conto"].sum()), vendute=float(x.loc[x["lato"] < 0, "sul_conto"].sum()))
    return ris


def discesa_al_minuto(z, d) -> dict:
    """I dieci giorni peggiori di ogni blocco, scelti con i prezzi peggiori dentro il giorno, riletti al minuto con le posizioni aperte (chiusure dei minuti; dove mancano, la fine dell'ora)."""
    H = z["b"]; N = d["N"]; e = z["eq"][:H]; a = z["a"]
    pk = np.maximum(np.maximum.accumulate(np.where(np.arange(H) >= a, e, z["capitale"])), z["capitale"])
    peggio = (z["wo"][:H] / pk - 1)[a:].reshape(-1, 24).min(1)
    tr = z["tr"]; q = np.zeros(N); Q = {}; i = 0
    date = giorno_di(z["giorni"]); ris = {}
    scelti = {}
    for p in ("2021-2022", "2023-2024"):
        s = np.flatnonzero(dentro(date, p)); scelti[p] = s[np.argsort(peggio[s])[:10]]
    ore_servono = sorted({a + int(g) * 24 + h for v in scelti.values() for g in v for h in range(24)})
    for t in ore_servono:
        while i < len(tr) and tr[i, 0] <= t:
            q[int(tr[i, 1])] += tr[i, 2]; i += 1
        Q[t] = np.where(np.abs(q) * np.nan_to_num(d["cl"][t]) > 1e-4, q, 0.0)
    cl = pd.DataFrame(d["cl"][:H].astype(np.float64)).ffill().to_numpy(); cache = {}; buchi = tot = 0
    for p, giorni in scelti.items():
        peggiore = (0.0, None)
        for g in giorni:
            data = date[g]; mese = data.strftime("%Y-%m"); t0 = a + int(g) * 24; eqm = np.repeat(e[t0:t0 + 24], 60).astype(np.float64)
            mon = np.flatnonzero(np.any([Q[t0 + h] != 0 for h in range(24)], 0))
            for j in mon:
                if (j, mese) not in cache:
                    cache[j, mese] = lettori.minuti(d["nomi"][j], mese)
                r = cache[j, mese]; tot += 1
                x = None
                if r is not None:
                    k = np.flatnonzero(r[0] == int(z["giorni"][g]))
                    x = r[1][k[0], :, 3].astype(np.float64) if len(k) else None
                if x is None:
                    buchi += 1; continue
                qm = np.repeat([Q[t0 + h][j] for h in range(24)], 60); c = np.repeat(cl[t0:t0 + 24, j], 60)
                eqm += qm * np.nan_to_num(np.where(np.isfinite(x) & (x > 0), x, c) - c)
            v = float(1 - (eqm / np.repeat(pk[t0:t0 + 24], 60)).min())
            if v > peggiore[0]:
                peggiore = (v, data.strftime("%Y-%m-%d"))
        ris[p] = dict(discesa=peggiore[0], giorno=peggiore[1])
    ris["monete_giorno_senza_minuti"] = f"{buchi}/{tot}"
    return ris


def main(cartella):
    usa = list(m.RICETTE); d, U, righe, out, P = m.prepara("tutto", [m.RICETTE[k] for k in usa], cartella); TK = m.scatti(d); vol = out["vol168"].astype(np.float64)
    p2, copertura = prezzi_due_minuti(d, U); print("copertura dei minuti", {k: f"{v['giorni_moneta']:.1%}" for k, v in copertura.items()}, flush=True)
    U50 = m.universo(d, 50); tra50 = np.zeros((d["G"], d["N"] + 1), bool)
    for g in range(d["G"]):
        tra50[g, U50[g][U50[g] >= 0]] = True
    idx = U[righe // 24]; solo50 = tra50[(righe // 24)[:, None], np.where(idx < 0, d["N"], idx)]
    tutto = dict(copertura_minuti=copertura, mancano=[list(x) for x in d["mancano"]])
    for k in usa:
        r = m.RICETTE[k]; A = m.guadagno_atteso(r, P, vol) if r["tipo"] == "modelli" else m.formula(r, out, vol); ris = {}
        controlli = {"base": (A, {}), "due minuti dopo e uno scatto": (A, dict(prezzi=p2, scatto_x=1.0)), "scarto 0,10%": (A, dict(scarto_x=5.0)), "un'ora dopo": (A, dict(ritardo=1)),
                     "tetto 0,5% del volume": (A, dict(capienza=.005)), "solo le 50 piu' scambiate": (np.where(solo50, A, np.nan), {}), "conto da 10.000": (A, dict(capitale=10000.0))}
        for nome, (a_, kw) in controlli.items():
            z = m.esegui(d, U, righe, a_, out, r, scatto=TK, **kw); o = m.operazioni(z, d)
            ris[nome] = {p: misura(z, d, o, p) for p in PERIODI}
            w = m.settimane(z); ris[nome]["settimane_2023-2024"] = dict(t=m._t_robusto(w[w.index >= 19359]), positive=float((w[w.index >= 19359] > 0).mean()), quante=int((w.index >= 19359).sum()))
            ris[nome]["saltati_per_minimi"] = int(z["ct"][3]); ris[nome]["stop"] = int(z["ct"][2]); ris[nome]["monete_finite"] = int(z["ct"][4]); ris[nome]["conto_finale"] = float(z["eq"][-1])
            if nome != "base" and nome != "conto da 10.000":
                ris.setdefault("voti", {})[nome] = w
            if nome == "base":
                ris["senza i cinque giorni migliori"] = {p: misura(z, d, o, p, senza5=True) for p in PERIODI}
                ris["discesa_al_minuto"] = discesa_al_minuto(z, d); ris.setdefault("voti", {})["base"] = w
            if nome == "conto da 10.000":
                ris.setdefault("voti", {})[nome] = w
        tutto[k] = ris
        print(k, "fatta", flush=True)
    voti = {}
    for nome in tutto["A"]["voti"]:
        e = m.voto({k: tutto[k]["voti"][nome] for k in usa})
        voti[nome] = {q: {k: {c: v[c] for c in ("probabilita", "t", "esito", "per_anno", "ogni_anno_positivo")} for k, v in x.items()} for q, x in e.items()}
    for k in usa:
        del tutto[k]["voti"]
    tutto["voti_dei_controlli"] = voti
    json.dump(tutto, open(os.path.join(DOVE, "giudizio_controlli.json"), "w"), indent=1, ensure_ascii=False, default=str)
    righe_ = [dict(ricetta=k, controllo=n, periodo=p, **{c: v for c, v in tutto[k][n][p].items() if c != "operazioni"}, **{"op_" + c: v for c, v in tutto[k][n][p].get("operazioni", {}).items()})
              for k in usa for n in tutto[k] if isinstance(tutto[k][n], dict) and "2023" in tutto[k][n] for p in PERIODI]
    pd.DataFrame(righe_).to_csv(os.path.join(DOVE, "giudizio_controlli.csv"), index=False, float_format="%.6g")


if __name__ == "__main__":
    main(sys.argv[1])
