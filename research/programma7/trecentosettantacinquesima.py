"""Prova 375: vicinanza al massimo di 52 settimane fra le monete (regole in TRECENTOSETTANTACINQUESIMA.md, congelate).

Uso: python3 -m research.programma7.trecentosettantacinquesima
Per il periodo chiuso (solo se aperto dalla sessione principale): lettori.apri(375) e poi calcola(dal, al)."""
from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori as le
from research.src import vault
from research.src.prove import registra

RIS = Path(__file__).resolve().parent / "risultati_trecentosettantacinquesima"
ID = "trecentosettantacinquesima"
SEME = 375
ESTRAZIONI = 200
MINIMI = json.loads((Path(__file__).resolve().parents[1] / "src" / "minimi_binance.json").read_text())["filtri"]
VERSIONI = ("A", "B", "C")


def g(x: date) -> int:
    return (x - date(1970, 1, 1)).days


def lunedi(d: int) -> bool:
    return (d + 3) % 7 == 0


def anno(d: int) -> int:
    return date.fromordinal(date(1970, 1, 1).toordinal() + int(d)).year


class Dati:
    """Pannello, filtri per moneta e, a richiesta, ore (apertura) e funding in USDT per unità."""

    def __init__(self, pan: dict, pronti: bool = False):
        self.t0, self.nomi, self.pronti = int(pan["t0"]), list(pan["simboli"]), pronti
        self.O, self.H, self.L, self.C, self.V = (np.asarray(pan[k], float) for k in ("open", "high", "low", "close", "quote_volume"))
        self.T, self.S = self.C.shape
        self.vivo = np.isfinite(self.C) & np.isfinite(self.O) & (self.V > 0)
        self.stim = np.asarray(pan.get("funding_stimato", np.zeros((self.T, self.S))), bool) & self.vivo
        self.ultimo = np.array([np.flatnonzero(self.vivo[:, j])[-1] if self.vivo[:, j].any() else -1 for j in range(self.S)])
        self.cum = np.vstack([np.zeros(self.S, int), np.cumsum(self.vivo, axis=0)])
        self.btc = self.nomi.index("BTCUSDT")
        base = [n.split("_prima_del_")[0] for n in self.nomi]
        self.passo = np.array([MINIMI.get(b, {}).get("passo", 0.0) for b in base], float)
        self.minimo = np.array([MINIMI.get(b, {}).get("valore_minimo", 5.0) for b in base], float)
        self.scarto = np.array([0.0001 if b in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for b in base])
        self.F = np.zeros((self.T, self.S))          # funding pagato da chi è comprato di 1 unità nel giorno
        self.H1 = np.full((self.T, self.S), np.nan)  # apertura delle 01:00
        self.caricate: set = set()
        self.mancanti: set = set()

    def carica(self, j: int) -> None:
        if j in self.caricate or self.pronti:
            return
        self.caricate.add(j)
        nome = self.nomi[j]
        try:
            o = le.ore(nome)
        except le.DatoMancante:
            self.mancanti.add(f"ore {nome}")
            return
        ore, ap, ch = o.index.to_numpy(np.int64), o["open"].to_numpy(float), o["close"].to_numpy(float)
        h1 = ore[ore % 24 == 1]
        i = h1 // 24 - self.t0
        ok = (i >= 0) & (i < self.T)
        self.H1[i[ok], j] = ap[ore % 24 == 1][ok]
        try:
            f = le.funding(nome)
        except le.DatoMancante:
            self.mancanti.add(f"funding {nome}")
            return
        minuto = np.rint(f["ts"].to_numpy(float) / 60_000).astype(np.int64)
        h = minuto // 60
        k = np.searchsorted(ore, h)
        esatta = (k < len(ore)) & (ore[np.minimum(k, len(ore) - 1)] == h)
        prezzo = np.where(esatta, ap[np.minimum(k, len(ore) - 1)], ch[np.maximum(k - 1, 0)])
        i = (minuto - 1) // 1440 - self.t0
        ok = (i >= 0) & (i < self.T)
        np.add.at(self.F[:, j], i[ok], f["tasso"].to_numpy(float)[ok] * prezzo[ok])


def ammesse(D: Dati, d: int, filtro: bool = True):
    """Monete ammesse il lunedì d (dati fino a d-1), con la vicinanza. Restituisce (indici in classifica crescente, valori)."""
    i = d - D.t0
    if i < 30:
        return np.array([], int), np.array([])
    tutti30 = (D.cum[i] - D.cum[i - 30]) == 30
    c = np.flatnonzero(tutti30)
    med = np.median(D.V[i - 30:i, c], axis=0)
    c = sorted(c, key=lambda j: (-med[np.searchsorted(c, j)], D.nomi[j]))[:100]
    if filtro:
        c = [j for j in c if D.cum[i, j] >= 180]
    c = np.array(c, int)
    if not len(c):
        return c, np.array([])
    a = max(i - 364, 0)
    finestra = np.where(D.vivo[a:i, c], D.C[a:i, c], np.nan)
    v = np.round(D.C[i - 1, c] / np.nanmax(finestra, axis=0), 12)
    ordine = sorted(range(len(c)), key=lambda k: (v[k], D.nomi[c[k]]))
    return c[ordine], v[ordine]


def gruppi(D: Dati, lun: list, filtro: bool = True, rng=None) -> dict:
    """{lunedì: (comprate, vendute, n ammesse)}; con rng le monete sono estratte a caso."""
    out = {}
    for d in lun:
        c, _ = AMMESSE[(id(D), d, filtro)]
        k = len(c) // 5
        if k < 5:
            out[d] = (np.array([], int), np.array([], int), len(c))
        elif rng is None:
            out[d] = (c[-k:], c[:k], len(c))
        else:
            p = rng.permutation(c)
            out[d] = (p[:k], p[k:2 * k], len(c))
    return out


AMMESSE: dict = {}


def pesi(D: Dati, lun: list, gr: dict, ver: str) -> dict:
    singoli = []
    for d in lun:
        alte, basse, _ = gr[d]
        w = np.zeros(D.S)
        if len(alte):
            w[alte] = 0.5 / len(alte)
            if ver != "C":
                w[basse] = -0.5 / len(basse)
        singoli.append(w)
    if ver != "B":
        return dict(zip(lun, singoli))
    return {d: sum(singoli[max(n - 3, 0):n + 1]) / 4 for n, d in enumerate(lun)}


def simula(D: Dati, W: dict, ver: str, dal: int, al: int, conto: float = 1000.0, ora: bool = False, severo: bool = False, dettaglio: bool = False) -> dict:
    """Conto composto giorno per giorno. Ordini il lunedì all'apertura (o alle 01:00 con `ora`); alla fine si chiude tutto."""
    S, b = D.S, D.btc
    q, m = np.zeros(S), np.full(S, np.nan)
    attesa = np.zeros(S, bool)
    costo = np.full(S, 0.0015) if D.pronti else 0.0005 + (np.full(S, 0.001) if severo else D.scarto)
    eq = conto
    fine_lun = max(d for d in range(dal, al + 1) if lunedi(d))
    D.carica(b)
    giorni = {k: [] for k in ("lordo", "spese", "funding", "netto", "comprato", "venduto", "peggio")}
    cont = dict(ordini=0, saltati_minimo=0, saltati_passo=0, saltati_fermo=0, funding_stimato=0, scambiato=0.0, sparite=0)
    ops, vive, uscite = [], {}, {}
    squil, peso_max, vend_oltre = [], 0.0, 0
    cur = {"lordo": np.zeros(S), "spese": np.zeros(S), "funding": np.zeros(S)}
    lati = np.zeros((2,))

    def segna(j, voce, x, segno):
        cur[voce][j] += x
        lati[0 if segno > 0 else 1] += x if voce == "lordo" else -x
        if dettaglio and not (ver == "C" and j == b):
            o = vive.get(j)
            if o is not None:
                o[voce] += x

    def apri(j, d, segno, valore):
        if dettaglio and not (ver == "C" and j == b):
            vive[j] = dict(giorno=0, moneta=D.nomi[j], lato=int(segno), entrata=d, valore=valore, lordo=0.0, spese=0.0, funding=0.0, stimato=False, uscita="")

    def chiudi_op(j, d, motivo):
        o = vive.pop(j, None)
        if o is not None:
            o["giorno"], o["uscita"] = d, motivo
            ops.append(o)
            uscite[motivo] = uscite.get(motivo, 0) + 1

    def esegui(j, d, nuovo, px, motivo):
        """Porta q[j] a `nuovo` al prezzo px, con le spese; cambio di lato = chiusura + apertura."""
        vecchio = q[j]
        cont["ordini"] += 1
        if vecchio != 0 and np.sign(nuovo) != np.sign(vecchio):
            x = abs(vecchio) * px
            segna(j, "spese", x * costo[j], np.sign(vecchio))
            cont["scambiato"] += x
            chiudi_op(j, d, motivo)
            vecchio = 0.0
        if nuovo != vecchio:
            x = abs(nuovo - vecchio) * px
            if vecchio == 0:
                apri(j, d, np.sign(nuovo), abs(nuovo) * px)
            segna(j, "spese", x * costo[j], np.sign(nuovo if nuovo != 0 else vecchio))
            cont["scambiato"] += x
            if j in vive:
                vive[j]["valore"] = max(vive[j]["valore"], abs(nuovo) * px)
        q[j] = nuovo

    def intero(j, x):
        p = D.passo[j]
        if p <= 0:
            return x
        return math.copysign(math.floor(round(abs(x) / p, 9) + 1e-9) * p, x)

    def voluta(j, d, tq, px, motivo):
        """Applica minimi; le chiusure intere si fanno sempre."""
        tq = round(tq, 9)
        v = q[j]
        if tq == v:
            return
        if tq == 0:
            esegui(j, d, 0.0, px, motivo)
            return
        if v != 0 and np.sign(tq) != np.sign(v):
            esegui(j, d, 0.0, px, motivo)
            v = 0.0
        if abs(tq - v) * px < D.minimo[j] - 1e-9:
            cont["saltati_minimo"] += 1
            return
        esegui(j, d, tq, px, motivo)

    for d in range(dal, al + 1):
        i = d - D.t0
        E0 = eq
        for a in cur.values():
            a[:] = 0.0
        lati_prima = lati.copy()
        vivo, O, C = D.vivo[i], D.O[i], D.C[i]
        # dalla chiusura precedente all'apertura
        for j in np.flatnonzero((q != 0) & vivo):
            segna(j, "lordo", q[j] * (O[j] - m[j]), np.sign(q[j]))
        m = np.where(vivo, O, m)
        px = m.copy()
        for j in np.flatnonzero(attesa & vivo):
            if q[j] != 0:
                esegui(j, d, 0.0, O[j], "uscita rimandata")
            attesa[j] = False
        if lunedi(d) and (d in W or d == fine_lun):
            w = W[d] if d < fine_lun else np.zeros(S)
            attesa[:] = False
            cand = np.flatnonzero((w != 0) | (q != 0))
            if ora:
                for j in cand:
                    D.carica(j)
                D.carica(b)
                h = D.H1[i]
                px = np.where(vivo & np.isfinite(h), h, np.nan)
                for j in np.flatnonzero((q != 0) & vivo & np.isfinite(h)):
                    segna(j, "lordo", q[j] * (h[j] - m[j]), np.sign(q[j]))
                    m[j] = h[j]
            # il valore del conto per le quote è prima delle spese di questa decisione
            E = E0 + cur["lordo"].sum() - cur["spese"].sum()
            motivo = "fine periodo" if d == fine_lun else "ribilancio"
            for j in cand:
                if ver == "C" and j == b:
                    continue
                if not (vivo[j] and np.isfinite(px[j])):
                    if q[j] != 0 and w[j] == 0:
                        attesa[j] = True
                    elif w[j] != 0:
                        cont["saltati_fermo"] += 1
                    continue
                tq = intero(j, w[j] * E / px[j])
                if w[j] != 0 and tq == 0:
                    cont["saltati_passo"] += 1
                voluta(j, d, tq, px[j], motivo)
            if ver == "C":
                p_b = px[b] if np.isfinite(px[b]) else m[b]
                lunghe = sum(q[j] * (px[j] if np.isfinite(px[j]) else m[j]) for j in np.flatnonzero(q > 0) if j != b)
                qb = intero(b, w[b] * E / p_b) if w[b] > 0 else 0.0
                somma = lunghe + qb * p_b
                H = math.floor(round(somma / p_b / 0.001, 9)) * 0.001
                if np.isfinite(px[b]):
                    voluta(b, d, qb - H, px[b], motivo)
            if d == fine_lun:
                for j in np.flatnonzero(q != 0):          # contratto fermo alla fine: ultima chiusura con scambi
                    esegui(j, d, 0.0, m[j], motivo)
                attesa[:] = False
            elif E > 0:
                val = q * np.where(np.isfinite(m), m, 0.0)
                squil.append(val.sum() / E)
        # fino alla chiusura
        dopo = np.flatnonzero((q != 0) & vivo)
        for j in dopo:
            segna(j, "lordo", q[j] * (C[j] - m[j]), np.sign(q[j]))
        m = np.where(vivo, C, m)
        for j in dopo:
            D.carica(j)
            f = q[j] * D.F[i, j]
            if D.stim[i, j]:
                f = abs(q[j]) * C[j] * 0.0005 * 3
                cont["funding_stimato"] += 1
                if j in vive:
                    vive[j]["stimato"] = True
            if f:
                segna(j, "funding", f, np.sign(q[j]))
        # conto ai prezzi peggiori del giorno
        peggio = 0.0
        for j in dopo:
            peggio += q[j] * ((D.L[i, j] if q[j] > 0 else D.H[i, j]) - C[j])
        # moneta sparita: chiusa all'ultima chiusura con scambi
        for j in np.flatnonzero((q != 0) & (D.ultimo == i) & (i < D.T - 1)):
            esegui(j, d, 0.0, C[j], "moneta sparita")
            cont["sparite"] += 1
        lo, sp, fu = (cur[k].sum() for k in ("lordo", "spese", "funding"))
        eq = E0 + lo - sp - fu
        for k, x in (("lordo", lo), ("spese", sp), ("funding", fu), ("netto", lo - sp - fu), ("comprato", lati[0] - lati_prima[0]), ("venduto", lati[1] - lati_prima[1])):
            giorni[k].append(x / E0)
        giorni["peggio"].append((eq + peggio) / E0 - 1)
        if q.any() and eq > 0:
            peso_max = max(peso_max, float(np.max(np.abs(q * np.where(np.isfinite(m), m, 0.0))) / eq))
        if dettaglio and ver == "C" and any(cur[k][b] for k in cur):
            # la copertura va sulle comprate, in proporzione al valore
            dest = [(o, abs(q[j]) * m[j] if q[j] != 0 else o["valore"]) for j, o in vive.items()] + [(o, o["valore"]) for o in ops[-200:] if o["giorno"] == d]
            tot = sum(v for _, v in dest)
            if tot <= 0:
                cont["copertura_senza_operazioni"] = cont.get("copertura_senza_operazioni", 0) + 1
            for o, v in dest:
                for k in cur:
                    o[k] += cur[k][b] * v / tot
        if eq <= 0:
            cont["conto_a_zero"] = d
            break
    idx = pd.Index(range(dal, dal + len(giorni["netto"])), name="giorno")
    out = dict(giorni=pd.DataFrame(giorni, index=idx), cont=cont, finale=eq)
    if dettaglio:
        t = pd.DataFrame(ops)
        t["netto"] = t["lordo"] - t["spese"] - t["funding"]
        vend_oltre = int(((t["lato"] < 0) & (t["netto"] < -t["valore"])).sum())
        out |= dict(ops=t, uscite=uscite, squilibrio=squil, peso_max=peso_max, vendite_oltre_100=vend_oltre)
    return out


def settimane(netto: pd.Series) -> pd.Series:
    i = netto.index.to_numpy()
    lun = ((i + 3) // 7) * 7 - 3
    gr = netto.groupby(lun)
    s = (1 + netto).groupby(lun).prod() - 1
    s = s[gr.size() == 7]
    s.index.name = "settimana"
    return s.rename("netto")


def misure(netto: pd.Series) -> dict:
    s = settimane(netto)
    eq = (1 + netto).cumprod()
    picco = np.maximum(eq.cummax(), 1.0)
    anni = np.array([anno(x) for x in netto.index])
    an_s = np.array([anno(x) for x in s.index])
    sd = s.std()
    return dict(composto=float(eq.iloc[-1] - 1), somma=float(s.sum()), discesa=float((eq / picco - 1).min()), sharpe_s=float(s.mean() / sd * math.sqrt(52)) if sd else 0.0,
                sharpe_g=float(netto.mean() / netto.std() * math.sqrt(365)) if netto.std() else 0.0, settimane=int(len(s)),
                anni={int(a): float((1 + netto[anni == a]).prod() - 1) for a in sorted(set(anni))},
                anni_somma_sett={int(a): float(s[an_s == a].sum()) for a in sorted(set(an_s))})


def riassunto(r: dict) -> dict:
    gi, t, c = r["giorni"], r["ops"], r["cont"]
    out = misure(gi["netto"])
    anni = np.array([anno(x) for x in gi.index])
    anni_o = t["giorno"].map(anno)
    per = {}
    for a in sorted(set(anni)):
        x, o = gi[anni == a], t[anni_o == a]
        fr = o["netto"] / o["valore"]
        per[int(a)] = {k: float(x[k].sum()) for k in ("lordo", "spese", "funding", "netto", "comprato", "venduto")} | dict(
            operazioni=int(len(o)), entrate=int((t["entrata"].map(anno) == a).sum()), durata=float((o["giorno"] - o["entrata"]).mean()),
            vinte=float((o["netto"] > 0).mean()), vincita=float(fr[fr > 0].mean()), perdita=float(fr[fr <= 0].mean()), composto=out["anni"].get(int(a)))
    fr = t["netto"] / t["valore"]
    peggiori = t.assign(fr=fr).nsmallest(5, "netto")[["giorno", "moneta", "lato", "netto", "fr"]].to_dict("records")
    eq = (1 + gi["netto"]).cumprod()
    prima = eq.shift(1).fillna(1.0)
    picco = np.maximum(eq.cummax(), 1.0)
    migliori = gi["netto"].nlargest(5).index
    senza = gi["netto"].copy()
    senza[migliori] = 0.0
    s = settimane(gi["netto"])
    sq = np.array(r["squilibrio"])
    out |= dict(per_anno=per, totali={k: float(gi[k].sum()) for k in ("lordo", "spese", "funding", "netto", "comprato", "venduto")},
                lordo_composto=float((1 + gi["lordo"]).prod() - 1), finale_usdt=float(r["finale"]),
                discesa_prezzi_peggiori=float(((1 + gi["peggio"]) * prima / picco - 1).min()), giorno_peggiore_ai_prezzi_peggiori=float(gi["peggio"].min()),
                senza_5_giorni=float((1 + senza).prod() - 1), composto_senza_settimana_migliore=float((1 + s.drop(s.idxmax())).prod() - 1),
                operazioni=int(len(t)), comprate=int((t["lato"] > 0).sum()), vendute=int((t["lato"] < 0).sum()), durata=float((t["giorno"] - t["entrata"]).mean()),
                vinte=float((t["netto"] > 0).mean()), vincita_media=float(fr[fr > 0].mean()), perdita_media=float(fr[fr <= 0].mean()),
                costo_medio_per_scambio=float(t["spese"].sum() / c["scambiato"]), uscite=r["uscite"], contatori=c,
                squilibrio_medio=float(sq.mean()) if len(sq) else 0.0, squilibrio_max=float(np.abs(sq).max()) if len(sq) else 0.0,
                peso_massimo_una_moneta=r["peso_max"], vendite_perse_oltre_100=r["vendite_oltre_100"], peggiori=peggiori,
                netto_senza_funding_stimato_usdt=float(t.loc[~t["stimato"], "netto"].sum()), netto_operazioni_usdt=float(t["netto"].sum()))
    return out


def prepara(D: Dati, lun: list, filtro: bool = True) -> None:
    for d in lun:
        AMMESSE[(id(D), d, filtro)] = ammesse(D, d, filtro)


def salva(nome: str, x, tipo: str | None = None, chiuso: bool = False, indice: bool = True) -> None:
    if tipo and not chiuso:
        vault.controlla_serie(x, tipo)
    x.to_csv(RIS / nome, index=indice)


def esame(serie: dict) -> dict:
    nomi = {f"375{k}": v for k, v in serie.items()}
    e = asticella.esame(nomi, list(nomi), base=({}, []))["candidate"]
    return {k: e[f"375{k}"]["in_vigore"] for k in serie}


def calcola(dal: date = date(2021, 1, 1), al: date = date(2024, 12, 31), chiuso: bool = False) -> dict:
    RIS.mkdir(exist_ok=True)
    D = Dati(le.giornaliere())
    a, z = g(dal), g(al)
    lun = [d for d in range(a, z + 1) if lunedi(d)][:-1]      # l'ultimo lunedì chiude soltanto
    prepara(D, lun)
    prepara(D, lun, False)
    gr = gruppi(D, lun)
    # prova contro lo sguardo nel futuro: dati dopo la domenica cancellati, stessa classifica
    for d in lun[::13]:
        i = d - D.t0
        tieni = (D.C[i:].copy(), D.V[i:].copy(), D.vivo[i:].copy(), D.cum[i + 1:].copy())
        D.C[i:], D.V[i:], D.vivo[i:], D.cum[i + 1:] = np.nan, np.nan, False, 0
        c, v = ammesse(D, d)
        D.C[i:], D.V[i:], D.vivo[i:], D.cum[i + 1:] = tieni
        assert np.array_equal(c, AMMESSE[(id(D), d, True)][0]) and np.array_equal(v, AMMESSE[(id(D), d, True)][1])
    conteggi = {int(y): [int(min(x)), float(np.median(x)), int(max(x))] for y in sorted({anno(d) for d in lun}) for x in [[gr[d][2] for d in lun if anno(d) == y]]}
    tolte = [len(AMMESSE[(id(D), d, False)][0]) - len(AMMESSE[(id(D), d, True)][0]) for d in lun]
    out = dict(conteggi=conteggi, lunedi=len(lun), per_lato_min=int(min(len(gr[d][0]) for d in lun)), tolte_dal_filtro=[int(min(tolte)), float(np.mean(tolte)), int(max(tolte))], versioni={})
    serie, serie10 = {}, {}
    for v in VERSIONI:
        W = pesi(D, lun, gr, v)
        r = simula(D, W, v, a, z, dettaglio=True)
        gi, ops = r["giorni"], r["ops"]
        s = settimane(gi["netto"])
        salva(f"giorni_{v}.csv", gi, "giorni", chiuso)
        salva(f"settimane_{v}.csv", s, "settimane", chiuso)
        cols = ["giorno"] + [c for c in ops.columns if c != "giorno"]
        salva(f"operazioni_{v}.csv.gz", ops[cols], None, chiuso, False)
        serie[v] = s
        x = riassunto(r)
        r10 = simula(D, W, v, a, z, conto=10_000.0, dettaglio=True)
        serie10[v] = settimane(r10["giorni"]["netto"])
        y = riassunto(r10)
        x["conto_10000"] = {k: y[k] for k in ("composto", "somma", "discesa", "sharpe_s", "anni", "anni_somma_sett", "contatori", "operazioni", "finale_usdt", "totali")}
        x["controlli"] = {}
        for nome, kw in (("ritardo", dict(ora=True)), ("severo", dict(severo=True))):
            mm = misure(simula(D, W, v, a, z, **kw)["giorni"]["netto"])
            x["controlli"][nome] = {k: mm[k] for k in ("composto", "somma", "sharpe_s", "discesa", "anni")}
        out["versioni"][v] = x
    for v, e in esame(serie).items():
        out["versioni"][v]["esame"] = e
    for v, e in esame(serie10).items():
        out["versioni"][v]["conto_10000"]["esame"] = e
    # monete appena quotate: A senza il filtro dei 180 giorni (controllo)
    r = simula(D, pesi(D, lun, gruppi(D, lun, False), "A"), "A", a, z, dettaglio=True)
    y = riassunto(r)
    out["A_senza_filtro180"] = {k: y[k] for k in ("composto", "somma", "sharpe_s", "discesa", "anni", "totali", "operazioni", "vendute")} | dict(
        venduto_per_anno={k: p["venduto"] for k, p in y["per_anno"].items()})
    # controllo a caso
    for v in VERSIONI:
        rng = np.random.default_rng(SEME)
        casi = []
        for n in range(ESTRAZIONI):
            gi = simula(D, pesi(D, lun, gruppi(D, lun, rng=rng), v), v, a, z)["giorni"]
            mm = misure(gi["netto"])
            casi.append(dict(estrazione=n, composto=mm["composto"], sharpe_s=mm["sharpe_s"], lordo=float((1 + gi["lordo"]).prod() - 1), spese=float(gi["spese"].sum())))
        casi = pd.DataFrame(casi)
        salva(f"caso_{v}.csv", casi, indice=False)
        x = out["versioni"][v]
        x["caso"] = {f"sopra_{k}": int((casi[k] >= x[j]).sum()) for k, j in (("composto", "composto"), ("sharpe_s", "sharpe_s"), ("lordo", "lordo_composto"))} | {
            f"mediana_{k}": float(casi[k].median()) for k in ("composto", "sharpe_s", "lordo", "spese")}
    out["dati_mancanti"] = sorted(D.mancanti)
    return out


def pronti() -> dict:
    """2018-2020 a pronti: informa, non blocca."""
    P = Dati(_pronti_pannello(), pronti=True)
    z = g(date(2020, 12, 31))
    tutti = [d for d in range(P.t0 + 30, g(date(2020, 12, 28)) + 1) if lunedi(d)]
    prepara(P, tutti)
    primo = next(d for d in tutti if len(AMMESSE[(id(P), d, True)][0]) >= 20)
    lun = [d for d in tutti if d >= primo][:-1]
    gr = gruppi(P, lun)
    out = dict(primo_lunedi=str(date.fromordinal(date(1970, 1, 1).toordinal() + primo)), lunedi_in_contanti=int(sum(not len(gr[d][0]) for d in lun)), versioni={})
    for v in VERSIONI:
        W = pesi(P, lun, gr, v)
        x = {}
        for conto in (1000.0, 10_000.0):
            r = simula(P, W, v, primo, z, conto=conto, dettaglio=True)
            mm = misure(r["giorni"]["netto"])
            x[str(int(conto))] = {k: mm[k] for k in ("composto", "somma", "sharpe_s", "discesa", "anni")} | dict(
                spese=float(r["giorni"]["spese"].sum()), operazioni=int(len(r["ops"])), contatori=r["cont"],
                venduto=float(r["giorni"]["venduto"].sum()), comprato=float(r["giorni"]["comprato"].sum()))
            if conto == 1000.0:
                salva(f"pronti_1820_{v}.csv", r["giorni"][["netto"]], "giorni")
        out["versioni"][v] = x
    return out


def _pronti_pannello() -> dict:
    p = le.pronti_2018_2020()
    O, C = p["open"], p["close"]
    return p | {"high": np.fmax(O, C), "low": np.fmin(O, C)}


def main() -> None:
    m = calcola()
    m["pronti_2018_2020"] = pronti()
    (RIS / "misure.json").write_text(json.dumps(m, indent=1, ensure_ascii=False, default=float))
    base = dict(universo=100, giorni_minimi=180, finestra=364, quota_lato=0.5, conto=1000)
    for v, extra in (("A", dict(gruppi=1, lato_venduto="quinto lontano")), ("B", dict(gruppi=4, lato_venduto="quinto lontano")), ("C", dict(gruppi=1, lato_venduto="Bitcoin"))):
        x = m["versioni"][v]
        registra(ID, v, base | extra, "settimane", x["operazioni"],
                 {k: x[k] for k in ("composto", "somma", "discesa", "sharpe_s", "anni", "totali")} | dict(esame=x["esame"], composto_10000=x["conto_10000"]["composto"], esame_10000=x["conto_10000"]["esame"]),
                 str(x["esame"].get("esito")), "versione dichiarata" + (" (principale)" if v == "A" else ""), seme=SEME)
    y = m["A_senza_filtro180"]
    registra(ID, "A_senza_filtro180", base | dict(giorni_minimi=30, gruppi=1), "settimane", y["operazioni"],
             {k: y[k] for k in ("composto", "somma", "venduto_per_anno")}, "controllo", "controllo sul lato venduto (punto 7), non è una versione", seme=SEME)
    print("conteggi", m["conteggi"], "per lato min", m["per_lato_min"], "mancanti", len(m["dati_mancanti"]))
    for v in VERSIONI:
        x = m["versioni"][v]
        print(v, "composto %.3f somma %.3f dd %.3f sh %.2f ops %d" % (x["composto"], x["somma"], x["discesa"], x["sharpe_s"], x["operazioni"]), "anni", {k: round(q, 3) for k, q in x["anni_somma_sett"].items()})
        print(v, "esame", x["esame"], "| 10k", round(x["conto_10000"]["composto"], 3), x["conto_10000"]["esame"])


if __name__ == "__main__":
    main()
