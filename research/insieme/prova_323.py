"""Prova 323 (PB): le strategie del paper in un conto solo (PROVA_323.md, con «Chiuso prima del calcolo»). Solo 2021-2024.

Uso (dalla radice del repo):  python3 -m research.insieme.prova_323 parita | versioni | caso
I tre passi si fanno in ordine; ognuno salva i suoi risultati in research/insieme/risultati_323/."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from bot.portafoglio import f5
from research.insieme import misure_323 as mis
from research.programma6 import asticella as ast, cinquantaseiesima as cs, cinquantunesima as cu, terza as te, trentesima as tr, ventunesima as vu
from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentonovantaseiesima as d296
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import duecentottantaduesima as d282
from research.programma7 import trecentoduesima as d302
from research.programma7.revisione_g1n import nucleo
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_323"
ID = "trecentoventitreesima"
PRIMO, FINE = 18631, 20087                      # fine esclusa
GIORNI = np.arange(PRIMO, FINE)
ND = len(GIORNI)
LUNEDI = GIORNI[::7]
ANNI = (2021, 2022, 2023, 2024)
ANNO = pd.to_datetime(GIORNI * 86400, unit="s").year.to_numpy()
SETT, GIOR = ("F5", "F5T", "F5TC", "F5TB", "F5TL"), ("G1", "G1T", "G1TM", "G11", "G1N")
CAPITALE = 1000.0
SCALA = "giornaliera con candele a 1 ora, stop orario"
SEME, N_CASO = 0, 200
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:5.0f}s]", *a, flush=True)


def carica():
    cx = d296.contesto()
    pan, ps, idx, lun = cx["pan"], cx["ps"], cx["idx"], cx["lun"]
    sig, sig_s = cx["sig"], cx["sig_s"]
    T1g, T1s = d278.tendenze278(pan, idx)["T1"], d278.tendenze278(pan, lun)["T1"]
    W1, W11, W5 = cx["W"]["G1"], cx["W"]["G11"], cx["W5"]
    F5T = d275.pesi_sm(W5, sig_s, T1s, "s")[0]
    W302 = d302.pesi(cx)[0]
    sett = {"F5": W5, "F5T": F5T, "F5TC": d282.tetto(F5T, 0.30)[0], "F5TB": d282.tetto(F5T, 0.50)[0], "F5TL": W302["SQ-C"]}
    gior = {"G1": W1, "G1T": d275.pesi_sm(W1, sig, T1g, "s")[0], "G1TM": d275.pesi_sm(W1, sig, T1g, "m")[0], "G11": W11,
            "G1N": nucleo.pesi(pan, idx, cx["Ud"])[1]}
    return cx, sett, gior


# ------------------------------------------------------------------ gli eventi
def lista_eventi() -> list:
    """(giorno di entrata, tipo, moneta, durata, r del file se l'evento finisce entro il periodo). Le righe dopo il periodo si buttano subito."""
    g = lambda s: (pd.to_datetime(s) - pd.Timestamp("1970-01-01")).dt.days
    out = []
    for tipo, file, col, sposta, n in (("N3", "risultati_trentaduesima/eventi_N3B.csv", "r", 0, tr.GIORNI), ("E4", "risultati_ventiseiesima/eventi_E4.csv", "r7", 1, 7)):
        d = pd.read_csv(mis.P6 / file)
        d["e"] = g(d["data"]) + sposta
        d = d[(d["e"] >= PRIMO) & (d["e"] < FINE)]
        for e, s, r in zip(d["e"], d["simbolo"], d[col]):
            out.append((int(e), tipo, str(s), n, float(r) if e + n + 1 < FINE else float("nan")))
    return sorted(out, key=lambda x: (x[0], x[1], x[2]))


def al_massimo_20(ev: list) -> list:
    aperti = np.zeros(ND + 100, int)
    out = []
    for x in ev:
        a, n = x[0] - PRIMO, x[3]
        if aperti[a] >= 20:
            continue
        aperti[a:a + n] += 1
        out.append(x)
    return out


class Dati:
    """Candele a 1 ora (solo periodo di sviluppo) e matrici pronte per il motore. ``delta``: ore di ritardo."""

    def __init__(self, cx, monete):
        self.cx = cx
        self.sim = list(cx["pan"]["simboli"])
        self.S = len(self.sim)
        self.btc = self.sim.index("BTCUSDT")
        self.ora0 = PRIMO * 24
        griglia = np.arange(self.ora0, (FINE + 1) * 24, dtype=np.int64)
        self.h, self.tutte = {}, {}
        for j in monete:
            b = vault.ore_sviluppo(self.sim[j])
            self.tutte[j] = b
            self.h[j] = None if b.empty else b[["open", "high", "low", "close"]].reindex(griglia).to_numpy(float)
        self.R0, self.F = np.nan_to_num(cx["R"]), np.nan_to_num(cx["F"])
        self.costo = cx["costo"]
        self.mercati = {}
        filtri = json.loads((QUI.parents[1] / "bot" / "portafoglio" / "filtri_conto_vero.json").read_text())["filtri"]
        self.minimo = np.array([float(filtri.get(s, {}).get("valore_minimo", 5.0)) for s in self.sim])

    def mercato(self, delta: int) -> dict:
        if delta in self.mercati:
            return self.mercati[delta]
        C = np.ones((ND, 24, self.S))
        R = self.R0.copy()
        ok = np.zeros((ND, self.S), bool)
        o, hi, lo, p1 = (np.full((ND, self.S), np.nan) for _ in range(4))
        C[:, 23, :] = 1 + self.R0
        for j, a in self.h.items():
            if a is None:
                continue
            x = a[delta:delta + ND * 24]
            g = x.reshape(ND, 24, 4)
            o0, chius = g[:, 0, 0], g[:, :, 3]
            buoni = np.isfinite(o0) & np.isfinite(chius).any(axis=1)
            for k in np.flatnonzero(buoni):
                C[k, :, j] = pd.Series(chius[k]).ffill().fillna(o0[k]).to_numpy() / o0[k]
            ok[:, j] = np.isfinite(g[:, :2, :]).all(axis=(1, 2))
            o[:, j], hi[:, j], lo[:, j], p1[:, j] = g[:, 0, 0], g[:, 0, 1], g[:, 0, 2], g[:, 1, 0]
            if delta:
                poi = a[delta + 24:delta + 24 + ND * 24:24, 0]
                v = poi / o0[:len(poi)] - 1
                R[:, j] = np.where(np.isfinite(v), v, self.R0[:, j])
        self.mercati[delta] = {"C": C, "R": R, "ok": ok, "o": o, "h": hi, "l": lo, "p1": p1}
        return self.mercati[delta]

    def prezzo_spesa(self, m: dict, D: np.ndarray) -> np.ndarray:
        """Il costo per unita' di ogni variazione D (giorni x monete), come `cinquantaseiesima.spese_a_limite`."""
        compra = D > 0
        with np.errstate(all="ignore"):
            limite = np.where(compra, m["l"] < m["o"], m["h"] > m["o"])
            contro = np.where(compra, m["p1"] / m["o"] - 1, 1 - m["p1"] / m["o"])
        c = np.where(limite, cs.MAKER, self.costo[None, :] + contro)
        return np.where(m["ok"], c, self.costo[None, :])

    def periodi(self, W: np.ndarray, delta: int = 0, volte: float = 1.0, corr: np.ndarray | None = None, spese=None) -> dict:
        """Il periodo giornaliero di `duecentosettantacinquesima.simula` per le posizioni W (giorni x monete, in quota del conto).
        ``corr`` (giorni x 24): correzione oraria degli eventi usciti dentro la giornata. ``volte``: moltiplica le spese."""
        m = self.mercato(delta)
        D = np.where(np.abs(cu.variazioni(W, m["R"])) > 1e-9, cu.variazioni(W, m["R"]), 0.0)
        S = self.S
        sp = (np.abs(D) * self.prezzo_spesa(m, D)).sum(axis=1) * volte
        ap = (np.abs(W) * self.prezzo_spesa(m, W)).sum(axis=1) * volte
        lordo, fund = (W * m["R"]).sum(axis=1), (W * self.F).sum(axis=1)
        nz_, C_, w_ = [], [], []
        for k in range(ND):
            nz = np.flatnonzero(W[k])
            C, w = m["C"][k][:, nz], W[k, nz]
            if corr is not None and corr[k].any():
                nz, C, w = np.append(nz, S), np.column_stack([C, 1 + corr[k]]), np.append(w, 1.0)
                lordo[k] += corr[k, 23]
            nz_.append(nz)
            C_.append(C)
            w_.append(w)
        if spese is not None:
            sp, ap = spese
        return {"nome": "X", "H": 24, "n": ND, "day0": GIORNI.astype(np.int64), "nz": nz_, "C": C_, "w": w_, "sp_n": sp, "lordo": lordo, "fund": fund,
                "costo": np.append(self.costo, 0.0) * volte, "apertura": lambda k: float(ap[k]), "spese": (sp, ap)}


def corri(P: dict) -> dict:
    s = d275.simula(P, None, True, "giusto")
    m, rg, wk = d275.metriche(s, GIORNI, None)
    vault.controlla_serie(pd.Series(rg, index=GIORNI), "giorni")
    return {"rg": rg, "E": s["E"], "dd_ora": m["discesa_con_chiusure_orarie"], "stop": [int(e["giorno"]) for e in s["eventi"]]}


def numeri(rg: np.ndarray) -> dict:
    E = np.cumprod(1 + rg)
    Ea = np.concatenate([[1.0], E])
    anni = ANNO[:len(rg)]
    return {"annuo": float(E[-1] ** (365 / len(rg)) - 1), "discesa": float((Ea / np.maximum.accumulate(Ea) - 1).min()),
            "sharpe": float(rg.mean() / rg.std(ddof=1) * np.sqrt(365)), "finale": float(E[-1]), "giorno_peggiore": float(rg.min()),
            "anni": {a: float(np.prod(1 + rg[anni == a]) - 1) for a in ANNI}}


def settimanale(rg: np.ndarray) -> np.ndarray:
    return (1 + rg).reshape(208, 7).prod(axis=1) - 1


# ------------------------------------------------------------------ eventi: rendimenti rifatti, pesi e correzioni
def eventi_nel_conto(dati: Dati, ev: list, delta: int = 0):
    """(E giorni x monete, L, correzione giorni x 24, uscite) per la lista di eventi (gia' col massimo di 20)."""
    m = dati.mercato(delta)
    E = np.zeros((ND, dati.S))
    corr = np.zeros((ND, 24))
    aperti = np.zeros(ND)
    uscite = {}
    b = dati.btc
    for i, (e, tipo, s, n, _) in enumerate(ev):
        j, a = dati.sim.index(s), e - PRIMO
        fine = min(a + n, ND)
        h = dati.h.get(j)
        stop = None
        if tipo == "N3" and h is not None and np.isfinite(h[a * 24 + delta, 0]):
            p0 = h[a * 24 + delta, 0]
            tratto = h[a * 24 + delta:fine * 24 + delta, 1]
            su = np.flatnonzero(tratto >= p0 * (1 + tr.STOP))
            if len(su):
                stop = (a + int(su[0]) // 24, int(su[0]) % 24, p0 * (1 + tr.STOP) * (1 + tr.SCARTO_STOP))
        if stop:
            k, t, pc = stop
            fine = k + 1
            o = m["o"][k, j]
            o = o if np.isfinite(o) else pc / (1 + tr.STOP)
            q = m["C"][k, t:, j]
            bq = m["C"][k, t:, b]
            corr[k, t:] += 0.05 * (q - pc / o) - 0.05 * (bq - bq[0])
        E[a:fine, j] -= 0.05
        E[a:fine, b] += 0.05
        aperti[a:fine] += 1
        uscite[i] = stop
    return E, np.minimum(0.10 * aperti, 2.0), corr, uscite


def eventi_da_soli(dati: Dati, ev: list, volte: float = 1.0):
    """La serie degli eventi da soli (5% l'uno, costi loro), giorno per giorno sui prezzi, e la parita' con i file."""
    pan = dati.cx["pan"]
    t0 = int(pan["t0"])
    giorni = np.arange(pan["close"].shape[0]) + t0
    b = dati.btc
    fb = pd.Series(pan["funding"][:, b], index=giorni)
    cb = dati.tutte[b][["open", "high", "close"]]
    costo = vu.COSTO_MONETA + vu.COSTO_BTC
    serie = np.zeros(ND)
    diff, somma_mia, somma_file, senza = [], 0.0, 0.0, 0
    for e, tipo, s, n, r_file in ev:
        j = dati.sim.index(s)
        f = pd.Series(pan["funding"][:, j], index=giorni)
        i0 = e - t0
        stop_h, pc, pb_x = None, None, None
        if tipo == "N3":
            c = dati.tutte[j]
            if c.empty or e * 24 not in c.index:
                senza += 1
                continue
            c = c[["open", "high", "close"]]
            op = tr.operazione(c, cb, f, fb, e, True)
            if not op:
                senza += 1
                continue
            r = op["r"]
            uscita_h = e * 24 + int(round(op["giorni"] * 24))
            fine_g = uscita_h // 24 if not op["fermata"] else uscita_h // 24 + 1
            p0, b0 = c.loc[e * 24, "open"], cb.loc[e * 24, "open"]
        else:
            r = vu.rendimento(pan, j, b, i0, n)
            fine_g = e + n
            p0, b0 = pan["open"][i0, j], pan["open"][i0, b]
        fine = min(fine_g, FINE)
        v = -costo * volte / 2
        prima = 0.0
        for g in range(e, fine):
            k = g - PRIMO
            if g == fine_g - 1:                                   # l'ultimo giorno: il valore finale e' quello della ricerca
                val = r + costo - costo * volte
            else:
                cp = vu._prezzo(pan["open"], pan["close"], g + 1 - t0, j)
                bp = vu._prezzo(pan["open"], pan["close"], g + 1 - t0, b)
                val = -(cp / p0 - 1) + (bp / b0 - 1) + f.loc[e:g].sum() - fb.loc[e:g].sum() - costo * volte / 2
            if g == e:
                prima = 0.0
            serie[k] += 0.05 * (val - prima)
            prima = val
        if np.isfinite(r_file):
            diff.append(abs(r - r_file))
            somma_mia += r
            somma_file += r_file
    finiti = sum(np.isfinite(x[4]) for x in ev)                   # chi non si rifa' (senza candele) conta come non tornato
    diff = np.array(diff)
    par = {"eventi": len(ev), "confrontati": int(len(diff)), "senza_candele": senza, "quota_entro_0,1_punti": float((diff <= 0.001).sum() / finiti), "finiti_nel_periodo": int(finiti),
           "differenza_massima": float(diff.max()), "somma_mia": somma_mia, "somma_file": somma_file,
           "scarto_somma": float(abs(somma_mia / somma_file - 1))}
    par["regge"] = bool(par["quota_entro_0,1_punti"] >= 0.99 and par["scarto_somma"] <= 0.01)
    return serie, par


# ------------------------------------------------------------------ le versioni
def famiglie(cx, sett, gior):
    k = np.searchsorted(cx["ps"]["lunedi"], GIORNI, side="right") - 1
    F = sum(1.5 * sett[n][k] for n in SETT) / 5
    G = sum(1.5 * gior[n] for n in GIOR) / 5
    return F, G


def accordo(F, G):
    A = 0.5 * F + 0.5 * G
    B = A.copy()
    quante = np.zeros((ND, 2), int)
    ripiego = np.zeros((ND, 2), bool)
    for d in range(ND):
        for lato, segno in enumerate((1, -1)):
            lat = A[d] * segno > 0
            keep = (F[d] * segno > 0) & (G[d] * segno > 0) & lat
            if keep.sum() >= 5:
                B[d, lat] = 0.0
                B[d, keep] = A[d, keep] * 1.5 / np.abs(A[d, keep]).sum()
                quante[d, lato] = keep.sum()
            else:
                quante[d, lato] = lat.sum()
                ripiego[d, lato] = True
    return B, quante, ripiego


def posizioni_conto(dati: Dati, core, E, L, fattore=None):
    """Le famiglie ridotte a (3 - L)/3 (per il fattore), piu' gli eventi, tetto 50% per moneta, niente sotto il minimo."""
    X = core * ((3.0 - L) / 3.0)[:, None]
    if fattore is not None:
        X = X * fattore[:, None]
    X = X + E
    X[np.abs(X) < 1e-12] = 0.0
    for d in np.flatnonzero((np.abs(X) > 0.5 + 1e-12).any(axis=1)):
        nz = np.flatnonzero(X[d])
        p = f5.tetto_per_moneta({int(j): X[d, j] / 1.5 for j in nz}, 0.5, 1.5)[0]
        for j, v in p.items():
            X[d, j] = 1.5 * v
    prima = X.copy()
    X[np.abs(X) * CAPITALE < dati.minimo[None, :]] = 0.0
    return X, prima


def fattore_c(rA: np.ndarray) -> np.ndarray:
    v = np.full(ND, np.nan)
    for d in range(30, ND):
        v[d] = rA[d - 30:d].std(ddof=1)
    out = np.ones(ND)
    for d in range(90, ND):
        rif = np.median(v[30:d])
        if v[d] > 0:
            out[d] = min(1.0, rif / v[d])
    return out


def versioni(dati, F, G, ev, delta=0, volte=1.0, con_eventi=True, giorno_dopo=False):
    A0 = 0.5 * F + 0.5 * G
    B0, quante, ripiego = accordo(F, G)
    if con_eventi:
        E, L, corr, _ = eventi_nel_conto(dati, ev, delta)
    else:
        E, L, corr = np.zeros((ND, dati.S)), np.zeros(ND), None
    out = {}
    fatt = None
    for n in ("A", "B", "C"):
        if n == "C":
            fatt = fattore_c(out["A"]["rg"])
        X, prima = posizioni_conto(dati, B0 if n == "B" else A0, E, L, fatt if n == "C" else None)
        if giorno_dopo:
            X = np.vstack([np.zeros((1, dati.S)), X[:-1]])
        P = dati.periodi(X, delta, volte, corr)
        r = corri(P)
        r.update(X=X, prima=prima, P=P, L=L, fattore=fatt if n == "C" else None)
        out[n] = r
    out["_"] = {"quante": quante, "ripiego": ripiego, "E": E, "L": L, "corr": corr}
    return out


# ------------------------------------------------------------------ passo 1: parita'
def identita_senza_i_file_nuovi(nomi):
    """Come nella prova 302 (P60): senza i file orari arrivati dopo il 24 dicembre 2026 la strategia deve ridare la sua serie salvata."""
    import datetime as dt
    from research.programma5.strumenti import motore5 as m5
    from research.programma6 import quarta as qa
    soglia = dt.datetime(2026, 12, 24, 7, 0, tzinfo=dt.timezone.utc).timestamp()
    originale, tolti = qa.ore, set()

    def ore_di_prima(simbolo):
        tutti = sorted((qa.DATI / simbolo / "ore").glob("*.zip"))
        file = [f for f in tutti if f.stat().st_mtime < soglia]
        tolti.update((simbolo, f.name) for f in tutti if f.stat().st_mtime >= soglia)
        if not file:
            return pd.DataFrame()
        df = pd.concat([m5._csv_da_zip(f, m5.KLINE) for f in file], ignore_index=True)
        df["ora"] = m5._ms(df["open_time"]) // 3_600_000
        df = df.drop_duplicates("ora", keep="last").set_index("ora").sort_index()[["open", "high", "low", "close"]].astype(float)
        return df.reindex(np.arange(df.index.min(), df.index.max() + 1))

    qa.ore = ore_di_prima
    try:
        cx, sett, gior = carica()
        out = {}
        for n in nomi:
            _, E, P = motore_proprio(cx, n, sett, gior)
            if n in ("F5", "F5T", "F5TC", "F5TB"):
                E = d282.simula_m(P, "minuto", d282.Mark())["E"]
            cf = float(np.prod(1 + salvata(n)["rendimento"].to_numpy()))
            out[n] = {"finale": float(E[-1]), "scarto": float(abs(E[-1] / cf - 1)), "file_tolti": len(tolti)}
    finally:
        qa.ore = originale
    return out


def riempi_buchi(cx, dati, monete) -> dict:
    """In questa macchina il pannello giornaliero non ha alcuni giorni di monete nuove degli eventi: prezzi dalle candele a 1 ora e funding dai file,
    solo dove il pannello non ha l'apertura, solo fino al 29 dicembre 2024. I pesi delle strategie sono gia' calcolati e non cambiano."""
    from research.programma6 import seconda as sc
    from research.src.dati import funding_da_zip
    pan = cx["pan"]
    t0, T = int(pan["t0"]), pan["open"].shape[0]
    for k in ("open", "close", "funding"):
        pan[k] = np.array(pan[k], float)
    out = {}
    for s in monete:
        j = dati.sim.index(s)
        b = dati.tutte[j]
        if b.empty:
            continue
        righe = []
        for f in sorted((sc.DATI / sc.simbolo_base(s)[0] / "funding").glob("*.zip")):
            righe += funding_da_zip(f)
        d = pd.DataFrame(righe, columns=["ts", "ore", "tasso"]).drop_duplicates("ts")
        fd = d.groupby(d["ts"] // 86_400_000)["tasso"].sum() if len(d) else pd.Series(dtype=float)
        n = 0
        for i in range(PRIMO - t0, min(T, FINE + 1 - t0)):
            g = i + t0
            if np.isfinite(pan["open"][i, j]) or g * 24 not in b.index or not np.isfinite(b.loc[g * 24, "open"]):
                continue
            giorno = b.reindex(np.arange(g * 24, g * 24 + 24))["close"].dropna()
            pan["open"][i, j], pan["close"][i, j] = b.loc[g * 24, "open"], giorno.iloc[-1]
            pan["funding"][i, j] = float(fd.get(g, 0.0))
            n += 1
        if not n:
            continue
        out[s] = n
        for k in range(ND):
            i = PRIMO - t0 + k
            o0, o1 = pan["open"][i, j], pan["open"][i + 1, j] if i + 1 < T else np.nan
            if dati.R0[k, j] == 0 and np.isfinite(o0):
                dati.R0[k, j] = (o1 / o0 if np.isfinite(o1) else pan["close"][i, j] / o0) - 1
            dati.F[k, j] = pan["funding"][i, j]
    return out


def prepara():
    cx, sett, gior = carica()
    ev = al_massimo_20(lista_eventi())
    usate = set()
    for W in list(sett.values()) + list(gior.values()):
        usate |= set(np.flatnonzero((W != 0).any(axis=0)).tolist())
    sim = list(cx["pan"]["simboli"])
    usate |= {sim.index(x[2]) for x in ev} | {sim.index("BTCUSDT")}
    log("monete", len(usate), "eventi", len(ev))
    dati = Dati(cx, sorted(usate))
    log("candele caricate")
    log("monete degli eventi riempite dai file:", riempi_buchi(cx, dati, sorted({x[2] for x in ev})))
    return cx, sett, gior, ev, dati


def salvata(n):
    d = pd.read_csv(mis.P7 / f"risultati_{mis.SERIE[n]}.csv.gz")
    d = d[d[d.columns[0]] < FINE]
    assert np.array_equal(d[d.columns[0]].to_numpy(), GIORNI)
    return d


def motore_proprio(cx, n, sett, gior, volte=1.0):
    """La strategia da sola con il motore con cui e' nata (stop orario); spese per ``volte``."""
    if n in GIOR:
        P = d275.periodi_G({**cx, "W": {"X": gior[n]}}, "X")
    elif n == "F5TL":
        P = d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": sett[n]}})
    else:
        P = d282.periodi(cx, sett[n])
    if volte != 1.0:
        ap = P["apertura"]
        P = {**P, "sp_n": np.asarray(P["sp_n"]) * volte, "apertura": lambda k, ap=ap: ap(k) * volte, "costo": P["costo"] * volte}
    s = d275.simula(P, None, True, "giusto")
    E = s["E"]
    return E / np.concatenate([[1.0], E[:-1]]) - 1, E, P


def passo_parita():
    RIS.mkdir(parents=True, exist_ok=True)
    cm = d275.commit()
    cx, sett, gior, ev, dati = prepara()
    par, serie = {}, {}
    for n in (*SETT, *GIOR):
        rg, E, P = motore_proprio(cx, n, sett, gior)
        if n == "G1N":
            stima = mis.g1n().to_numpy()
            par[n] = {"finale_rifatto": float(E[-1]), "finale_stima": float(np.prod(1 + stima)), "scarto": float(abs(E[-1] / np.prod(1 + stima) - 1)),
                      "sharpe_rifatto": numeri(rg)["sharpe"], "sharpe_stima": numeri(stima)["sharpe"], "regge": True, "stima": True}
            serie[n] = rg
        else:
            d = salvata(n)
            cf = np.cumprod(1 + d["rendimento"].to_numpy())
            par[n] = {"finale_rifatto": float(E[-1]), "finale_salvato": float(cf[-1]), "scarto": float(abs(E[-1] / cf[-1] - 1)), "motore": "orario"}
            if par[n]["scarto"] > 0.01 and n in ("F5", "F5T", "F5TC", "F5TB"):
                E2 = d282.simula_m(P, "minuto", d282.Mark())["E"]
                par[n] |= {"motore": "minuto", "scarto_orario": par[n]["scarto"], "finale_rifatto": float(E2[-1]), "scarto": float(abs(E2[-1] / cf[-1] - 1))}
            par[n]["regge"] = bool(par[n]["scarto"] <= 0.01)
            serie[n] = d["rendimento"].to_numpy()
        log(n, "scarto", round(par[n]["scarto"], 5), par[n].get("motore", "stima"))
    fuori = [n for n in (*SETT, *GIOR) if not par[n]["regge"]]
    if fuori:
        for n, v in identita_senza_i_file_nuovi(fuori).items():
            par[n] |= {"scarto_con_i_file_di_oggi": par[n]["scarto"], "scarto_senza_i_file_nuovi": v["scarto"], "file_tolti": v["file_tolti"],
                       "regge": bool(v["scarto"] <= 0.01)}
            log(n, "senza i file nuovi, scarto", v["scarto"])
    # il motore giornaliero di questo file deve essere quello della 275
    mio = corri(dati.periodi(1.5 * gior["G1"]))
    par["motore_di_questo_file_su_G1"] = {"scarto": float(abs(mio["E"][-1] / par["G1"]["finale_rifatto"] - 1))}
    par["motore_di_questo_file_su_G1"]["regge"] = bool(par["motore_di_questo_file_su_G1"]["scarto"] <= 1e-6)
    ev_serie, pe = eventi_da_soli(dati, ev)
    stima = mis.eventi().to_numpy()
    pe |= {"composto_rifatto": float(np.prod(1 + ev_serie) - 1), "composto_stima_spalmata": float(np.prod(1 + stima) - 1),
           "sharpe_rifatto": numeri(ev_serie)["sharpe"], "sharpe_stima": numeri(stima)["sharpe"],
           "discesa_rifatta": numeri(ev_serie)["discesa"], "discesa_stima": numeri(stima)["discesa"]}
    par["eventi"] = pe
    serie["eventi"] = ev_serie
    log("eventi", json.dumps(pe))
    pd.DataFrame(serie, index=pd.Index(GIORNI, name="giorno")).to_csv(RIS / "giorni_strategie.csv.gz")
    (RIS / "parita.json").write_text(json.dumps(par, indent=1, default=d275.conv))
    for k, v in par.items():
        prove.registra(ID, f"controllo_parita_{k}", {"controllo": f"parita {k}", "periodo": "2021-01-04..2024-12-29"}, SCALA, ND, v,
                       "regge" if v["regge"] else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
    log("motore", par["motore_di_questo_file_su_G1"], "| non reggono:", [k for k, v in par.items() if not v["regge"]])


# ------------------------------------------------------------------ passo 2: versioni, confronti, criteri
def parti_uguali(serie: pd.DataFrame) -> np.ndarray:
    """Un undicesimo a testa, conti separati, riportati alle quote ogni lunedi'."""
    X = serie.to_numpy().reshape(208, 7, serie.shape[1])
    out, cap = [], 1.0
    for s in range(208):
        v = np.cumprod(1 + X[s], axis=0).mean(axis=1)
        out.extend(v / np.concatenate([[1.0], v[:-1]]) - 1)
    return np.array(out)


def scala_F5TL(P, k: float) -> np.ndarray:
    ap = P["apertura"]
    Q = {**P, "w": [w * k for w in P["w"]], "sp_n": np.asarray(P["sp_n"]) * k, "lordo": np.asarray(P["lordo"]) * k, "fund": np.asarray(P["fund"]) * k,
         "apertura": lambda i: ap(i) * k}
    E = d275.simula(Q, None, True, "giusto")["E"]
    return E / np.concatenate([[1.0], E[:-1]]) - 1


def alla_stessa_discesa(P, voluta: float):
    if voluta < numeri(scala_F5TL(P, 1.0))["discesa"] - 1e-9:
        return None, None
    lo, hi = 0.0, 1.0
    for _ in range(30):
        m = (lo + hi) / 2
        if numeri(scala_F5TL(P, m))["discesa"] < voluta:
            hi = m
        else:
            lo = m
    return lo, scala_F5TL(P, lo)


def criterio1(v, b) -> bool:
    return bool((v["annuo"] > b["annuo"] and v["discesa"] >= b["discesa"]) or (v["annuo"] >= b["annuo"] and v["discesa"] >= b["discesa"] + 0.05))


def criterio2(v, u) -> bool:
    return bool(v["sharpe"] > u["sharpe"] and v["annuo"] >= u["annuo"])


def senza_episodio(rv, rb):
    d = np.log1p(settimanale(rv)) - np.log1p(settimanale(rb))
    s = np.convolve(d, np.ones(4), "valid")
    i = int(np.argmax(s))
    tieni = np.ones(ND, bool)
    tieni[i * 7:(i + 4) * 7] = False
    a = ANNO
    out = []
    for r in (rv, rb):
        E = np.cumprod(1 + r[tieni])
        Ea = np.concatenate([[1.0], E])
        out.append({"annuo": float(E[-1] ** (365 / len(E)) - 1), "discesa": float((Ea / np.maximum.accumulate(Ea) - 1).min())})
    return criterio1(*out), {"dal": str(pd.Timestamp(int(LUNEDI[i]) * 86400, unit="s").date()), "versione": out[0], "F5TL": out[1], "anni": int(len(a))}


def quanto_si_compra(dati, r, delta=0):
    X, prima = r["X"], r["prima"]
    pos, voluto = np.abs(X) > 0, np.abs(prima) > 0
    sotto = voluto & ~pos
    D = np.abs(cu.variazioni(X, dati.mercato(delta)["R"]))
    ordine = D > 1e-9
    grandi = D * CAPITALE >= dati.minimo[None, :]
    P = r["P"]
    lordo_max, netto_max = 0.0, 0.0
    for k in range(ND):
        w, C = P["w"][k], P["C"][k]
        nz = P["nz"][k]
        vera = nz < dati.S
        V = 1 + (C - 1) @ w
        lordo_max = max(lordo_max, float(((np.abs(w[vera]) * C[:, vera]).sum(axis=1) / V).max()) if vera.any() else 0.0)
    netto_max = float(np.abs(X.sum(axis=1)).max())
    lunghi, corti = np.where(X > 0, X, 0).sum(axis=1), np.where(X < 0, -X, 0).sum(axis=1)
    c1, c2 = -0.30 * lunghi + 0.10 * corti, -0.10 * lunghi + 0.30 * corti
    return {"monete_al_giorno_media": float(pos.sum(axis=1).mean()), "monete_al_giorno_max": int(pos.sum(axis=1).max()),
            "quota_posizioni_sotto_minimo": float(sotto.sum() / voluto.sum()), "quota_valore_non_comprato": float(np.abs(prima)[sotto].sum() / np.abs(prima).sum()),
            "variazioni_al_giorno": float(ordine.sum(axis=1).mean()), "variazioni_sopra_il_minimo_al_giorno": float((ordine & grandi).sum(axis=1).mean()),
            "quota_valore_variazioni_sotto_minimo": float(D[ordine & ~grandi].sum() / D[ordine].sum()),
            "moneta_piu_grande": float(np.abs(X).max()), "lordo_massimo_voluto": float(np.abs(X).sum(axis=1).max()), "lordo_massimo_dentro_la_giornata": lordo_max,
            "netto_massimo": netto_max, "colpo_comprate30_vendute10_peggiore": float(c1.min()), "colpo_comprate30_vendute10_mediano": float(np.median(c1)),
            "colpo_comprate10_vendute30_peggiore": float(c2.min()),
            "giorni_peggiori": [(str(pd.Timestamp(int(GIORNI[k]) * 86400, unit="s").date()), float(r["rg"][k])) for k in np.argsort(r["rg"])[:10]]}


def passo_versioni():
    cm = d275.commit()
    par = json.loads((RIS / "parita.json").read_text())
    assert all(v["regge"] for k, v in par.items() if k != "eventi"), "parita' non passata"
    con_ev = par["eventi"]["regge"]
    cx, sett, gior, ev, dati = prepara()
    if not con_ev:
        ev = []
    F, G = famiglie(cx, sett, gior)
    serie = pd.read_csv(RIS / "giorni_strategie.csv.gz", index_col="giorno")
    base = versioni(dati, F, G, ev)
    log("base fatta")
    ritardo = versioni(dati, F, G, ev, delta=1)
    log("ritardo di un'ora fatto")
    doppie = versioni(dati, F, G, ev, volte=2.0)
    dopo = versioni(dati, F, G, ev, giorno_dopo=True)
    senza = versioni(dati, F, G, ev, con_eventi=False)
    log("spese doppie, giorno dopo, senza eventi fatti")
    # confronti
    rb = serie["F5TL"].to_numpy()
    ru = parti_uguali(serie)
    doppia = {}
    for n in (*SETT, *GIOR):
        doppia[n], _, P = motore_proprio(cx, n, sett, gior, volte=2.0)
    doppia["eventi"] = eventi_da_soli(dati, ev, volte=2.0)[0] if ev else np.zeros(ND)
    doppia = pd.DataFrame(doppia, index=serie.index)[serie.columns]
    rb2, ru2 = doppia["F5TL"].to_numpy(), parti_uguali(doppia)
    _, _, Ptl = motore_proprio(cx, "F5TL", sett, gior)
    B, U, B2, U2 = numeri(rb), numeri(ru), numeri(rb2), numeri(ru2)
    res = {"commit": cm, "con_eventi": con_ev, "confronti": {"F5TL": B, "parti_uguali": U, "F5TL_spese_doppie": B2, "parti_uguali_spese_doppie": U2},
           "versioni": {}}
    res["confronti"]["F5TL"]["discesa_oraria"] = None
    colonne = {"F5TL": rb, "parti_uguali": ru}
    nuove = {f"{n}_323": pd.Series(settimanale(base[n]["rg"]), index=LUNEDI) for n in "ABC"}
    cand = {f"{n}_323": {**te.numeri_settimana(nuove[f"{n}_323"]), "annuo": numeri(base[n]["rg"])["annuo"], "per_anno": numeri(base[n]["rg"])["anni"]} for n in "ABC"}
    ex = ast.esame(nuove, cand)
    for n in "ABC":
        r = base[n]
        v = numeri(r["rg"])
        v["discesa_oraria"], v["stop"] = r["dd_ora"], [str(pd.Timestamp(g * 86400, unit="s").date()) for g in r["stop"]]
        rit, dop = numeri(ritardo[n]["rg"]), numeri(doppie[n]["rg"])
        k, stessa = alla_stessa_discesa(Ptl, v["discesa"])
        ep_ok, ep = senza_episodio(r["rg"], rb)
        anni_ok = all(x > 0 for x in v["anni"].values())
        e = ex["candidate"][f"{n}_323"]["in_vigore"]
        c = {"c1": criterio1(v, B), "c2": criterio2(v, U), "c3": bool(anni_ok and ep_ok),
             "c4_ritardo": bool(criterio1(rit, B) and criterio2(rit, U) and all(x > 0 for x in rit["anni"].values())),
             "c4_spese": bool(criterio1(dop, B2) and criterio2(dop, U2) and all(x > 0 for x in dop["anni"].values())),
             "c6": bool(e["esito"] == "PROMETTENTE")}
        res["versioni"][n] = {"misure": v, "criteri": c, "esame": e, "ritardo_un_ora": rit, "spese_doppie": dop,
                              "ritardo_un_giorno": numeri(dopo[n]["rg"]), "senza_eventi": numeri(senza[n]["rg"]), "episodio": ep,
                              "F5TL_alla_stessa_discesa": None if k is None else {"leva_quota": k, **numeri(stessa)},
                              "conto_1000": quanto_si_compra(dati, r)}
        colonne[n] = r["rg"]
        if k is not None:
            colonne[f"F5TL_stessa_discesa_{n}"] = stessa
        pd.DataFrame({"giorno": GIORNI, "rendimento": r["rg"], "capitale_fine_giorno": r["E"]}).to_csv(RIS / f"giorni_{n}.csv.gz", index=False)
        w = pd.DataFrame({"lunedi": LUNEDI, "netto": settimanale(r["rg"])})
        vault.controlla_serie(pd.Series(w["netto"].to_numpy(), index=LUNEDI), "settimane")
        w.to_csv(RIS / f"settimane_{n}.csv.gz", index=False)
    res["B_monete"] = {"medie_per_lato": base["_"]["quante"].mean(axis=0).tolist(), "giorni_di_ripiego_per_lato": base["_"]["ripiego"].sum(axis=0).tolist()}
    res["eventi_nel_conto"] = {"quota_media": float(base["_"]["L"].mean()), "quota_massima": float(base["_"]["L"].max()), "operazioni": len(ev),
                               "giorni_con_eventi": int((base["_"]["L"] > 0).sum())}
    res["C_fattore"] = {"medio": float(base["C"]["fattore"].mean()), "minimo": float(base["C"]["fattore"].min()), "giorni_ridotti": int((base["C"]["fattore"] < 1).sum())}
    pd.DataFrame(colonne, index=pd.Index(GIORNI, name="giorno")).to_csv(RIS / "giorni_confronti.csv.gz")
    (RIS / "riepilogo.json").write_text(json.dumps(res, indent=1, default=d275.conv))
    for k in ("F5TL", "parti_uguali"):
        stampa(k, res["confronti"][k])
    for n in "ABC":
        stampa(n, res["versioni"][n]["misure"])
        log(n, res["versioni"][n]["criteri"])


def stampa(k, v):
    log(f"{k:13s} {100 * v['annuo']:.0f}% dd {100 * v['discesa']:.1f} sh {v['sharpe']:.2f} " + " ".join(f"{100 * x:+.0f}" for x in v["anni"].values()))


# ------------------------------------------------------------------ passo 3: il caso
def passo_caso():
    cm = d275.commit()
    res = json.loads((RIS / "riepilogo.json").read_text())
    cx, sett, gior, ev, dati = prepara()
    if not res["con_eventi"]:
        ev = []
    F, G = famiglie(cx, sett, gior)
    A0 = 0.5 * F + 0.5 * G
    base = versioni(dati, F, G, ev)
    quante, ripiego = base["_"]["quante"], base["_"]["ripiego"]
    E, L, corr = base["_"]["E"], base["_"]["L"], base["_"]["corr"]
    sh = lambda r: float(r.mean() / r.std(ddof=1) * np.sqrt(365))
    pan = cx["pan"]
    i0 = PRIMO - int(pan["t0"])
    O = np.asarray(pan["open"], float)[i0:i0 + ND]
    ammessi = {}
    for e, tipo, s, n, _ in ev:
        if (s, n) not in ammessi:
            ok = np.isfinite(O[:, dati.sim.index(s)])
            ammessi[(s, n)] = np.flatnonzero(np.convolve(ok, np.ones(n), "valid") == n)
    latiA = [[np.flatnonzero(A0[d] > 0), np.flatnonzero(A0[d] < 0)] for d in range(ND)]
    for nome in "ABC":
        out = RIS / f"caso_{nome}.csv"
        fatti = len(pd.read_csv(out)) if out.exists() else 0
        if nome == "A" and not ev:
            continue
        for i in range(fatti, N_CASO):
            rng = np.random.default_rng([SEME, "ABC".index(nome), i])
            if nome == "A":
                nuovi = []
                for e, tipo, s, n, r in ev:
                    a = ammessi[(s, n)]
                    if len(a):
                        nuovi.append((int(rng.choice(a)) + PRIMO, tipo, s, n, r))
                nuovi = al_massimo_20(sorted(nuovi, key=lambda x: (x[0], x[1], x[2])))
                E2, L2, c2, _ = eventi_nel_conto(dati, nuovi)
                X, _ = posizioni_conto(dati, A0, E2, L2)
                P = dati.periodi(X, corr=c2)
            elif nome == "B":
                W = A0.copy()
                for d in range(ND):
                    for lato in (0, 1):
                        if ripiego[d, lato]:
                            continue
                        lat = latiA[d][lato]
                        sel = rng.choice(lat, size=min(quante[d, lato], len(lat)), replace=False)
                        W[d, lat] = 0.0
                        W[d, sel] = A0[d, sel] * 1.5 / np.abs(A0[d, sel]).sum()
                X, _ = posizioni_conto(dati, W, E, L)
                P = dati.periodi(X, corr=corr, spese=base["B"]["P"]["spese"])
            else:
                f = base["C"]["fattore"].reshape(52, 28)[rng.permutation(52)].ravel()
                X, _ = posizioni_conto(dati, A0, E, L, f)
                P = dati.periodi(X, corr=corr)
            r = corri(P)
            pd.DataFrame([{"i": i, "sharpe": sh(r["rg"]), "annuo": numeri(r["rg"])["annuo"]}]).to_csv(out, mode="a", header=not out.exists(), index=False)
            if i % 25 == 0:
                log("caso", nome, i)
    for nome in "ABC":
        out = RIS / f"caso_{nome}.csv"
        v = res["versioni"][nome]
        if not out.exists():
            v["criteri"]["c5"], v["caso"] = False, None
            continue
        d = pd.read_csv(out)
        assert len(d) == N_CASO
        q = float((d["sharpe"] < v["misure"]["sharpe"]).mean())
        v["caso"] = {"percentile": q, "sharpe_mediano": float(d["sharpe"].median()), "sharpe_95": float(d["sharpe"].quantile(0.95))}
        v["criteri"]["c5"] = bool(q >= 0.95)
        log(nome, v["caso"])
    passano = [n for n in "ACB" if all(res["versioni"][n]["criteri"].values())]
    res["passano"], res["proposta"] = passano, passano[0] if passano else None
    (RIS / "riepilogo.json").write_text(json.dumps(res, indent=1, default=d275.conv))
    perche = {"A": "un conto solo, famiglie meta' e meta' piu' eventi", "B": "solo le monete su cui le famiglie sono d'accordo", "C": "A con leva secondo l'agitazione"}
    for n in "ABC":
        v = res["versioni"][n]
        prove.registra(ID, n, {"versione": n, "regola": perche[n], "stop": 0.35, "tetto": 0.5, "capitale": CAPITALE, "periodo": "2021-01-04..2024-12-29"}, SCALA, ND,
                       {"misure": v["misure"], "criteri": v["criteri"], "caso": v["caso"], "esame": v["esame"]},
                       "promettente" if n in passano else "non promettente", seme=SEME, commit=cm)
    log("passano:", passano)


if __name__ == "__main__":
    {"parita": passo_parita, "versioni": passo_versioni, "caso": passo_caso}[sys.argv[1]]()
