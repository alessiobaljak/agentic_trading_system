"""Qualcun altro fa già la stessa cosa? (domanda del proprietario, 27 dicembre 2026).

Se altri seguono la logica di F5 con le stesse regole, il lunedì a mezzanotte UTC comprano e vendono le nostre stesse monete, e devono lasciare tracce:
  1. più scambi del solito in quell'ora sulle monete che F5 ordina (contro le altre monete delle 100, e contro la stessa ora degli altri sei giorni);
  2. più acquisti a mercato sulle monete da comprare che su quelle da vendere (in USDT);
  3. il prezzo che si muove nel verso degli ordini in quell'ora e poi torna indietro.
Ogni misura è la stessa cosa fatta il lunedì meno la media delle altre sei mezzanotti (da martedì a domenica dopo, con gli stessi ordini). Dagli acquisti a mercato e dagli scambi in più si stima quanto capitale
altrui servirebbe a spiegarli (ogni moneta pesa secondo quanto un ordine si vedrebbe nei suoi scambi: le piccole contano di più) e qual è il capitale più piccolo che la misura vedrebbe (due volte l'errore, blocchi di
4 settimane). Poi: quanto rende ogni anno il motore di F5 (il funding incassato), che una folla farebbe scendere, e quanto peserebbe una folla sulle posizioni aperte. È una descrizione di F5, che è già scelta e gira nel paper: non sceglie e non cambia niente.
Uso: python3 -m research.miglioramenti.misure_f5.affollamento"""
from __future__ import annotations

import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
PRIMA, DOPO = 6, 7 * 24          # ore caricate prima e dopo ogni lunedì
SPOSTAMENTI = (0, 1, 2, 3, 4, 5, 6)     # 0 = lunedì; gli altri sono i sei giorni di confronto
FINESTRE = (1, 6, 24)           # ore dalla mezzanotte in cui la folla potrebbe comprare e vendere
COL = ["open", "close", "quote_volume", "netto"]


def ore_scambi(s: str) -> pd.DataFrame:
    """Candele da 1 ora con gli scambi in USDT e gli acquisti meno le vendite a mercato in USDT (`netto`); stesse fonti di `esecuzione.ore_di`."""
    from research.programma5.strumenti import motore5 as m5
    from research.programma6 import dati as d6, quarta as qa, seconda as sc
    base, _, al = sc.simbolo_base(s)
    b = d6.barre(base, "1h")
    out = pd.DataFrame(columns=COL, dtype=float)
    if not b.empty:
        out = b[["open", "close", "quote_volume"]].astype(float).copy()
        out["netto"] = b["quote_volume"] * (2 * b["buy"] / b["volume"].where(b["volume"] > 0) - 1)
        out.index = (b["minuto"].to_numpy() // 60).astype(np.int64)
    file = sorted((qa.DATI / base / "ore").glob("*.zip"))
    if file:
        z = pd.concat([m5._csv_da_zip(p, m5.KLINE) for p in file], ignore_index=True)
        z["ora"] = m5._ms(z["open_time"]) // 3_600_000
        z = z.drop_duplicates("ora", keep="last").set_index("ora").sort_index()
        v = z["volume"].astype(float)
        z = z.assign(netto=z["quote_volume"].astype(float) * (2 * z["taker_buy_volume"].astype(float) / v.where(v > 0) - 1))[COL].astype(float)
        out = z if out.empty else out.combine_first(z)
    out = out.sort_index()
    return out if al is None or out.empty else out[out.index < al * 24]


def _una(a):
    s, lunedi = a
    o = ore_scambi(s)
    if o.empty:
        return s, None
    idx = (lunedi[:, None] * 24 + np.arange(-PRIMA, DOPO)[None, :])
    return s, np.stack([o[c].reindex(idx.ravel()).to_numpy(float).reshape(idx.shape) for c in COL]).astype(np.float32)


def ordini_con_segno(pan, lun, W):
    """Per ogni lunedì, peso nuovo meno il peso di prima lasciato correre (al 300%, con segno)."""
    O = np.asarray(pan["open"], float)
    D = np.zeros_like(W)
    for k in range(1, len(lun)):
        r = np.nan_to_num(O[lun[k]] / O[lun[k - 1]] - 1)
        x = np.nan_to_num(W[k - 1])
        D[k] = np.nan_to_num(W[k]) - x * (1 + r) / (1 + float(x @ r))
    D[np.abs(D) < 1e-4] = 0
    return D


def settimana(D, U, A) -> np.ndarray:
    """Per una settimana: matrice (spostamento, misura). A = (colonna, moneta, ora)."""
    op, cl, qv, ne = A
    out = np.full((len(SPOSTAMENTI), 7), np.nan)
    q = np.abs(D)
    for i, g in enumerate(SPOSTAMENTI):
        h = PRIMA + 24 * g
        if h + 6 > op.shape[1]:
            continue
        v = qv[:, h]
        ok = np.isfinite(v) & (v > 0) & np.isfinite(ne[:, h]) & np.isfinite(op[:, h]) & np.isfinite(cl[:, h]) & np.isfinite(op[:, h - PRIMA]) & np.isfinite(cl[:, h + 5])
        nostre, altre = ok & (D != 0), ok & (D == 0) & U
        if nostre.sum() < 20 or altre.sum() < 10:
            continue
        w = np.where(nostre, D, 0) / q[nostre].sum()
        out[i] = [np.log(v[nostre]).mean(), np.log(v[altre]).mean(), float((np.sign(D) * np.nan_to_num(ne[:, h]))[nostre].sum()),
                  float((w * np.nan_to_num(ne[:, h] / v))[nostre].sum()), float((w * np.nan_to_num(op[:, h] / op[:, h - PRIMA] - 1)).sum()),
                  float((w * np.nan_to_num(cl[:, h] / op[:, h] - 1)).sum()), float((w * np.nan_to_num(cl[:, h + 5] / cl[:, h] - 1)).sum())]
    return out


def tracce(D, U, A, ore: int, folla: float = 0.0) -> np.ndarray:
    """Numeratori e denominatori della stima del capitale altrui, per spostamento: acquisti netti a mercato (2) e scambi in più (2). `folla` = capitale finto aggiunto il lunedì (controllo).
    1) netto/scambi = C x ordine/scambi. 2) log(scambi del giorno / mediana degli altri giorni) = comune + dimensione della moneta + C x |ordine|/mediana."""
    _, _, qv, ne = (np.asarray(a, float) for a in A)
    V = np.stack([qv[:, PRIMA + 24 * g:PRIMA + 24 * g + ore].sum(1) for g in SPOSTAMENTI], 1)          # somma: NaN se manca un'ora
    N = np.stack([ne[:, PRIMA + 24 * g:PRIMA + 24 * g + ore].sum(1) for g in SPOSTAMENTI], 1)
    V[:, 0] += folla * np.abs(D)
    N[:, 0] += folla * D
    ok = U & np.isfinite(V).all(1) & (V > 0).all(1) & np.isfinite(N).all(1)
    out = np.full((len(SPOSTAMENTI), 4), np.nan)
    if (ok & (D != 0)).sum() < 20 or (ok & (D == 0)).sum() < 10:
        return out
    d, V, N = D[ok], V[ok], N[ok]
    for i in range(len(SPOSTAMENTI)):
        x, y = d / V[:, i], N[:, i] / V[:, i]
        base = np.median(np.delete(V, i, axis=1), axis=1)
        M = np.column_stack([np.ones(len(d)), np.log(base), np.log(base) ** 2])
        a, b = np.abs(d) / base, np.log(V[:, i] / base)
        a = a - M @ np.linalg.lstsq(M, a, rcond=None)[0]
        out[i] = (x * y).sum(), (x * x).sum(), (a * b).sum(), (a * a).sum()
    return out


def media_errore(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return (float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x))), len(x)) if len(x) > 3 else (float("nan"), float("nan"), len(x))


def capitale(X, a: int, b: int, giri: int = 2000, seme: int = 327) -> tuple:
    """Capitale altrui (USDT) che spiega il lunedì meno gli altri giorni, con l'errore a blocchi di 4 settimane: stima unica = somma dei numeratori / somma dei denominatori."""
    ok = np.isfinite(X[:, :, a]).all(1)
    N, M = X[ok][:, :, a], X[ok][:, :, b]
    stima = lambda i: N[i, 0].sum() / M[i, 0].sum() - np.mean([N[i, g].sum() / M[i, g].sum() for g in range(1, N.shape[1])])
    n = len(N)
    bl = [np.arange(i, min(i + 4, n)) for i in range(0, n, 4)]
    rng = np.random.default_rng(seme)
    prove = [stima(np.concatenate([bl[j] for j in rng.integers(0, len(bl), len(bl))])) for _ in range(giri)]
    return float(stima(np.arange(n))), float(np.std(prove)), n


def riassunto(X) -> dict:
    """X = (settimana, spostamento, misura)."""
    diff = lambda m: X[:, 0, m] - np.nanmean(X[:, 1:, m], axis=1)          # il lunedì meno gli altri sei giorni
    nostre, altre = diff(0), diff(1)
    r = {"scambi_nostre_monete_pct": media_errore(nostre), "scambi_altre_monete_pct": media_errore(altre), "scambi_in_piu_solo_nostre_pct": media_errore(nostre - altre),
         "netto_usdt": media_errore(diff(2)), "netto_quota": media_errore(diff(3)), "prezzo_6_ore_prima": media_errore(diff(4)), "prezzo_nell_ora": media_errore(diff(5)), "prezzo_5_ore_dopo": media_errore(diff(6))}
    return r


def motore(pan, lun, W, righe) -> dict:
    """Per anno, in punti di conto (somma delle settimane, prima delle spese): funding incassato e guadagno di prezzo dei pesi del lunedì; e la forbice del funding in % a settimana."""
    O, F = np.asarray(pan["open"], float), np.nan_to_num(np.asarray(pan["funding"], float))
    fuori = {}
    for k in righe:
        if k + 1 >= len(lun):
            continue
        a, b = lun[k], lun[k + 1]
        w, f = W[k], F[a:b].sum(0)
        an = int((np.datetime64(0, "D") + int(a + pan["t0"])).astype("datetime64[Y]").astype(int) + 1970)
        fuori.setdefault(an, []).append((-float(w @ f), float(w @ np.nan_to_num(O[b] / O[a] - 1)), -float(w @ f) / 1.5))
    return {an: {"funding": 100 * sum(x[0] for x in v), "prezzo": 100 * sum(x[1] for x in v), "forbice_settimana": 100 * float(np.mean([x[2] for x in v])), "settimane": len(v)} for an, v in sorted(fuori.items())}


def posizioni_aperte(pan, lun, W, righe, capitale_folla: float = 1e6) -> dict:
    """Le posizioni di una folla da 1 milione di USDT (al 300%) in % delle posizioni aperte di ogni moneta, nelle ultime 26 settimane con il dato."""
    from research.programma6.quattordicesima import DATI_M
    q = []
    for j in np.flatnonzero((W[righe[-30:]] != 0).any(0)):
        f = DATI_M / f"{pan['simboli'][j]}.pkl"
        if not f.exists():
            continue
        d = pd.read_pickle(f)["oi_valore_fine"]
        for k in righe[-30:]:
            v = d.get(lun[k] + pan["t0"] - 1, np.nan)
            if W[k, j] and np.isfinite(v) and v > 0:
                q.append((abs(W[k, j]) * capitale_folla / v, abs(W[k, j])))
    q = np.array(q)
    return {"casi": len(q), "mediana": float(np.median(q[:, 0])), "95": float(np.quantile(q[:, 0], .95)), "valore_oltre_1_per_cento": float(q[q[:, 0] > .01, 1].sum() / q[:, 1].sum())}


def scrivi(ris) -> None:
    n = lambda x: f"{x:,.0f}".replace(",", ".")
    c = ris["capitale_altrui"]
    u = c[1]["ultime 26"]["acquisti"]
    allarme = u[0] > 200_000 and u[0] > 3 * u[1]
    L = ["# Qualcun altro fa già la stessa cosa di F5? (idea 325)", "", f"Lunedì a mezzanotte contro le altre sei mezzanotti, sulle monete che F5 ordina; {ris['settimane']} settimane fino al {ris['ultimo_lunedi']}. Script `affollamento.py`.", "",
         f"**Ultime 26 settimane: {n(u[0])} ± {n(u[1])} USDT di capitale altrui con ordini a mercato nella prima ora. {'ALLARME: una folla si vede' if allarme else 'Nessuna folla'}** (allarme sopra 200.000 USDT e tre volte l'errore).", "",
         "## Capitale altrui che spiega gli acquisti a mercato in più nel verso di F5 (USDT, ± errore)", "", "| periodo | prima ora | prime 6 ore | 24 ore |", "|---|---|---|---|"]
    L += [f"| {a} | " + " | ".join(f"{n(c[o][a]['acquisti'][0])} ± {n(c[o][a]['acquisti'][1])}" for o in FINESTRE) + " |" for a in c[1]]
    L += ["", "Con gli scambi in più invece degli acquisti (vede anche gli ordini limite, ma è molto più rumorosa), prima ora: " + "; ".join(f"{a} {n(t['scambi'][0])} ± {n(t['scambi'][1])}" for a, t in c[1].items()) + ".", "",
          "Controllo con una folla finta aggiunta ai dati dal 2022: " + "; ".join(f"messi {n(float(C))}, trovati {n(t['acquisti'][0])} ± {n(t['acquisti'][1])}" for C, t in ris["controllo_con_folla_finta"].items()) + ".", "",
          "## Il prezzo nel verso degli ordini, lunedì meno gli altri giorni (%)", "", "| periodo | 6 ore prima | nell'ora | 5 ore dopo |", "|---|---|---|---|"]
    f = lambda t: f"{100 * t[0]:+.2f} ± {100 * t[1]:.2f}"
    L += [f"| {a} | {f(r['prezzo_6_ore_prima'])} | {f(r['prezzo_nell_ora'])} | {f(r['prezzo_5_ore_dopo'])} |" for a, r in [("tutte", ris["tutte"])] + list(ris["anni"].items())]
    L += ["", "## Il motore di F5 (punti di conto l'anno al 300%, prima delle spese)", "", "| anno | funding incassato | prezzo | forbice del funding a settimana |", "|---|---|---|---|"]
    L += [f"| {a} ({v['settimane']} settimane) | {v['funding']:+.0f} | {v['prezzo']:+.0f} | {v['forbice_settimana']:.2f}% |" for a, v in ris["motore"].items()]
    p = ris["posizioni_aperte_con_1_milione"]
    L += ["", "La settimana dopo (solo prezzo), dal terzo di lunedì con meno acquisti nel verso di F5 a quello con più: " + ", ".join(f(t) for t in ris["settimana_dopo_per_terzo"]) + ".", "",
          f"Una folla da 1 milione di USDT avrebbe in mediana lo {100 * p['mediana']:.1f}% delle posizioni aperte di ogni moneta (il 5% più alto sopra {100 * p['95']:.1f}%)."]
    (QUI / "affollamento.md").write_text("\n".join(L) + "\n")


def main() -> int:
    from research.miglioramenti.misure_f5 import capitale_massimo as cm
    from research.programma6 import seconda as sc, terza as te
    from research.programma6.paper import aggiorna as ag
    pan = sc.pannello()
    ag.applica_stima(pan)
    lun, _, WW = cm.libri(pan)
    U = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)["U"].astype(bool)
    W = np.nan_to_num(WW["F5"])
    D = ordini_con_segno(pan, lun, W)
    g = lun + pan["t0"]
    righe = np.flatnonzero((g >= sc.giorno(2021, 1, 4)) & (np.abs(D).sum(1) > 0))
    monete = np.flatnonzero((U[righe] | (D[righe] != 0)).any(0))
    A = np.full((4, len(righe), len(monete), PRIMA + DOPO), np.nan, dtype=np.float32)
    with ProcessPoolExecutor(3) as ex:
        for n, (s, a) in enumerate(ex.map(_una, [(pan["simboli"][j], g[righe]) for j in monete], chunksize=8)):
            if a is not None:
                A[:, :, n] = a
    X = np.stack([settimana(D[k, monete], U[k, monete], A[:, i]) for i, k in enumerate(righe)])
    anno = np.array([(np.datetime64(0, "D") + int(x)).astype("datetime64[Y]").astype(int) + 1970 for x in g[righe]])
    vista = np.isfinite(X[:, 0, 0])
    ris = {"settimane": int(vista.sum()), "su": len(righe), "ultimo_lunedi": str(np.datetime64(0, "D") + int(g[righe][vista].max())), "tutte": riassunto(X)}
    T = lambda ore, folla=0.0: np.stack([tracce(D[k, monete], U[k, monete], A[:, i], ore, folla) for i, k in enumerate(righe)])
    due = lambda t: {"acquisti": capitale(t, 0, 1), "scambi": capitale(t, 2, 3)}
    ris["capitale_altrui"] = {}
    for ore in FINESTRE:
        t = T(ore)
        ris["capitale_altrui"][ore] = {"tutte": due(t), **{int(a): due(t[anno == a]) for a in np.unique(anno[vista])}, "dal 2022": due(t[anno >= 2022]), "ultime 26": due(t[vista][-26:])}
    ris["controllo_con_folla_finta"] = {C: due(T(1, float(C))[anno >= 2022]) for C in (100_000, 1_000_000)}
    # la settimana dopo: le settimane con più acquisti nel verso di F5 rendono di più o di meno?
    O = np.asarray(pan["open"], float)
    dopo = np.array([W[k] @ np.nan_to_num(O[lun[k + 1]] / O[lun[k]] - 1) if k + 1 < len(lun) else np.nan for k in righe])
    segno = X[:, 0, 3] - np.nanmean(X[:, 1:, 3], axis=1)
    m = np.isfinite(dopo) & np.isfinite(segno)
    terzi = np.digitize(segno[m], np.quantile(segno[m], [1 / 3, 2 / 3]))
    ris["settimana_dopo_per_terzo"] = [media_errore(dopo[m][terzi == t]) for t in range(3)]
    ris["anni"] = {int(a): riassunto(X[anno == a]) for a in np.unique(anno[vista])}
    (QUI / "affollamento.json").write_text(json.dumps(ris, indent=1) + "\n")
    ris["motore"], ris["posizioni_aperte_con_1_milione"] = motore(pan, lun, W, righe), posizioni_aperte(pan, lun, W, righe)
    (QUI / "affollamento.json").write_text(json.dumps(ris, indent=1) + "\n")
    print("motore", {a: {k: round(x, 2) for k, x in v.items()} for a, v in ris["motore"].items()})
    print("posizioni aperte", ris["posizioni_aperte_con_1_milione"])
    f = lambda t, c=1: f"{c * t[0]:+.2f} ± {c * t[1]:.2f}"
    print(ris["settimane"], "settimane su", ris["su"], "ultimo", ris["ultimo_lunedi"])
    for n, r in [("tutte", ris["tutte"])] + list(ris["anni"].items()):
        print(n, r["netto_usdt"][2], "| scambi in più % nostre", f(r["scambi_nostre_monete_pct"], 100), "altre", f(r["scambi_altre_monete_pct"], 100), "solo nostre", f(r["scambi_in_piu_solo_nostre_pct"], 100), "| netto migliaia", f(r["netto_usdt"], 1e-3),
              "quota %", f(r["netto_quota"], 100), "| prezzo % prima", f(r["prezzo_6_ore_prima"], 100), "ora", f(r["prezzo_nell_ora"], 100), "dopo", f(r["prezzo_5_ore_dopo"], 100))
    k = lambda t: " / ".join(f"{t[c][0]:,.0f} ± {t[c][1]:,.0f}" for c in ("acquisti", "scambi"))
    for ore, x in ris["capitale_altrui"].items():
        print(f"capitale altrui nelle prime {ore} ore (acquisti / scambi):", " | ".join(f"{a}: {k(t)}" for a, t in x.items()))
    print("folla finta:", {C: k(t) for C, t in ris["controllo_con_folla_finta"].items()})
    print("settimana dopo per terzo degli acquisti (%):", [f(t, 100) for t in ris["settimana_dopo_per_terzo"]])
    scrivi(ris)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
