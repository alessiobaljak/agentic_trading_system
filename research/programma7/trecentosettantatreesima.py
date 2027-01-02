"""Prova 373: le rimaste indietro dopo una giornata di salita larga, contro il Bitcoin. Regole: TRECENTOSETTANTATREESIMA.md.

Uso: python3 -m research.programma7.trecentosettantatreesima [A B C]   (periodo chiuso: lettori.apri(373) e date nuove)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori as le, vault
from research.src.prove import registra

FUORI = Path(__file__).resolve().parent / "risultati_trecentosettantatreesima"
FILTRI = json.loads((vault.RADICE / "research/src/minimi_binance.json").read_text())["filtri"]
INIZIO, FINE, SEME, ESTRAZIONI = "2021-01-01", "2024-12-31", 373, 200
VERSIONI = {"A": dict(meno_scambiate=False, giorni=1, peso=1 / 20), "B": dict(meno_scambiate=True, giorni=1, peso=1 / 20),
            "C": dict(meno_scambiate=False, giorni=3, peso=1 / 60)}


def giorno(s: str) -> int:
    return (pd.Timestamp(s) - pd.Timestamp("1970-01-01")).days


def data(g: int) -> pd.Timestamp:
    return pd.Timestamp("1970-01-01") + pd.Timedelta(days=int(g))


def anno(g: int) -> int:
    return data(g).year


class Dati:
    """Matrici giorni x monete. `px` = prezzo degli ordini di entrata, `px_u` = di uscita, `fu` = funding in USDT per unità."""

    def __init__(self, p: dict):
        self.nomi, self.t0 = list(p["simboli"]), int(p["t0"])
        o, c, v = p["open"], p["close"], p["quote_volume"]
        self.T, self.N = c.shape
        self.vivo = np.isfinite(c) & (v > 0)
        self.c, self.v = c, v
        self.mark = pd.DataFrame(np.where(self.vivo, c, np.nan)).ffill().to_numpy()
        self.px = self.px_u = np.where(self.vivo, o, np.nan)
        self.lo = np.where(self.vivo, p.get("low", c), self.mark)
        self.hi = np.where(self.vivo, p.get("high", c), self.mark)
        self.ultimo = np.array([np.flatnonzero(x)[-1] if x.any() else -1 for x in self.vivo.T])
        self.fu = np.zeros_like(c)
        self.stimato = p.get("funding_stimato", np.zeros(c.shape, bool))
        self.btc = self.nomi.index("BTCUSDT")
        base = [n.split("_prima_del_")[0] for n in self.nomi]
        self.passo = [FILTRI.get(b, {}).get("passo", 0.0) for b in base]
        self.minimo = [FILTRI.get(b, {}).get("valore_minimo", 5.0) for b in base]
        self.scarto = [0.0001 if b in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002 for b in base]


def segnali(d: Dati) -> list:
    """Per ogni indice d'entrata i (segnale del giorno i-1, universo fino a i-2): (largo, rendimenti A, rendimenti B, monete nell'universo)."""
    ordine = sorted(range(d.N), key=lambda j: d.nomi[j])
    out = [None] * d.T
    for i in range(32, d.T):
        w = slice(i - 31, i - 1)
        ok = d.vivo[w].all(0)
        med = {j: round(float(np.median(d.v[w, j])), 12) for j in ordine if ok[j]}
        uni = sorted(med, key=lambda j: (-med[j], d.nomi[j]))[:100]
        r = {j: round(float(d.c[i - 1, j] / d.c[i - 2, j] - 1), 12) for j in uni if d.vivo[i - 1, j] and d.vivo[i - 2, j]}
        if not r:
            continue
        x = np.array(list(r.values()))
        largo = round(float((x > 0).mean()), 12) >= 0.85 and round(float(np.median(x)), 12) >= 0.03
        meno = set(uni[-50:])
        out[i] = (largo, r, {j: r[j] for j in r if j in meno}, len(uni))
    return out


def dieci(d: Dati, r: dict) -> list:
    return sorted(r, key=lambda j: (r[j], d.nomi[j]))[:10]


def in_giu(q: float, passo: float) -> float:
    return round(math.floor(q / passo + 1e-9) * passo, 9) if passo else round(q, 9)          # griglia a 9 decimali anche senza passo


def simula(d: Dati, sig: list, ver: dict, i0: int, i1: int, costo=None, scegli=None) -> dict:
    """Conto composto da 1.000 USDT. `scegli(i, pool, esclusi)` sostituisce la classifica (controllo a caso)."""
    com = (lambda j: 0.0005 + d.scarto[j]) if costo is None else (lambda j: costo)
    b, cassa, h, lotti, op, chiuse = d.btc, 1000.0, 0.0, {}, {}, []
    righe, aperte = [], {}
    cont = dict.fromkeys(("saltati_prezzo", "saltati_minimo", "saltati_copertura", "ritocchi_saltati", "tagli_100", "lotti_aperti",
                          "uscite_sotto_minimo", "giorni_funding_stimato", "copertura_saltata"), 0)
    prima = 1000.0

    def quote(prezzi):                                    # quota di ogni operazione aperta, per ripartire la copertura
        val = {j: sum(l[0] for l in lotti[j]) * prezzi[j] for j in lotti}
        t = sum(val.values())
        return {j: x / t for j, x in val.items()} if t > 0 else {}

    def riparti(voce, importo, pesi):
        for j, w in pesi.items():
            op[j][voce] += importo * w

    def chiudi(j, tipo_, ig):
        o = op.pop(j)
        chiuse.append(dict(uscita=ig, moneta=d.nomi[j], entrata=o["inizio"], tipo=tipo_, valore=o["valore"], lordo=o["lordo"], spese=o["spese"],
                           funding=o["funding"], netto=o["lordo"] - o["spese"] - o["funding"]))

    for i in range(i0, i1 + 1):
        g = d.t0 + i
        prec = d.mark[i - 1]
        px = np.where(np.isfinite(d.px[i]), d.px[i], np.where(np.isfinite(d.px_u[i]), d.px_u[i], prec))
        q = {j: sum(l[0] for l in v) for j, v in lotti.items()}
        lg = sum(q[j] * (px[j] - prec[j]) for j in q)
        hg = -h * (px[b] - prec[b]) if h else 0.0
        if h:
            riparti("lordo", hg, quote(px))
        v0 = cassa + sum(q[j] * px[j] for j in q) - h * px[b]
        escono, tipo = {}, {}
        for j in list(lotti):
            morta = d.ultimo[j] < i and i < d.T - 1
            quali = [l for l in lotti[j] if l[1] <= i or morta]
            if not quali:
                continue
            if morta:
                tipo[j] = "sparita"
            elif not np.isfinite(d.px_u[i, j]):
                continue
            else:
                tipo[j] = "tempo"
            escono[j] = (sum(l[0] for l in quali), [l for l in lotti[j] if l not in quali])
        nuovi, s = {}, sig[i]
        if s is not None and s[0]:
            pool = s[2] if ver["meno_scambiate"] else s[1]
            esclusi = set(lotti) if ver["giorni"] == 1 else set()
            scelte = [j for j in dieci(d, pool) if j not in esclusi] if scegli is None else scegli(i, pool, esclusi)
            for j in scelte:
                if not np.isfinite(d.px[i, j]):
                    cont["saltati_prezzo"] += 1
                    continue
                n = in_giu(v0 * ver["peso"] / d.px[i, j], d.passo[j])
                if n > 0:
                    nuovi[j] = n
                else:
                    cont["saltati_minimo"] += 1
        resta = sum((q[j] - escono.get(j, (0,))[0]) * px[j] for j in q)
        voluto = sum(n * px[j] for j, n in nuovi.items())
        if nuovi and resta + voluto > v0 / 2 * (1 + 1e-9):
            k = max(0.0, v0 / 2 - resta) / voluto
            cont["tagli_100"] += 1
            nuovi = {j: m for j, n in nuovi.items() if (m := in_giu(n * k, d.passo[j])) > 0}
        ordini = {}                                        # ordine netto sulla moneta (senza la copertura)
        for j in sorted(set(escono) | set(nuovi)):
            via, n = escono.get(j, (0.0, None))[0], nuovi.get(j, 0.0)
            dq = round(n - via, 9)
            piccolo = dq != 0 and abs(dq) * px[j] < d.minimo[j]
            if piccolo and n and not via:
                cont["saltati_minimo"] += 1
                del nuovi[j]
                continue
            if piccolo and n and via:
                cont["ritocchi_saltati"] += 1
                nuovi[j], dq = via, 0.0
            elif piccolo and (q.get(j, 0) - via) > 1e-9:
                cont["uscite_sotto_minimo"] += 1
            ordini[j] = dq
        dh = 0.0
        if escono or nuovi:
            def bersaglio():
                return in_giu(sum(round(q.get(j, 0) + ordini.get(j, 0), 9) * px[j] for j in set(q) | set(ordini)) / px[b], 0.001)   # residui sotto 1e-9 = zero
            t = bersaglio()
            if nuovi and not h and t * px[b] < d.minimo[b]:          # punto 28: nemmeno un passo di Bitcoin
                cont["saltati_copertura"] += len(nuovi)
                for j in list(nuovi):
                    if j in escono:
                        ordini[j] = -escono[j][0]
                    else:
                        ordini.pop(j, None)
                nuovi = {}
                t = bersaglio()
            dh = round(t - h, 9)
            netto_b = ordini.get(b, 0.0) - dh
            finale = q.get(b, 0) + ordini.get(b, 0.0) - (h + dh)
            if dh and not ordini.get(b) and abs(netto_b) * px[b] < d.minimo[b] and abs(finale) > 1e-9 and t > 0:
                cont["copertura_saltata"] += 1
                dh = 0.0
        dl_b = ordini.get(b, 0.0)
        c_b = abs(dl_b - dh) * px[b] * com(b)
        c_h = c_b * abs(dh) / (abs(dh) + abs(dl_b)) if dh else 0.0
        lc = (c_b - c_h) if dl_b else 0.0
        for j in nuovi:
            if j not in op:
                op[j] = dict(inizio=g, lordo=0.0, spese=0.0, funding=0.0, valore=0.0)
        for j, dq in ordini.items():
            cj = (c_b - c_h) if j == b else abs(dq) * px[j] * com(j)
            if j != b:
                lc += cj
            op[j]["spese"] += cj
            op[j]["valore"] += nuovi.get(j, 0.0) * px[j]
            cassa -= dq * px[j]
        cassa += dh * px[b] - lc - c_h
        cont["lotti_aperti"] += len(nuovi)
        for j in set(escono) | set(nuovi):
            l = escono[j][1] if j in escono else lotti.get(j, [])
            if j in nuovi:
                l = l + [[nuovi[j], i + ver["giorni"]]]
            if l:
                lotti[j] = l
            else:
                lotti.pop(j, None)
        if c_h:
            peso = {j: abs(x) * px[j] for j, x in ordini.items() if j in op}
            tot = sum(peso.values())
            riparti("spese", c_h, {j: x / tot for j, x in peso.items()} if tot else quote(px))
        h = round(h + dh, 9)
        if nuovi:
            aperte[i] = list(nuovi)
        for j in q:
            op[j]["lordo"] += q[j] * (px[j] - prec[j])
        for j in list(op):
            if j not in lotti:
                chiudi(j, tipo.get(j, "tempo"), g)
        q = {j: sum(l[0] for l in v) for j, v in lotti.items()}
        mk = d.mark[i]
        lg_d = sum(q[j] * (mk[j] - px[j]) for j in q)
        for j in q:
            op[j]["lordo"] += q[j] * (mk[j] - px[j])
        hg_d = -h * (mk[b] - px[b]) if h else 0.0
        if h:
            riparti("lordo", hg_d, quote(mk))
        lf = sum(q[j] * d.fu[i, j] for j in q)
        hf = -h * d.fu[i, b]
        for j in q:
            op[j]["funding"] += q[j] * d.fu[i, j]
            cont["giorni_funding_stimato"] += bool(d.stimato[i, j])
        if h:
            riparti("funding", hf, quote(mk))
        cassa -= lf + hf
        cl = ch = 0.0
        if i == i1:                                        # ultimo giorno: si chiude tutto all'ultima chiusura
            cl = sum(q[j] * mk[j] * com(j) for j in q if j != b)
            tot_b = abs(q.get(b, 0) - h) * mk[b] * com(b)
            ch = tot_b * h / (h + q.get(b, 0)) if h else 0.0
            cl += tot_b - ch
            if ch:
                riparti("spese", ch, quote(mk))
            for j in q:
                op[j]["spese"] += (tot_b - ch) if j == b else q[j] * mk[j] * com(j)
                cassa += q[j] * mk[j]
            if h:
                cassa -= h * mk[b]
            cassa -= cl + ch
            for j in list(op):
                chiudi(j, "fine dati", g)
            lotti, q, h = {}, {}, 0.0
        hv = h * mk[b] if h else 0.0
        lungo = sum(q[j] * mk[j] for j in q)
        eq = cassa + lungo - hv
        peggio = cassa + sum(q[j] * d.lo[i, j] for j in q) - (h * d.hi[i, b] if h else 0.0)
        righe.append((g, eq / prima - 1, (lg + lg_d) / prima, (hg + hg_d) / prima, (lc + cl) / prima, (c_h + ch) / prima, lf / prima, hf / prima,
                      eq, peggio, (lungo - hv) / eq if eq > 0 else 0.0, len(q), max((q[j] * mk[j] for j in q), default=0) / eq))
        prima = eq
        assert h >= 0 and (lotti or not h), (g, h)                     # mai Bitcoin comprato dalla copertura, né copertura senza monete
        if eq <= 0:
            cont["conto_a_zero"] = g
            break
    gg = pd.DataFrame(righe, columns=["giorno", "netto", "lordo_lungo", "lordo_copertura", "spese_lungo", "spese_copertura", "funding_lungo",
                                      "funding_copertura", "conto", "peggiore", "scoperto", "monete", "peso_max"]).set_index("giorno")
    return dict(giorni=gg, operazioni=pd.DataFrame(chiuse), conti=cont, aperte=aperte)


def settimane(gg: pd.DataFrame, da: int, a: int) -> pd.Series:
    x = gg["netto"].reindex(range(da, a + 1), fill_value=0.0)
    return (1 + x).groupby((x.index - da) // 7 * 7 + da).prod() - 1


def misure(gg: pd.DataFrame, sett: pd.Series) -> dict:
    conto = np.r_[1000.0, gg["conto"].to_numpy()]
    picco = np.maximum.accumulate(conto)
    return dict(composto=float(conto[-1] / 1000 - 1), somma_settimane=float(sett.sum()), discesa=float((conto / picco - 1).min()),
                discesa_prezzi_peggiori=float((gg["peggiore"].to_numpy() / picco[:-1] - 1).min()),
                sharpe_52=float(sett.mean() / sett.std() * math.sqrt(52)), sharpe_365=float(gg["netto"].mean() / gg["netto"].std() * math.sqrt(365)))


def per_anno(gg: pd.DataFrame, ops: pd.DataFrame) -> dict:
    out = {}
    a = np.array([anno(g) for g in gg.index])
    ao = np.array([anno(g) for g in ops["uscita"]])
    for y in sorted(set(a)) + ["tutto"]:
        x, o = (gg, ops) if y == "tutto" else (gg[a == y], ops[ao == y])
        r = o["netto"] / o["valore"]
        voci = {k: float(x[f"{k}_lungo"].sum() + x[f"{k}_copertura"].sum()) for k in ("lordo", "spese", "funding")}
        lati = {f"{k}_{l}": float(x[f"{k}_{l}"].sum()) for k in ("lordo", "spese", "funding") for l in ("lungo", "copertura")}
        out[str(y)] = dict(composto=float((1 + x["netto"]).prod() - 1), somma=float(x["netto"].sum()), **voci, **lati, operazioni=len(o),
                           durata=float((o["uscita"] - o["entrata"]).mean()), vinte=float((r > 0).mean()), vincita=float(r[r > 0].mean()),
                           perdita=float(r[r <= 0].mean()), costo_medio=float((o["spese"] / o["valore"]).mean()), uscite=o["tipo"].value_counts().to_dict(),
                           peggiori=[[m, str(data(u))[:10], round(float(v), 4)] for m, u, v in zip(*(o.assign(r=r).nsmallest(5, "r")[k] for k in ("moneta", "uscita", "r")))])
    return out


def lunedi(d: Dati, i0: int, i1: int) -> tuple:
    da = d.t0 + i0
    lun = da + (-(da + 3)) % 7
    return lun, lun + (d.t0 + i1 - lun + 1) // 7 * 7 - 1


def a_caso(d, sig, ver, i0, i1, vera) -> np.ndarray:
    rng = np.random.default_rng(SEME)
    quante = {i: len(v) for i, v in vera["aperte"].items()}
    lun, fine_s = lunedi(d, i0, i1)

    def scegli(i, pool, esclusi):
        c = sorted((j for j in pool if j not in esclusi), key=lambda j: d.nomi[j])
        n = min(quante.get(i, 0), len(c))
        return [int(j) for j in rng.choice(c, n, replace=False)] if n else []

    ris = []
    for _ in range(ESTRAZIONI):
        s = simula(d, sig, ver, i0, i1, scegli=scegli)
        m = misure(s["giorni"], settimane(s["giorni"], lun, fine_s))
        ris.append((m["composto"], m["sharpe_52"]))
    return np.array(ris)


def prezzi_ore(d: Dati, monete: list):
    """Riempie `d.fu` (regolamenti dopo le 00:00 fino alle 00:00 dopo, in USDT per unità) e rende i prezzi delle 01:00."""
    p1, pu = np.full((d.T, d.N), np.nan), np.full((d.T, d.N), np.nan)
    mancano = []
    for j in monete:
        o = le.ore(d.nomi[j])
        idx = o.index.to_numpy() - d.t0 * 24
        dentro = (idx >= 0) & (idx < d.T * 24)
        ap, ch = np.full(d.T * 24, np.nan), np.full(d.T * 24, np.nan)
        ap[idx[dentro]], ch[idx[dentro]] = o["open"].to_numpy()[dentro], o["close"].to_numpy()[dentro]
        gi = ap.reshape(d.T, 24)
        p1[:, j] = np.where(d.vivo[:, j], gi[:, 1], np.nan)
        dopo = pd.DataFrame(gi[:, 1:]).bfill(axis=1).to_numpy()[:, 0]
        pu[:, j] = np.where(d.vivo[:, j], dopo, np.nan)
        try:
            f = le.funding(d.nomi[j])
        except le.DatoMancante:
            mancano.append(d.nomi[j])
            continue
        minuto = (f["ts"].to_numpy() + 30_000) // 60_000
        ora = minuto // 60 - d.t0 * 24
        k = (minuto - 1) // 1440 - d.t0
        ult = pd.Series(ch).ffill().to_numpy()
        prezzo = np.where((ora >= 0) & (ora < d.T * 24), ap[np.clip(ora, 0, d.T * 24 - 1)], np.nan)
        prezzo = np.where(np.isfinite(prezzo), prezzo, ult[np.clip(ora - 1, 0, d.T * 24 - 1)])
        ok = (k >= 0) & (k < d.T) & np.isfinite(prezzo)
        np.add.at(d.fu[:, j], k[ok], (f["tasso"].to_numpy() * prezzo)[ok])
    return p1, pu, mancano


def prima_del_2021(nomi: list) -> dict:
    d = Dati(le.pronti_2018_2020())
    sig = segnali(d)
    primo = next(i for i in range(32, d.T) if sig[i] is not None and sig[i][3] >= 20 and (d.t0 + i + 3) % 7 == 0)
    ultimo = giorno("2020-12-27") - d.t0
    out = {}
    for n in nomi:
        s = simula(d, sig, VERSIONI[n], primo, ultimo, costo=0.0015)
        gg = s["giorni"]
        vault.controlla_serie(gg)
        gg.to_csv(FUORI / f"anni1820_{n}.csv")
        sett = settimane(gg, d.t0 + primo, d.t0 + ultimo)
        out[n] = dict(dal=str(data(d.t0 + primo))[:10], **misure(gg, sett), anni=per_anno(gg, s["operazioni"]), conti=s["conti"],
                      casi={str(y): sum(1 for i in range(primo, ultimo + 1) if sig[i] and sig[i][0] and anno(d.t0 + i) == y) for y in (2018, 2019, 2020)})
    return out


def main(nomi: list, inizio: str = INIZIO, fine: str = FINE):
    FUORI.mkdir(exist_ok=True)
    d = Dati(le.giornaliere())
    sig = segnali(d)
    i0, i1 = giorno(inizio) - d.t0, min(giorno(fine) - d.t0, d.T - 1)
    larghi = [i for i in range(i0, i1 + 1) if sig[i] and sig[i][0]]
    casi = pd.Series([anno(d.t0 + i) for i in larghi]).value_counts().sort_index().to_dict()
    monete = sorted({j for i in larghi for j in sig[i][1]} | {d.btc})
    p1, pu, mancano = prezzi_ore(d, monete)
    lun, fine_s = lunedi(d, i0, i1)
    ris, serie = {}, {}
    for n in nomi:
        ver = VERSIONI[n]
        s = simula(d, sig, ver, i0, i1)
        gg, ops = s["giorni"], s["operazioni"]
        sett = settimane(gg, lun, fine_s)
        if le._aperta is None:
            vault.controlla_serie(gg)
            vault.controlla_serie(sett, "settimane")
        gg.to_csv(FUORI / f"giorni_{n}.csv")
        sett.rename_axis("settimana").rename("netto").to_csv(FUORI / f"settimane_{n}.csv")
        ops.set_index("uscita").rename_axis("giorno").to_csv(FUORI / f"operazioni_{n}.csv")
        assert abs(ops["netto"].sum() - (gg["conto"].iloc[-1] - 1000)) < 1e-6, "le operazioni non quadrano con il conto"
        serie[n] = sett
        px, px_u = d.px, d.px_u
        d.px, d.px_u = p1, pu
        rit = simula(d, sig, ver, i0, i1)
        d.px, d.px_u = px, px_u
        con = gg["monete"] > 0
        ris[n] = dict(**misure(gg, sett), settimane=len(sett), anni=per_anno(gg, ops), conti=s["conti"],
                      scoperto_medio=float(gg.loc[con, "scoperto"].mean()), scoperto_max=float(gg["scoperto"].abs().max()),
                      monete_medie=float(gg.loc[con, "monete"].mean()), peso_max=float(gg["peso_max"].max()),
                      fuori_esame=gg["netto"][(gg.index < lun) | (gg.index > fine_s)].to_dict(),
                      senza_5_giorni=float((1 + gg["netto"].where(~gg.index.isin(gg["netto"].nlargest(5).index), 0)).prod() - 1),
                      senza_migliore_settimana=float((1 + sett.drop(sett.idxmax())).prod() - 1),
                      ritardo=dict(**misure(rit["giorni"], settimane(rit["giorni"], lun, fine_s)),
                                   anni={k: v["composto"] for k, v in per_anno(rit["giorni"], rit["operazioni"]).items()}))
        caso = a_caso(d, sig, ver, i0, i1, s)
        pd.DataFrame(caso, columns=["composto", "sharpe_52"]).to_csv(FUORI / f"caso_{n}.csv", index_label="estrazione")
        ris[n]["caso"] = dict(mediana_composto=float(np.median(caso[:, 0])), mediana_sharpe=float(np.median(caso[:, 1])),
                              vero_sopra_composto=float((ris[n]["composto"] > caso[:, 0]).mean()), vero_sopra_sharpe=float((ris[n]["sharpe_52"] > caso[:, 1]).mean()))
        (FUORI / f"versione_{n}.json").write_text(json.dumps(ris[n], indent=1, default=str))
        print(n, "fatta", flush=True)
    doppie = serie if len(serie) > 1 else {**serie, nomi[0] + "bis": serie[nomi[0]]}
    es = asticella.esame(doppie, list(doppie), base=({}, []))["candidate"]
    esame = {n: es[n]["in_vigore"] for n in nomi}
    for n in nomi:
        e, r = esame[n], ris[n]
        mis = {k: round(r[k], 4) for k in ("composto", "somma_settimane", "discesa", "sharpe_52", "sharpe_365")}
        mis |= dict(t=round(e["t"], 3), probabilita=round(e["probabilita"], 3), per_anno={k: round(v, 4) for k, v in e["per_anno"].items()})
        registra("373", n, dict(VERSIONI[n], dal=inizio, al=fine, largo=0.85, mediana=0.03, quante=10), "giorni", r["anni"]["tutto"]["operazioni"], mis,
                 e["esito"], "calcolo 2021-2024 dopo la correzione del residuo nella copertura (le righe prima hanno il difetto)", seme=SEME)
        print(n, e["esito"], mis, "a caso", {k: round(v, 3) for k, v in r["caso"].items()})
    tutto = dict(casi=casi, monete=len(monete), senza_funding=mancano, versioni=ris, esame=esame)
    (FUORI / "risultati.json").write_text(json.dumps(tutto, indent=1, default=str))
    print("casi", casi, "senza funding", mancano)
    (FUORI / "prima_del_2021.json").write_text(json.dumps(prima_del_2021(nomi), indent=1, default=str))
    print("fatto 2018-2020")


if __name__ == "__main__":
    scelte_ = sys.argv[1:] or list(VERSIONI)
    try:
        main(scelte_)
    except Exception as e:  # noqa: BLE001
        for n_ in scelte_:
            registra("373", n_, dict(VERSIONI[n_]), "giorni", 0, {}, "interrotta da errore", repr(e)[:300], seme=SEME)
        raise
