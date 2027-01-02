"""Prova 371: i rendimenti di ieri delle altre monete prevedono quelli di ciascuna. Regole: TRECENTOSETTANTUNESIMA.md (congelate).

Uso: python3 -m research.programma7.trecentosettantunesima            (2021-2024)
A prova aperta: aggiungere --apri NUMERO --dal 2025-01-01 --al <data>.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori, vault
from research.src.prove import registra

CARTELLA = Path(__file__).resolve().parent / "risultati_trecentosettantunesima"
ID = "trecentosettantunesima"
SEME = 371
VERSIONI = ("A", "B", "C")
PEN, CHIUSURE, CENTO, TOP, MINMON = 180.0, 181, 100, 15, 30
ESTRAZIONI = 200
GRANDI = {"BTCUSDT", "ETHUSDT", "SOLUSDT"}
STABILI = {s + "USDT" for s in "USDC BUSD TUSD FDUSD USDP PAX DAI USDE UST EUR GBP AUD WBTC WBETH USDS SUSD PAXG USDSB BKRW".split()}


def giorno(testo: str) -> int:
    return (dt.date.fromisoformat(testo) - dt.date(1970, 1, 1)).days


def nome_base(n: str) -> str:
    return n.split("_prima_del_")[0]


class Dati:
    def __init__(self, pan: dict, escludi=()):
        tieni = [j for j, n in enumerate(pan["simboli"]) if n not in escludi]
        self.nomi = [pan["simboli"][j] for j in tieni]
        self.t0 = int(pan["t0"])
        self.O, self.C, self.V = (np.array(pan[k][:, tieni], float) for k in ("open", "close", "quote_volume"))
        self.T, self.N = self.C.shape
        # massimo e minimo per il conto ai prezzi peggiori (a pronti 2018-2020 non ci sono)
        self.H, self.L = (np.array(pan[k][:, tieni], float) if k in pan else None for k in ("high", "low"))
        self.vivo = np.isfinite(self.C) & np.isfinite(self.O) & (self.V > 0)
        self.R = np.full_like(self.C, np.nan)
        due = self.vivo[1:] & self.vivo[:-1]
        self.R[1:][due] = self.C[1:][due] / self.C[:-1][due] - 1
        filtri = json.loads((Path(lettori.__file__).parent / "minimi_binance.json").read_text())["filtri"]
        f = [filtri.get(nome_base(n), {}) for n in self.nomi]
        self.passo = np.array([x.get("passo", 0.0) for x in f], float)
        self.minimo = np.array([x.get("valore_minimo", 5.0) for x in f], float)
        self.ordine = np.argsort(np.argsort(np.array(self.nomi)))       # posizione alfabetica
        self.ultimo = np.array([np.flatnonzero(self.vivo[:, j])[-1] if self.vivo[:, j].any() else -1 for j in range(self.N)])
        self.F = np.zeros((self.T, self.N))                              # funding pagato per unità comprata (tasso per prezzo)
        self.STIMA = np.zeros((self.T, self.N), bool)
        self.P1 = None                                                   # apertura delle 01:00, per il ritardo


# ---------------------------------------------------------------- segnale
def segnale(d: Dati, e: int) -> dict:
    """Decisione all'apertura della riga e: usa solo le righe fino a e-1 (il giorno «d» delle regole)."""
    u = e - 1
    ok30 = d.vivo[u - 29:u + 1].all(0)
    idx = np.flatnonzero(ok30)
    med = np.median(d.V[u - 29:u + 1][:, idx], axis=0)
    idx = idx[np.lexsort((d.ordine[idx], -med))][:CENTO]
    intera = d.vivo[u - CHIUSURE + 1:u + 1][:, idx].all(0)
    elig = idx[intera]
    primi = set(idx[:TOP].tolist())
    top = np.array([j for j in idx[:TOP][intera[:TOP]]], int)
    return {"elig": elig, "top": top, "universo": len(idx), "primi": primi}


def previsioni(d: Dati, e: int, s: dict, senza_proprio: bool) -> tuple:
    u = e - 1
    elig, top = s["elig"], s["top"]
    righe_x = slice(u - 179, u)          # predittori da d-179 a d-1
    righe_y = slice(u - 178, u + 1)      # da prevedere da d-178 a d
    nomi, pred = [], []
    dentro = set(top.tolist())
    gruppi: dict = {}
    for j in elig:
        if senza_proprio:
            cols = tuple(k for k in top if k != j)
        else:
            cols = tuple(top) if j in dentro else tuple(top) + (j,)
        if cols:
            gruppi.setdefault(len(cols), []).append((j, cols))
    for p, lista in gruppi.items():
        js = np.array([a for a, _ in lista])
        K = np.array([b for _, b in lista])                      # (m, p)
        X = d.R[righe_x][:, K].transpose(1, 0, 2)                # (m, 179, p)
        media, sc = X.mean(1), X.std(1, ddof=1)
        sc = np.where(sc > 0, sc, 1.0)
        Z = (X - media[:, None, :]) / sc[:, None, :]
        Y = d.R[righe_y][:, js].T
        Y = Y - Y.mean(1, keepdims=True)
        G = Z.transpose(0, 2, 1) @ Z + PEN * np.eye(p)
        w = np.linalg.solve(G, (Z.transpose(0, 2, 1) @ Y[:, :, None]))[:, :, 0]
        z = (d.R[u][K] - media) / sc
        nomi.extend(js.tolist())
        pred.extend((w * z).sum(1).tolist())
    return np.array(nomi, int), np.array(pred, float)


def quote(d: Dati, js: np.ndarray, pred: np.ndarray) -> np.ndarray:
    w = np.zeros(d.N)
    if len(js) < MINMON:
        return w
    n = len(js) // 5
    if n < 5:
        return w
    ordine = np.lexsort((d.ordine[js], np.round(pred, 12)))
    w[js[ordine[:n]]] = -0.5 / n
    w[js[ordine[-n:]]] = 0.5 / n
    return w


def media5(W: np.ndarray) -> np.ndarray:
    out = np.zeros_like(W)
    for e in range(4, len(W)):
        out[e] = W[e - 4:e + 1].sum(0) / 5
    out[np.abs(out) < 1e-12] = 0.0
    return out


# ---------------------------------------------------------------- conto
def conto(d: Dati, W: np.ndarray, primo: int, fine: int, tassa=None, ritardo=False, dettagli=True) -> dict:
    """Conto composto da 1.000 USDT. W[e] = quote volute all'apertura della riga e. ``tassa``: spesa tutto compreso per lato."""
    N = d.N
    if tassa is None:
        tassa_v = np.array([0.0005 + (0.0001 if n in GRANDI else 0.0002) for n in d.nomi])
    else:
        tassa_v = np.full(N, tassa)
    q, m = np.zeros(N), np.zeros(N)
    E = 1000.0
    giorni, ops, fermo = [], [], None
    o_pnl, o_spese, o_fund, o_da = np.zeros(N), np.zeros(N), np.zeros(N), np.zeros(N, int)
    salt_n = salt_v = non_scambia = stimati = stim_costo = 0

    def chiudi(js, e, tipo):
        for j in js:
            ops.append((d.t0 + e, d.nomi[j], int(o_da[j]), tipo, o_pnl[j], o_spese[j], o_fund[j]))
        o_pnl[js] = o_spese[js] = o_fund[js] = 0.0

    for e in range(primo, fine + 1):
        E0 = E
        t = d.vivo[e]
        prima_px = np.where(t, d.O[e], m)
        delta_m = q * (prima_px - m)
        m = prima_px.copy()
        E += delta_m.sum()
        px = d.O[e]
        if ritardo:
            p1 = np.where(t & np.isfinite(d.P1[e]), d.P1[e], m)
            mosso = q * (p1 - m)
            delta_m = delta_m + mosso
            E += mosso.sum()
            m = p1.copy()
            px = p1
            t_ord = t & np.isfinite(d.P1[e])
        else:
            t_ord = t
        o_pnl += delta_m
        E_dec = E
        pv = np.where(t_ord, px, 1.0)
        w = W[e]
        bersaglio = np.abs(w) * E_dec / pv
        con = d.passo > 0
        bersaglio[con] = np.floor(bersaglio[con] / d.passo[con] + 1e-9) * d.passo[con]
        bersaglio = np.where(t_ord, np.sign(w) * bersaglio, q)
        non_scambia += int(((~t_ord) & (w != 0)).sum())
        gira = (bersaglio * q) < 0
        piccolo = t_ord & (bersaglio != 0) & (np.abs(np.where(gira, bersaglio, bersaglio - q)) * pv < d.minimo) & (np.abs(bersaglio - q) > 1e-9)
        if piccolo.any():
            salt_n += int(piccolo.sum())
            salt_v += float((np.abs(bersaglio - q) * pv)[piccolo].sum())
            bersaglio = np.where(piccolo, np.where(gira, 0.0, q), bersaglio)
        bersaglio[np.abs(bersaglio) < 1e-9] = 0.0
        ordine = np.where(t_ord, bersaglio - q, 0.0)
        ordine[np.abs(ordine) < 1e-9] = 0.0
        valore = np.abs(ordine) * pv
        spese = valore * tassa_v
        E -= spese.sum()
        scambiato = valore.sum()
        if dettagli:
            nuovo = np.where(ordine != 0, q + ordine, q)
            finite = np.flatnonzero((q != 0) & ((nuovo == 0) | (nuovo * q < 0)))
            parte = np.zeros(N)
            g = (nuovo * q) < 0
            parte[g] = np.abs(nuovo[g]) / np.abs(ordine[g])        # parte dell'ordine che apre il lato nuovo
            o_spese += spese * (1 - parte)
            chiudi(finite, e, "segnale")
            aperte = (nuovo != 0) & ((q == 0) | (nuovo * q < 0))
            o_da[aperte] = d.t0 + e
            o_spese[g] += spese[g] * parte[g]
            o_spese[(q == 0) & (nuovo != 0)] = spese[(q == 0) & (nuovo != 0)]
            q = nuovo
        else:
            q = np.where(ordine != 0, q + ordine, q)
        q[np.abs(q) < 1e-9] = 0.0
        lunghe, corte = (q * m)[q > 0].sum(), -(q * m)[q < 0].sum()
        info = (int((q > 0).sum()), int((q < 0).sum()), float(np.abs(q * m).max() / E) if E > 0 else 0.0, float((lunghe - corte) / E) if E > 0 else 0.0)
        # funding
        paga = q * d.F[e]
        st = d.STIMA[e] & (q != 0)
        if st.any():
            stimati += int(st.sum())
            extra = np.where(st, np.abs(q) * m * 0.0005 * 3, 0.0)
            paga = paga + extra
            stim_costo += float(extra.sum())
        E -= paga.sum()
        o_fund += paga
        # chiusura del giorno
        cl = np.where(t, d.C[e], m)
        su = q * (cl - m)
        E += su.sum()
        o_pnl += su
        m = cl.copy()
        # conto ai prezzi peggiori del giorno (punto 44): comprate al minimo, vendute al massimo, sulle posizioni vere
        peggio = np.nan
        if d.H is not None:
            estremo = np.where(t, np.where(q > 0, d.L[e], d.H[e]), m)
            peggio = float((E + (q * (estremo - m))[q != 0].sum()) / E0 - 1)
        # monete sparite e ultimo giorno
        via = (q != 0) & ((d.ultimo == e) if e < fine else np.ones(N, bool))
        sp2 = np.zeros(N)
        if via.any():
            sp2 = np.where(via, np.abs(q) * m * tassa_v, 0.0)
            E -= sp2.sum()
            scambiato += float(np.where(via, np.abs(q) * m, 0.0).sum())
            if dettagli:
                o_spese += sp2
                chiudi(np.flatnonzero(via), e, "fine periodo" if e == fine else "moneta sparita")
            q = np.where(via, 0.0, q)
        lordo = float(delta_m.sum() + su.sum())
        rec = [d.t0 + e, E / E0 - 1, lordo / E0, (spese.sum() + sp2.sum()) / E0, paga.sum() / E0, scambiato / E_dec, *info, peggio]
        giorni.append(rec)
        if E <= 0:
            fermo = d.t0 + e
            break
    col = ["giorno", "netto", "lordo", "spese", "funding", "ricambio", "n_comprate", "n_vendute", "peso_massimo", "sbilancio", "peggio"]
    G = pd.DataFrame(giorni, columns=col)
    O = pd.DataFrame(ops, columns=["giorno", "moneta", "entrata", "tipo", "pnl", "spese", "funding"])
    return {"G": G, "O": O, "finale": E, "fermo": fermo, "saltati": salt_n, "saltati_valore": salt_v, "senza_scambi": non_scambia,
            "funding_stimati": stimati, "funding_stimati_costo": stim_costo}


def settimane(G: pd.DataFrame, col="netto") -> pd.Series:
    lun = G.giorno - (G.giorno + 3) % 7
    primo, ultimo = int(G.giorno.iloc[0]), int(G.giorno.iloc[-1])
    s = (1 + G[col]).groupby(lun).prod() - 1
    s = s[(s.index >= primo) & (s.index + 6 <= ultimo)]
    s.index.name = "settimana"
    return s.rename("netto")


def discesa(x: np.ndarray) -> float:
    v = np.concatenate([[1.0], x])
    return float((1 - v / np.maximum.accumulate(v)).max())


def sharpe(x, per_anno) -> float:
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * math.sqrt(per_anno)) if x.std() > 0 else 0.0


def anni(G: pd.DataFrame) -> dict:
    a = np.array([(dt.date(1970, 1, 1) + dt.timedelta(int(g))).year for g in G.giorno])
    out = {}
    for y in sorted(set(a.tolist())):
        s = G[a == y]
        out[str(y)] = {"composto": float((1 + s.netto).prod() - 1), "somma": float(s.netto.sum()), "lordo": float(s.lordo.sum()),
                       "spese": float(s.spese.sum()), "funding": float(s.funding.sum()), "ricambio_medio": float(s.ricambio.mean()),
                       "discesa": discesa(np.cumprod(1 + s.netto.to_numpy()))}
    return out


def riassunto_operazioni(O: pd.DataFrame) -> dict:
    if not len(O):
        return {}
    netto = O.pnl - O.spese - O.funding
    a = [(dt.date(1970, 1, 1) + dt.timedelta(int(g))).year for g in O.giorno]
    return {"entrate": int(len(O)), "durata_media_giorni": float((O.giorno - O.entrata).mean()), "quota_vinte": float((netto > 0).mean()),
            "vincita_media_usdt": float(netto[netto > 0].mean()), "perdita_media_usdt": float(netto[netto <= 0].mean()),
            "uscite": O.tipo.value_counts().to_dict(), "per_anno": pd.Series(a).value_counts().sort_index().to_dict(),
            "peggiori": [[int(r.giorno), r.moneta, round(float(netto[i]), 2)] for i, r in O.loc[netto.nsmallest(5).index].iterrows()],
            "spese_usdt": float(O.spese.sum()), "funding_usdt": float(O.funding.sum())}


# ---------------------------------------------------------------- preparazione
def pesi(d: Dati, da: int, fine: int, dettaglio=False):
    """Quote di A e di C dalla riga ``da`` (preparazione) alla riga ``fine``."""
    W = {v: np.zeros((d.T, d.N)) for v in ("A", "C")}
    info = {}
    for e in range(da, fine + 1):
        s = segnale(d, e)
        for v, senza in (("A", False), ("C", True)):
            js, pr = previsioni(d, e, s, senza)
            W[v][e] = quote(d, js, pr)
            if v == "A":
                info[e] = (js, len(js), s["universo"], len(s["elig"]))
    W["B"] = media5(W["A"])
    return W, info


def funding_e_ore(d: Dati, colonne, da: int, fine: int) -> None:
    d.P1 = np.full((d.T, d.N), np.nan)
    for j in colonne:
        nome = d.nomi[j]
        o = lettori.ore(nome)
        ore_i = o.index.to_numpy()
        ap = o["open"].to_numpy()
        cl = o["close"].to_numpy()
        h = (d.t0 + np.arange(d.T)) * 24 + 1
        k = np.searchsorted(ore_i, h)
        c = (k < len(ore_i)) & (ore_i[np.minimum(k, len(ore_i) - 1)] == h)
        d.P1[c, j] = ap[k[c]]
        try:
            f = lettori.funding(nome)
        except lettori.DatoMancante:
            continue
        minuto = np.rint(f["ts"].to_numpy() / 60_000).astype(np.int64)
        riga = (minuto - 1) // 1440 - d.t0
        ora = minuto // 60
        k = np.searchsorted(ore_i, ora, side="right") - 1
        prezzo = np.where(ore_i[np.maximum(k, 0)] == ora, ap[np.maximum(k, 0)], cl[np.maximum(k, 0)])
        ok = (riga >= 0) & (riga < d.T) & (k >= 0)
        np.add.at(d.F[:, j], riga[ok], (f["tasso"].to_numpy() * prezzo)[ok])


def a_caso(d: Dati, info: dict, da: int, primo: int, fine: int, reali: dict) -> dict:
    rng = np.random.default_rng(SEME)
    out = {v: {k: [] for k in ("netto", "sharpe", "lordo", "sharpe_lordo")} for v in ("A", "B")}
    for _ in range(ESTRAZIONI):
        W = np.zeros((d.T, d.N))
        for e in range(da, fine + 1):
            js, n_el, _, _ = info[e]
            if n_el >= MINMON:
                n = n_el // 5
                sc = rng.permutation(js)
                W[e, sc[:n]], W[e, sc[n:2 * n]] = 0.5 / n, -0.5 / n
        for v, ww in (("A", W), ("B", media5(W))):
            G = conto(d, ww, primo, fine, dettagli=False)["G"]
            for nome, col, suff in (("netto", "netto", ""), ("lordo", "lordo", "_lordo")):
                out[v][nome].append(float((1 + G[col]).prod() - 1))
                out[v]["sharpe" + suff].append(sharpe(settimane(G, col), 52))
    ris = {}
    for v in VERSIONI:
        base = out["B" if v == "B" else "A"]
        G = reali[v]["G"]
        vero = {"netto": float((1 + G.netto).prod() - 1), "lordo": float((1 + G.lordo).prod() - 1),
                "sharpe": sharpe(settimane(G), 52), "sharpe_lordo": sharpe(settimane(G, "lordo"), 52)}
        ris[v] = {k: {"vero": vero[k], "estrazioni_sotto": int((np.array(base[k]) < vero[k]).sum()), "su": ESTRAZIONI,
                      "mediana_caso": float(np.median(base[k]))} for k in vero}
    return ris


def pronti_2018_2020() -> dict:
    d = Dati(lettori.pronti_2018_2020(), escludi=STABILI)
    primo_seg = CHIUSURE + 1
    W, info = pesi(d, primo_seg, d.T - 1)
    primo = next(e for e in range(primo_seg + 4, d.T) if (d.t0 + e + 3) % 7 == 0 and info[e][1] >= MINMON)
    fine = giorno("2020-12-27") - d.t0
    ris = {"primo_giorno": d.t0 + primo, "ultimo_giorno": d.t0 + fine}
    for v in VERSIONI:
        r = conto(d, W[v], primo, fine, tassa=0.0015)
        G = r["G"]
        ris[v] = {"composto": float((1 + G.netto).prod() - 1), "lordo_somma": float(G.lordo.sum()), "spese_somma": float(G.spese.sum()),
                  "sharpe_sett": sharpe(settimane(G), 52), "discesa": discesa(np.cumprod(1 + G.netto.to_numpy())),
                  "per_anno": {a: x["composto"] for a, x in anni(G).items()}, "fermo": r["fermo"], "entrate": len(r["O"])}
    return ris


def main(argv=None):
    a = argparse.ArgumentParser()
    a.add_argument("--apri", type=int)
    a.add_argument("--senza-registro", action="store_true", help="rifare il calcolo senza righe doppie nel registro")
    a.add_argument("--dal", default="2021-01-01")
    a.add_argument("--al", default="2024-12-31")
    a = a.parse_args(argv)
    if a.apri:
        lettori.apri(a.apri)
    CARTELLA.mkdir(exist_ok=True)
    pan = lettori.giornaliere()
    d = Dati(pan)
    primo, fine = giorno(a.dal) - d.t0, giorno(a.al) - d.t0
    d.STIMA = np.array(pan["funding_stimato"], bool) & d.vivo
    da = primo - 4
    W, info = pesi(d, da, fine)
    ever = np.flatnonzero(sum(np.abs(W[v][da:fine + 1]).sum(0) for v in ("A", "C")) > 0)
    usate = sorted(set(ever.tolist()) | {int(j) for e in info for j in info[e][0]})
    funding_e_ore(d, usate, da, fine)

    # controlli sul segnale: nessuno sguardo nel futuro, conteggi
    prova_futuro = 0
    for e in np.linspace(primo, fine, 12).astype(int):
        copia = (d.R[e:].copy(), d.C[e:].copy(), d.V[e:].copy(), d.vivo[e:].copy())
        d.R[e:], d.C[e:], d.V[e:], d.vivo[e:] = np.nan, np.nan, 0.0, False
        s = segnale(d, e)
        for v, senza in (("A", False), ("C", True)):
            prova_futuro += int(not np.array_equal(quote(d, *previsioni(d, e, s, senza)), W[v][e]))
        d.R[e:], d.C[e:], d.V[e:], d.vivo[e:] = copia
    n_el = {d.t0 + e: info[e][1] for e in range(primo, fine + 1)}
    date = {g: dt.date(1970, 1, 1) + dt.timedelta(g) for g in n_el}
    conteggi = {"finestra_intera_1_gennaio": {date[g].year: n for g, n in n_el.items() if date[g].month == 1 and date[g].day == 1},
                "giorni_almeno_50": pd.Series([date[g].year for g, n in n_el.items() if n >= 50]).value_counts().sort_index().to_dict(),
                "minimo_monete": min(n_el.values()), "giorni_sotto_30": sum(n < MINMON for n in n_el.values())}

    ris, serie = {}, {}
    tutto = {"conteggi": conteggi, "controllo_futuro_differenze": prova_futuro, "versioni": ris}
    for v in VERSIONI:
        r = conto(d, W[v], primo, fine)
        ris[v] = r
        G = r["G"]
        s = settimane(G)
        for x, tipo in ((s, "settimane"), (G.set_index("giorno").netto, "giorni")):
            if not a.apri:
                vault.controlla_serie(x, tipo)
        suff = "_chiuso" if a.apri else ""
        s.to_csv(CARTELLA / f"settimane_{v}{suff}.csv", header=True)
        G.to_csv(CARTELLA / f"giorni_{v}{suff}.csv", index=False)
        r["O"].to_csv(CARTELLA / f"operazioni_{v}{suff}.csv", index=False)
        serie[v] = s
    esame = asticella.esame(serie, list(serie), base=({}, []))["candidate"] if not a.apri else {}
    rit = {v: conto(d, W[v], primo, fine, ritardo=True) for v in VERSIONI}
    riassunti = {}
    for v in VERSIONI:
        r = ris[v]
        G, s = r["G"], serie[v]
        cum = np.cumprod(1 + G.netto.to_numpy())
        giu = np.concatenate([[1.0], cum])
        inizio = np.concatenate([[1.0], cum])[:-1]
        basso = inizio * (1 + G.peggio.to_numpy())
        picco = np.maximum.accumulate(np.concatenate([[1.0], cum]))[:-1]
        d_peggio = float((1 - basso / picco).max())
        g_peggio = G.iloc[int(np.argmax(1 - basso / picco))]
        corte = [float(np.nanmax(np.where(W[v][int(g) - d.t0] < 0, d.C[int(g) - d.t0] / d.O[int(g) - d.t0] - 1, np.nan), initial=0.0)) for g in G.giorno]
        R = rit[v]["G"]
        fuori = G[~(G.giorno - (G.giorno + 3) % 7).isin(s.index)]
        riassunti[v] = {
            "composto": float((1 + G.netto).prod() - 1), "somma": float(G.netto.sum()), "finale_usdt": float(r["finale"]), "fermo": r["fermo"],
            "sharpe_sett": sharpe(s, 52), "sharpe_giorni_365": sharpe(G.netto, 365), "discesa": discesa(cum), "discesa_prezzi_peggiori": d_peggio, "giorno_prezzi_peggiori": [int(g_peggio.giorno), float(g_peggio.peggio)],
            "giorni_ai_prezzi_peggiori_sotto_zero": int((G.peggio <= -1).sum()),
            "lordo_somma": float(G.lordo.sum()), "lordo_composto": float((1 + G.lordo).prod() - 1), "spese_somma": float(G.spese.sum()),
            "funding_somma": float(G.funding.sum()), "ricambio_medio": float(G.ricambio.mean()),
            "costo_medio_giorno": float(G.spese.mean()), "giorni": int(len(G)), "settimane": int(len(s)),
            "fuori_esame": {int(g): float(x) for g, x in zip(fuori.giorno, fuori.netto)},
            "senza_settimana_migliore_composto": float((1 + s.drop(s.idxmax())).prod() - 1),
            "monete_per_lato_medie": [float(G.n_comprate.mean()), float(G.n_vendute.mean())], "peso_massimo": float(G.peso_massimo.max()),
            "sbilancio_medio_assoluto": float(G.sbilancio.abs().mean()), "ordini_saltati": r["saltati"], "ordini_saltati_usdt": r["saltati_valore"],
            "non_scambia": r["senza_scambi"], "funding_stimati": r["funding_stimati"], "funding_stimati_costo_usdt": r["funding_stimati_costo"],
            "rialzo_massimo_di_una_venduta_in_un_giorno": max(corte), "giorni_peggiori": [[int(x.giorno), float(x.netto)] for x in G.nsmallest(5, "netto").itertuples()],
            "per_anno": anni(G), "operazioni": riassunto_operazioni(r["O"]),
            "ritardo_un_ora": {"composto": float((1 + R.netto).prod() - 1), "somma": float(R.netto.sum()), "sharpe_sett": sharpe(settimane(R), 52),
                               "per_anno": {k: x["composto"] for k, x in anni(R).items()}},
        }
    tutto["versioni"] = riassunti
    tutto["esame"] = {v: x["in_vigore"] for v, x in esame.items()}
    suff = "_chiuso" if a.apri else ""
    (CARTELLA / f"risultati{suff}.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=float))
    if not a.apri:
        for v in () if a.senza_registro else VERSIONI:
            x, e = riassunti[v], esame[v]["in_vigore"]
            registra(ID, v, {"versione": v, "penalita": PEN, "chiusure": CHIUSURE, "top": TOP, "universo": CENTO, "min_monete": MINMON,
                             "media_quote_giorni": 5 if v == "B" else 1, "proprio": v != "C", "dal": a.dal, "al": a.al},
                     "giornaliera", x["operazioni"]["entrate"],
                     {k: x[k] for k in ("composto", "somma", "sharpe_sett", "discesa", "spese_somma", "funding_somma")} | {"t": e["t"], "p": e["probabilita"]},
                     e["esito"], "prima esecuzione 2021-2024", seme=SEME)
        tutto["a_caso"] = a_caso(d, info, da, primo, fine, ris)
        tutto["anni_2018_2020"] = pronti_2018_2020()
        (CARTELLA / "risultati.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=float))
    print(json.dumps(conteggi, default=int), "futuro:", prova_futuro)
    for v in VERSIONI:
        x = riassunti[v]
        e = tutto["esame"].get(v, {})
        print(v, f"netto {x['composto']:.3f} somma {x['somma']:.3f} lordo {x['lordo_somma']:.3f} spese {x['spese_somma']:.3f} fund {x['funding_somma']:.3f} disc {x['discesa']:.3f} sh {x['sharpe_sett']:.2f}",
              f"t {e.get('t', 0):.2f} p {e.get('probabilita', 0):.2f} | {e.get('esito', '')}")


if __name__ == "__main__":
    main()
