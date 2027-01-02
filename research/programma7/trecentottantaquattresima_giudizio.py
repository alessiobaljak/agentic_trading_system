"""Prova 384, giudizio: confronto con le settimane di ricerca, esame e controlli che informano. Importa il programma congelato senza cambiarlo.

    python3 -m research.programma7.trecentottantaquattresima_giudizio --appoggio <cartella degli alberi del giro principale> --lavoro <cartella temporanea>

Letture scelte (scritte anche nel referto):
  * 2 e 5 minuti dopo: prezzo = apertura del minuto 00:02 / 00:05; dove il minuto non c'è resta l'apertura di mezzanotte. Spesa = commissione + il maggiore
    fra lo scarto fisso e uno scatto di prezzo diviso il prezzo (scatto stimato dalle ore dei 30 giorni prima);
  * 0,5% del volume: ogni ordine deciso al giorno t non supera lo 0,5% del volume in USDT del giorno t-1 (protezioni e chiusure a fine contratto senza tetto);
  * 50 monete: stessi punteggi (modelli non rifatti), si opera solo sulle 50 con la mediana del volume più alta;
  * senza i cinque giorni migliori: in ogni periodo i suoi cinque giorni migliori valgono zero.
"""
from __future__ import annotations

import argparse
import inspect
import json
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

from research.programma6 import asticella
from research.programma7 import trecentottantaquattresima as p
from research.src import lettori as le

QUI = p.USCITA
ANNI = (2021, 2022, 2023, 2024)
LUNEDI_2023 = int(pd.Timestamp("2023-01-02").value // 86_400_000_000_000)


def _variante_conto():
    """Lo stesso `_conto` congelato, con spesa per giorno e moneta (co[t, j]) e tetto all'ordine in USDT (lim[t, j])."""
    s = inspect.getsource(p._conto.py_func)
    s = s.replace("@njit(cache=True)\n", "").replace("def _conto(", "def _conto2(").replace("slitta, freno_da, freno):", "slitta, freno_da, freno, lim):")
    s = s.replace("co[j]", "co[t, j]")
    a = "        for fase in range(2):                              # prima uscite e riduzioni, poi aperture\n"
    assert a in s
    s = s.replace(a, "        usato = np.zeros(N)\n" + a)
    b = "                if fase == 0 and not ("
    assert b in s
    s = s.replace(b, """                resto = max(lim[t, j] - usato[j], 0.0)
                if abs(dq) * p > resto * (1 + 1e-12):
                    m_ = resto / p
                    if passo[j] > 0:
                        m_ = np.floor(m_ / passo[j]) * passo[j]
                    tg = q[j] + np.sign(dq) * m_
                    dq = tg - q[j]
                    if abs(dq) * p < 1e-9:
                        continue
""" + b)
    # quanto si è già scambiato oggi su quella moneta
    c = "                    cash += q[j] * p - v * co[t, j]\n"
    assert c in s
    s = s.replace(c, c + "                    usato[j] += v\n")
    d = "                cash -= dq * p + v * co[t, j]\n"
    assert d in s
    s = s.replace(d, d + "                usato[j] += v\n")
    ns = {"np": np, "_segna": p._segna}
    exec(s, ns)
    return njit(ns["_conto2"])


def conto2(W, d, co, lim, px, cap=1000.0):
    """Come `p.conto` (dal 2021 alla fine), con prezzi d'entrata, spese e tetto dati da fuori: torna la tabella dei giorni e i conteggi."""
    gg = d["giorni"]
    da, a_ = int(np.flatnonzero(gg >= p.INIZIO)[0]), d["T"] - 1
    hc = pd.DataFrame(d["h_close"].astype(float)).ffill().to_numpy()
    vale = lambda k: np.where(np.isfinite(d[k]), d[k], hc).astype(float)
    passo, minn = p.minimi(d["S"])
    eq, peg, eqh, g, op, saltati, fatti, prot = _conto2(np.nan_to_num(W), px, d["Cf"], d["h_funding"].astype(float), d["viva"], passo, minn, co, vale("h_open"), vale("h_low"),
                                                        vale("h_high"), hc, cap, da, a_, p.CONTO["protezione_vendute"], 0.001, p.CONTO["freno_da"], p.CONTO["freno"], lim)
    s = slice(da, a_ + 1)
    prima = np.r_[cap, eq[da:a_]]
    return pd.DataFrame({"giorno": np.arange(da, a_ + 1) + d["t0"], "netto": np.where(prima > 0, eq[s] / np.where(prima > 0, prima, 1) - 1, 0),
                         "spese": g[s, 0] / prima, "funding": g[s, 1] / prima, "lordo_posizioni": g[s, 3], "comprate": g[s, 5], "vendute": g[s, 6]}), int(saltati), int(fatti)


def prezzo_base(d):
    apri = np.where(d["viva"] & np.isfinite(d["open"]), d["open"], np.nan)
    return np.where(np.isfinite(apri), apri, d["Cf"])


def minuti_dopo(d, serve, quali=(2, 5)):
    """{minuto: giorni x monete, NaN dove il minuto non c'è}; legge solo i mesi delle monete che si operano."""
    out = {m: np.full((d["T"], d["N"]), np.nan) for m in quali}
    mesi = d["giorni"].strftime("%Y-%m").to_numpy()
    for j, s in enumerate(d["S"]):
        for mese in sorted(set(mesi[serve[:, j]])):
            try:
                r = le.minuti(s, mese)
            except le.DatoMancante:
                continue
            if r is None:
                continue
            g, x = r
            i = np.asarray(g, int) - d["t0"]
            ok = (i >= 0) & (i < d["T"])
            for m in quali:
                out[m][i[ok], j] = x[ok, m, 0]
    return out


def scatto_su_prezzo(d):
    """Giorni x monete: lo scatto minimo di prezzo diviso il prezzo, stimato dalle candele orarie dei 30 giorni PRIMA del blocco di 30 giorni."""
    T, N = d["T"], d["N"]
    R = np.full((T, N), np.nan)
    for a in range(30, T, 30):
        for j in range(N):
            x = np.concatenate([d[k][(a - 30) * 24:a * 24, j] for k in ("h_open", "h_high", "h_low", "h_close")]).astype(np.float64)
            x = x[np.isfinite(x) & (x > 0)]
            if len(x) < 200:
                continue
            for e in range(2, -9, -1):
                v = x * 10.0 ** -e
                if np.mean(np.abs(v - np.round(v)) < 2 * np.maximum(v * 3e-7, 1e-6)) > .97:
                    R[a:a + 30, j] = 10.0 ** e / np.median(x)
                    break
    return R


def periodi(giorno: pd.DataFrame, senza_migliori: int = 0) -> dict:
    """{periodo: composto, somma}: i quattro anni, il 2023-2024 insieme e i suoi trimestri."""
    g = giorno.set_index(pd.to_datetime(giorno["giorno"] * 86400, unit="s"))["netto"]
    tagli = {str(a): g[g.index.year == a] for a in ANNI}
    tagli["2023-2024"] = g[g.index.year >= 2023]
    tagli.update({f"{a}T{q}": g[(g.index.year == a) & (g.index.quarter == q)] for a in (2023, 2024) for q in (1, 2, 3, 4)})
    out = {}
    for k, x in tagli.items():
        x = x.copy()
        if senza_migliori:
            x.loc[x.nlargest(senza_migliori).index] = 0.0
        out[k] = {"composto": float((1 + x).prod() - 1), "somma": float(x.sum()), "sharpe": p.sharpe(x)}
    return out


def esami(giorni: dict) -> dict:
    """{ricetta: esame}: le tre serie insieme, perché l'esame comune non va con una serie sola; i voti di ognuna (`in_vigore`) leggono solo la sua."""
    serie = {}
    for r, g in giorni.items():
        s = p.settimane(g)
        serie[f"384{r}"] = pd.Series(s["netto"].to_numpy(), index=s["settimana"].to_numpy())
    out = {r: {} for r in giorni}
    for k, da in (("2021-2024", 0), ("2023-2024", LUNEDI_2023)):
        nuove = {n: x[x.index >= da] for n, x in serie.items()}
        tutte = asticella.esame(nuove, list(nuove), base=({}, []))["candidate"]
        for r in giorni:
            y, e = nuove[f"384{r}"], tutte[f"384{r}"]
            iv = e["in_vigore"]
            out[r][k] = {"settimane": e["misure"]["settimane"], "annuo": e["misure"]["annuo"], "sharpe": e["misure"]["sharpe"], "somma": float(y.sum()), "composto": float((1 + y).prod() - 1),
                         "t_robusto": iv["t"], "probabilita": iv["probabilita"], "per_anno": iv["per_anno"], "per_anno_composto": asticella.per_anno_composto(y), "esito": iv["esito"]}
    for r in giorni:
        a, b = out[r]["2021-2024"], out[r]["2023-2024"]
        out[r]["passa_2021_2024"] = bool(a["annuo"] > 0 and all(v > 0 for v in a["per_anno"].values()) and a["t_robusto"] >= 3 and a["probabilita"] >= 0.80)
        out[r]["passa_2023_2024"] = bool(all(v > 0 for v in b["per_anno"].values()) and len(b["per_anno"]) == 2 and b["probabilita"] >= 0.95)
    return out


def dettagli(r: str, d: dict) -> dict:
    """I numeri del referto dai file scritti dal giro principale."""
    g = pd.read_csv(QUI / f"giorni_{r}.csv")
    o = pd.read_csv(QUI / f"operazioni_{r}.csv.gz")
    quando = pd.to_datetime(g["giorno"] * 86400, unit="s")
    btc = pd.Series(np.nan_to_num(d["R"][:, d["S"].index("BTCUSDT")]), index=np.arange(d["T"]) + d["t0"])
    qo = pd.to_datetime(o["giorno"] * 86400, unit="s")
    out = {}
    tagli = {str(a): (quando.dt.year == a, qo.dt.year == a) for a in ANNI}
    tagli["2023-2024"] = (quando.dt.year >= 2023, qo.dt.year >= 2023)
    tagli["2021-2024"] = (quando.dt.year >= 2021, qo.dt.year >= 2021)
    for k, (sg, so) in tagli.items():
        x, y = g[sg], o[so]
        mesi = (1 + x["netto"]).groupby(quando[sg].dt.strftime("%Y-%m")).prod() - 1
        w = y["guadagno"] / y["valore"].where(y["valore"] > 0)
        lordo = float(x["lordo_posizioni"].sum())
        out[k] = {"composto": float((1 + x["netto"]).prod() - 1), "somma": float(x["netto"].sum()), "sharpe": p.sharpe(x["netto"]),
                  "discesa_mezzanotti": float((1 - (1 + x["netto"]).cumprod() / np.maximum(1, (1 + x["netto"]).cumprod().cummax())).max()),
                  "mesi_in_guadagno": int((mesi > 0).sum()), "mesi": int(len(mesi)), "mese_peggiore": float(mesi.min()), "giorno_peggiore": float(x["netto"].min()),
                  "spese": float(x["spese"].sum()), "funding": float(x["funding"].sum()), "scambiato": float(x["scambiato"].sum()), "posizioni_medie": float(x["lordo_posizioni"].mean()),
                  "operazioni": int(len(y)), "vinte": float((w > 0).mean()), "vincita_media": float(w[w > 0].mean()), "perdita_media": float(w[w < 0].mean()), "durata": float(y["giorni"].mean()),
                  "op_comprate": int((y["lato"] > 0).sum()), "vinte_comprate": float((w[y["lato"] > 0] > 0).mean()), "vinte_vendute": float((w[y["lato"] < 0] > 0).mean()),
                  "comprate": float(x["comprate"].sum()), "vendute": float(x["vendute"].sum()),
                  "legame_bitcoin": float(np.corrcoef(x["netto"], btc.loc[x["giorno"]])[0, 1]),
                  "lordo_per_dollaro_annuo": float((x["comprate"].sum() + x["vendute"].sum()) / lordo * 365),
                  "prezzo_per_dollaro_annuo": float((x["comprate"].sum() + x["vendute"].sum() - x["funding"].sum()) / lordo * 365),
                  "spese_per_dollaro_annuo": float(x["spese"].sum() / lordo * 365)}
    return out


def confronto() -> str:
    righe = []
    for r in p.RICETTE:
        a, b = pd.read_csv(QUI / f"ricerca_settimane_{r}.csv"), pd.read_csv(QUI / f"settimane_{r}.csv")
        m = a.merge(b, on="settimana", suffixes=("_ricerca", "_giudizio"))
        diff = (m["netto_ricerca"] - m["netto_giudizio"]).abs()
        righe.append(f"{r}: {len(m)} settimane comuni su {len(a)} di ricerca ({len(b)} in tutto), diverse oltre 1e-9: {int((diff > 1e-9).sum())}, differenza massima {diff.max():.2e}")
    return "\n".join(righe)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--appoggio", required=True)
    a.add_argument("--lavoro", required=True)
    a.add_argument("--solo-confronto", action="store_true")
    a = a.parse_args()
    if a.solo_confronto:
        print(confronto())
        return
    global _conto2
    _conto2 = _variante_conto()
    d = p.carica("sviluppo", "2024-12-31")
    f = p.misure(d)
    tab = p.tabella(d, f)
    appoggio = Path(a.appoggio)
    med = d["med30"]
    top50 = np.zeros_like(d["U"])
    for t in range(d["T"]):
        i = np.flatnonzero(d["U"][t])
        top50[t, i[np.argsort(-med[t, i], kind="stable")[:50]]] = True
    d50 = {**d, "O": d["O"] & top50}
    pesi, pesi50 = {}, {}
    for r, ric in p.RICETTE.items():
        z, z50, ok = np.zeros(d["U"].shape), np.zeros(d["U"].shape), np.ones(d["T"], bool)
        for k, q in ric["fonti"].items():
            P = p.formula(d, f) if k == "formula" else p.lineare(d, tab) if k == "lineare" else np.mean([p.alberi(d, tab, appoggio, nome=f"alberi_{s}", random_state=s) for s in p.SEMI_ALBERI], axis=0)
            ok &= np.isfinite(P).any(1)
            z += q * p.normale(P, d["O"])
            z50 += q * p.normale(P, d50["O"])
        pesi[r] = p.dal_punteggio(np.where(ok[:, None], z, 0), d, f, ric["volatilita"])
        pesi50[r] = p.dal_punteggio(np.where(ok[:, None], z50, 0), d50, f, ric["volatilita"])
    base_px, base_co = prezzo_base(d), np.tile(d["costo"], (d["T"], 1))
    senza_tetto = np.full((d["T"], d["N"]), 1e18)
    Qp = np.zeros((d["T"], d["N"]))
    Qp[1:] = np.nan_to_num(d["quote_volume"])[:-1]
    serve = np.zeros((d["T"], d["N"]), bool)
    for W in pesi.values():
        serve[1:] |= W[:-1] != 0
        serve[:-1] |= W[:-1] != 0
    minuto = minuti_dopo(d, serve)
    st = scatto_su_prezzo(d)
    co_scatto = np.maximum(base_co, p.COMMISSIONE + np.nan_to_num(st))
    anno = d["giorni"].year.to_numpy()
    tutto = {"monete": {}, "ricette": {}}
    for y in ANNI:
        s = anno == y
        tutto["monete"][str(y)] = {"universo_operate": float(d["O"][s].sum() / d["U"][s].sum()),
                                   "con_premio": float((np.isfinite(d["premio"]).reshape(d["T"], 24, d["N"]).any(1) & d["U"])[s].sum() / d["U"][s].sum()),
                                   "giorni_senza_premio": [str(x.date()) for x in d["giorni"][d["ciechi"] & d["U"].any(1) & s]],
                                   "scatto_su_prezzo_mediano": float(np.nanmedian(np.where(d["O"][s], st[s], np.nan)))}
    voti = esami({r: pd.read_csv(QUI / f"giorni_{r}.csv") for r in p.RICETTE})
    grandi = {}
    for r, W in pesi.items():
        x = {"esame": None, "controlli": {}, "dettagli": dettagli(r, d)}
        w1 = np.zeros_like(W)
        w1[1:] = np.abs(W[:-1])
        x["coperte"] = {str(m): {str(y): float(w1[(anno == y)][np.isfinite(minuto[m][anno == y])].sum() / w1[anno == y].sum()) for y in ANNI} for m in minuto}
        # prova di uguaglianza: la variante senza tetto e con le stesse spese deve ridare il giro principale
        g0, _, _ = conto2(W, d, base_co, senza_tetto, base_px)
        vero = pd.read_csv(QUI / f"giorni_{r}.csv")
        x["uguaglianza_variante"] = float(np.abs(g0["netto"].to_numpy() - vero["netto"].to_numpy()).max())
        assert x["uguaglianza_variante"] < 1e-9, x["uguaglianza_variante"]
        x["esame"] = voti[r]
        casi = {"principale": (g0, None, None)}
        for m in minuto:
            casi[f"{m} minuti dopo, uno scatto"] = conto2(W, d, co_scatto, senza_tetto, np.where(np.isfinite(minuto[m]) & d["viva"], minuto[m], base_px))
        casi["uno scatto a mezzanotte (solo spesa)"] = conto2(W, d, co_scatto, senza_tetto, base_px)
        casi["scarto 0,10%"] = conto2(W, d, np.full((d["T"], d["N"]), 0.0015), senza_tetto, base_px)
        hc = pd.DataFrame(d["h_close"].astype(float)).ffill().to_numpy()
        casi["un'ora dopo"] = conto2(W, d, base_co, senza_tetto, hc[np.arange(d["T"]) * 24])
        casi["tetto 0,5% del volume"] = conto2(W, d, base_co, 0.005 * Qp, base_px)
        casi["tetto 0,5% del volume, 10.000"] = conto2(W, d, base_co, 0.005 * Qp, base_px, cap=10000.0)
        casi["solo le 50 più scambiate"] = conto2(pesi50[r], d, base_co, senza_tetto, base_px)
        casi["conto da 10.000"] = conto2(W, d, base_co, senza_tetto, base_px, cap=10000.0)
        for nome, (g, salt, fatti) in casi.items():
            x["controlli"][nome] = {"periodi": periodi(g), "saltati": salt, "fatti": fatti}
        x["controlli"]["senza i cinque giorni migliori"] = {"periodi": periodi(g0, 5), "saltati": None, "fatti": None}
        grandi[r] = casi["conto da 10.000"][0]
        casi["conto da 10.000"][0][["giorno", "netto"]].to_csv(QUI / f"giorni_{r}_10000.csv", index=False)
        tutto["ricette"][r] = x
        print(r, "fatto", flush=True)
    for r, e in esami(grandi).items():
        tutto["ricette"][r]["esame_10000"] = e
    (QUI / "giudizio.json").write_text(json.dumps(tutto, ensure_ascii=False, indent=1), encoding="utf-8")
    np.savez_compressed(Path(a.lavoro) / "pesi.npz", **pesi)


if __name__ == "__main__":
    main()
