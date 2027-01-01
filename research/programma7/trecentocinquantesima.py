"""Prova 350: chi è in guadagno contro chi è in perdita, fra le monete (regole in TRECENTOCINQUANTESIMA.md, con «Chiuso prima del calcolo»).

    python3 -m research.programma7.trecentocinquantesima            (2021-2024: versioni, esame, controlli, 2018-2020, registro)
"""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori, prove, vault

CARTELLA = Path(__file__).with_name("risultati_trecentocinquantesima")
FUORI = set("usdt usdc busd dai pax gusd husd sai usdk paxg xaut wbtc weth renbtc hbtc".split())
TIENI = {"matic_eth", "pol_eth", "lrc_eth", "shib_eth"}
BTC, ETH = "BTCUSDT", "ETHUSDT"
SEME = 350


def giorno(data: str) -> int:
    return (pd.Timestamp(data) - pd.Timestamp("1970-01-01")).days


def data(g: int) -> str:
    return str((pd.Timestamp("1970-01-01") + pd.Timedelta(days=int(g))).date())


def anno(g):
    return (pd.Timestamp("1970-01-01") + pd.Timedelta(days=int(g))).year


# ---------------------------------------------------------------- dati
class Dati:
    """Pannello giornaliero, serie di Coin Metrics e, per i contratti, ore e funding. ``pronti``: le coppie a pronti 2018-2020."""

    def __init__(self, pronti: bool = False):
        p = lettori.pronti_2018_2020() if pronti else lettori.giornaliere()
        self.pronti = pronti
        self.sim = list(p["simboli"])
        self.col = {s: j for j, s in enumerate(self.sim)}
        self.t0 = int(p["t0"])
        self.O, self.C, self.V = (np.asarray(p[k], float) for k in ("open", "close", "quote_volume"))
        self.H, self.L = (None, None) if pronti else (np.asarray(p["high"], float), np.asarray(p["low"], float))
        self.stimato = None if pronti else np.asarray(p["funding_stimato"], bool)
        self.T = len(self.C)
        vivo = np.isfinite(self.C) & (self.V > 0)
        self.vivo = vivo
        v = pd.DataFrame(np.where(vivo, self.V, np.nan))
        self.mediana = v.rolling(30, min_periods=30).median().shift(1).to_numpy()
        self.n183 = pd.DataFrame(vivo.astype(float)).rolling(183).sum().shift(1).to_numpy()
        self.ultimo_vivo = np.array([np.flatnonzero(vivo[:, j])[-1] if vivo[:, j].any() else -1 for j in range(vivo.shape[1])])
        # ultima chiusura con scambi, per valutare chi è fermo
        self.Cv = pd.DataFrame(np.where(vivo, self.C, np.nan)).ffill().to_numpy()
        self.serie, self.nome_serie = {}, {}
        for n in lettori.contratti_coinmetrics("valore_al_costo"):
            if n in FUORI or (n.endswith(("_eth", "_trx")) and n not in TIENI):
                continue
            sg = n.split("_")[0].upper()
            cand = [c for b in (sg + "USDT", "1000" + sg + "USDT") for c in self.sim if c == b or c.startswith(b + "_prima")]
            if not cand:
                continue
            assert len(cand) == 1, (n, cand)
            s = lettori.coinmetrics("valore_al_costo", n)["CapMVRVCur"]
            s.index = [giorno(x) for x in s.index]
            s = s.dropna()
            self.serie[cand[0]] = (int(s.index[0]), dict(zip(s.index.tolist(), s.tolist())))
            self.nome_serie[cand[0]] = n
        self.filtri = json.loads((Path(__file__).resolve().parents[1] / "src" / "minimi_binance.json").read_text())["filtri"]

    def passo_minimo(self, c: str) -> tuple:
        f = self.filtri.get(c.split("_prima")[0])
        return (f["passo"], f["valore_minimo"]) if f else (0.0, 5.0)

    @lru_cache(maxsize=None)
    def ore(self, c: str):
        o = lettori.ore(c)
        return dict(zip(o.index.tolist(), o["open"].tolist()))

    @lru_cache(maxsize=None)
    def funding(self, c: str) -> dict:
        """{giorno: (somma di tasso x prezzo, numero)} dei regolamenti dopo le 00:00 del giorno fino alle 00:00 dopo."""
        f = lettori.funding(c)
        ore, j, out = self.ore(c), self.col[c], {}
        for ts, tasso in zip(f["ts"].to_numpy(), f["tasso"].to_numpy()):
            minuto = int(round(ts / 60000))
            g = (minuto - 1) // 1440
            i = g - self.t0
            if not 0 <= i < self.T or not self.vivo[i, j]:
                continue
            px = ore.get(minuto // 60)
            if px is None or not math.isfinite(px):
                px = self.Cv[i, j]
            a, n = out.get(g, (0.0, 0))
            out[g] = (a + tasso * px, n + 1)
        return out


# ---------------------------------------------------------------- segnale
def posizioni_in_classifica(valori: dict) -> dict:
    ordine = sorted(valori, key=lambda c: (round(float(valori[c]), 12), c))
    return {c: i + 1 for i, c in enumerate(ordine)}


def ammesse(d: Dati, g: int, ritardo: int = 2) -> dict:
    """{contratto: (g, r4, r26)} il lunedì ``g``: usa solo candele fino a g-1 e il valore al costo del giorno g-ritardo."""
    i = g - d.t0
    med = d.mediana[i]
    validi = np.flatnonzero(np.isfinite(med))
    top = sorted(validi, key=lambda j: (-round(float(med[j]), 12), d.sim[j]))[:100]
    out = {}
    for j in top:
        c = d.sim[j]
        if c not in d.serie or not d.n183[i, j] == 183:
            continue
        inizio, s = d.serie[c]
        u = g - ritardo
        m = s.get(u)
        if m is None or u < inizio + 180:
            continue
        cl = d.C[:, j]
        out[c] = (1 - 1 / m, cl[i - 1] / cl[i - 29] - 1, cl[i - 1] / cl[i - 183] - 1)
    return out


def segnali(amm: dict) -> dict:
    """{"A": {contratto: residuo}, "B": {contratto: g}}."""
    if not amm:
        return {"A": {}, "B": {}}
    nomi = list(amm)
    y, x1, x2 = (posizioni_in_classifica({c: amm[c][k] for c in nomi}) for k in (0, 1, 2))
    X = np.array([[1.0, x1[c], x2[c]] for c in nomi])
    yy = np.array([y[c] for c in nomi], float)
    res = yy - X @ np.linalg.lstsq(X, yy, rcond=None)[0]
    return {"A": dict(zip(nomi, res.tolist())), "B": {c: amm[c][0] for c in nomi}}


def lati(segnale: dict) -> tuple:
    """(comprate, vendute): terzi per difetto, almeno 5 per lato."""
    k = len(segnale) // 3
    if k < 5:
        return [], []
    ordine = sorted(segnale, key=lambda c: (round(float(segnale[c]), 12), c))
    return ordine[-k:], ordine[:k]


def pesi(segnale: dict, versione: str, lato: str = "due", senza=()) -> tuple:
    """(pesi firmati, copertura?)."""
    su, giu = lati(segnale)
    if not su:
        return {}, False
    w = {}
    if lato in ("due", "comprato"):
        w.update({c: 0.5 / len(su) for c in su})
    if lato in ("due", "venduto") and versione != "C":
        w.update({c: -0.5 / len(giu) for c in giu})
    return {c: v for c, v in w.items() if c not in senza}, versione == "C"


# ---------------------------------------------------------------- conto
def in_giu(x: float, passo: float) -> float:
    return math.floor(abs(x) / passo + 1e-9) * passo * (1 if x > 0 else -1) if passo else x


def ordine(attuale: float, voluta: float, px: float, minimo: float) -> float:
    """La quantità dopo l'ordine, con i minimi: aperture e ritocchi sotto il minimo si saltano, le chiusure intere no."""
    if abs(voluta - attuale) < 1e-9:
        return attuale
    if attuale and voluta * attuale <= 0:  # chiusura intera, poi eventuale apertura
        return voluta if abs(voluta) * px >= minimo else 0.0
    return voluta if abs(voluta - attuale) * px >= minimo else attuale


def conto(d: Dati, decisioni: dict, primo: int, uscita: int, ora: int = 0, dettagli: bool = False, chiudi_alla_chiusura: bool = False):
    """``decisioni``: {lunedì: (pesi, copertura)}. Ultima uscita all'apertura di ``uscita`` (o, per i pronti, alla chiusura di uscita-1)."""
    E, q, ultimo = 1000.0, {}, {}          # q: quantità delle monete; h: Bitcoin venduto per coprire
    h = 0.0
    voluto = {}                            # ordini in attesa di una moneta ferma
    righe, ops, aperte = [], [], {}
    conta = {"saltati_minimo": 0, "peso_saltato": 0.0, "saltati_ferma": 0, "funding_mancante": 0, "ordini": 0, "sbilancio_max": 0.0,
             "peso_max": 0.0}
    spesa_btc = 0.00015 if not d.pronti else 0.0

    def tasso_spese(c):
        if d.pronti:
            return 0.0015
        return 0.0005 + (0.0001 if c in (BTC, ETH, "SOLUSDT") else 0.0002)

    def apri(c, g, px, valore, lato):
        aperte[c] = {"moneta": c, "lato": lato, "entrata": g, "valore": abs(valore), "lordo": 0.0, "spese": 0.0, "funding": 0.0}

    def chiudi(c, g, tipo):
        o = aperte.pop(c, None)
        if o:
            o.update(uscita=g, tipo=tipo, netto=o["lordo"] - o["spese"] - o["funding"])
            ops.append(o)

    def ripartisci(voce, importo):
        """Il Bitcoin della copertura va alle monete comprate in proporzione al valore."""
        tot = sum(o["valore"] for o in aperte.values())
        for o in aperte.values():
            o[voce] += importo * o["valore"] / tot if tot else 0.0

    fine = uscita if not chiudi_alla_chiusura else uscita - 1
    for g in range(primo, fine + 1):
        i = g - d.t0
        E0 = E
        spese = fund = 0.0
        tutte = set(q) | ({BTC} if h else set())
        # 1. dal valore di ieri al prezzo dell'ordine di oggi
        prezzo = {}
        for c in tutte:
            j = d.col[c]
            if d.vivo[i, j]:
                px = d.O[i, j]
                if ora:
                    p1 = d.ore(c).get(g * 24 + ora)
                    px = p1 if p1 is not None and math.isfinite(p1) else px
            else:
                px = ultimo[c]
            prezzo[c] = px
        for c, qq in q.items():
            dp = qq * (prezzo[c] - ultimo[c])
            E += dp
            aperte[c]["lordo"] += dp
        if h:
            dp = -h * (prezzo[BTC] - ultimo[BTC])
            E += dp
            ripartisci("lordo", dp)
        ultimo.update(prezzo)
        # 2. ordini
        dec = decisioni.get(g)
        if g == uscita and not chiudi_alla_chiusura:
            dec = ({}, False)
        if dec is not None:
            w, copri = dec
            voluto = {c: w.get(c, 0.0) * E for c in set(q) | set(w)}
            if not copri and h:
                voluto.setdefault(BTC, 0.0)
        copri_oggi = decisioni.get(g, ({}, False))[1] if g != uscita else False
        hedge_da_fare = dec is not None and (copri_oggi or h)
        for c in sorted(voluto):
            j = d.col[c]
            if c == BTC and hedge_da_fare:
                continue                              # il Bitcoin si fa netto con la copertura, sotto
            if not d.vivo[i, j] or (ora and d.ore(c).get(g * 24 + ora) is None):
                if dec is not None:
                    conta["saltati_ferma"] += 1
                    # resta in attesa solo ciò che doveva uscire o ridursi; le entrate si saltano
                    val, att = voluto.pop(c), q.get(c, 0.0)
                    if att and val * att <= 0:
                        voluto[c] = 0.0
                    elif att and abs(val) < abs(att) * ultimo[c]:
                        voluto[c] = val
                continue
            val = voluto.pop(c)
            px = d.O[i, j] if not ora else d.ore(c)[g * 24 + ora]
            ultimo.setdefault(c, px)
            passo, minimo = d.passo_minimo(c)
            att = q.get(c, 0.0)
            bersaglio = in_giu(val / px, passo)
            nuova = ordine(att, bersaglio, px, minimo)
            if abs(nuova - bersaglio) > 1e-9 or (val and not bersaglio):
                conta["saltati_minimo"] += 1
                conta["peso_saltato"] += abs(val / px - nuova) * px / E
            delta = nuova - att
            if abs(delta) < 1e-9:
                continue
            costo = abs(delta) * px * tasso_spese(c)
            conta["ordini"] += 1
            E -= costo
            spese += costo
            ultimo[c] = px
            if att and nuova * att <= 0:
                q_costo = abs(att) * px * tasso_spese(c)
                aperte[c]["spese"] += q_costo
                chiudi(c, g, "fine periodo" if g == uscita else ("cambio di lato" if nuova else "uscita settimanale"))
                costo -= q_costo
                att = 0.0
            if nuova:
                if not att:
                    apri(c, g, px, nuova * px, "comprata" if nuova > 0 else "venduta")
                aperte[c]["spese"] += costo
                aperte[c]["valore"] = abs(nuova) * px
                q[c] = nuova
            else:
                q.pop(c, None)
        if hedge_da_fare and d.vivo[i, d.col[BTC]]:
            j = d.col[BTC]
            px = d.O[i, j] if not ora else d.ore(BTC).get(g * 24 + ora, d.O[i, j])
            ultimo[BTC] = px
            passo, minimo = 0.001, d.passo_minimo(BTC)[1]
            netto_att = q.get(BTC, 0.0) - h
            gamba = q.get(BTC, 0.0)
            gamba = in_giu(voluto.pop(BTC, 0.0) / px, passo)
            if copri_oggi:
                # la gamba comprata di Bitcoin non è un ordine a sé: conta il netto
                comprate = sum(qq * ultimo[c] for c, qq in q.items() if c != BTC) + gamba * px
                voluta_h = in_giu(comprate / px, passo)
                netto_voluto = round(gamba - voluta_h, 9)
            else:
                netto_voluto = gamba
            netto = ordine(netto_att, netto_voluto, px, minimo)
            nuovo_h = round(gamba - netto, 9)
            if abs(netto - netto_att) > 1e-9:
                costo = abs(netto - netto_att) * px * tasso_spese(BTC)
                E -= costo
                spese += costo
                conta["ordini"] += 1
            else:
                costo = 0.0
            if gamba:
                if BTC not in aperte:
                    apri(BTC, g, px, gamba * px, "comprata")
                aperte[BTC]["valore"] = abs(gamba) * px
                q[BTC] = gamba
            elif BTC in q:
                q.pop(BTC)
            if costo:
                chi = list(aperte.values())
                if not copri_oggi:                     # chiusura della copertura: anche alle comprate appena chiuse
                    chi += [o for o in ops if o["uscita"] == g and o["lato"] == "comprata" and o["moneta"] != BTC]
                tot = sum(o["valore"] for o in chi)
                for o in chi:
                    o["spese"] += costo * o["valore"] / tot
                    if "netto" in o:
                        o["netto"] -= costo * o["valore"] / tot
            h = nuovo_h if abs(nuovo_h) > 1e-9 else 0.0
            if BTC in aperte and BTC not in q:
                chiudi(BTC, g, "uscita settimanale")
        if dec is not None and E > 0:
            n = {c: qq * ultimo[c] / E for c, qq in q.items()}
            if h:
                n[BTC] = n.get(BTC, 0.0) - h * ultimo[BTC] / E
            if n:
                conta["sbilancio_max"] = max(conta["sbilancio_max"], abs(sum(n.values())))
                conta["peso_max"] = max([conta["peso_max"]] + [abs(x) for c, x in n.items() if not (c == BTC and h)])
        # 3. dal prezzo dell'ordine alla chiusura, funding, prezzi peggiori
        peggio = 0.0
        netti = dict(q)
        if h:
            netti[BTC] = netti.get(BTC, 0.0) - h
        for c in set(q) | ({BTC} if h else set()):
            j = d.col[c]
            if d.vivo[i, j]:
                cl = d.C[i, j]
                base = ultimo[c]
                gamma = [(q.get(c, 0.0), False)] + ([(-h, True)] if c == BTC and h else [])
                for qq, copertura in gamma:
                    if not qq:
                        continue
                    dp = qq * (cl - base)
                    E += dp
                    somma = 0.0
                    if not d.pronti:
                        somma, _ = d.funding(c).get(g, (0.0, 0))
                        if d.stimato[i, j]:
                            conta["funding_mancante"] += 1
                            somma += math.copysign(0.0005 * 3 * cl, qq)
                    paga = qq * somma
                    E -= paga
                    fund += paga
                    if copertura:
                        ripartisci("lordo", dp)
                        ripartisci("funding", paga)
                    else:
                        aperte[c]["lordo"] += dp
                        aperte[c]["funding"] += paga
                ultimo[c] = cl
                if d.H is not None:
                    n = netti.get(c, 0.0)
                    peggio += n * (cl - d.L[i, j]) if n > 0 else -n * (d.H[i, j] - cl)
        # 4. contratti finiti: chiusi all'ultima chiusura con scambi
        for c in list(q):
            j = d.col[c]
            if d.ultimo_vivo[j] <= i and d.ultimo_vivo[j] < d.T - 1:
                costo = abs(q[c]) * ultimo[c] * tasso_spese(c)
                E -= costo
                spese += costo
                aperte[c]["spese"] += costo
                q.pop(c)
                voluto.pop(c, None)
                chiudi(c, g, "moneta sparita")
        if chiudi_alla_chiusura and g == fine:
            netti = dict(q)
            if h:
                netti[BTC] = netti.get(BTC, 0.0) - h
            costo = {c: abs(n) * ultimo[c] * tasso_spese(c) for c, n in netti.items() if n}
            E -= sum(costo.values())
            spese += sum(costo.values())
            for c in list(q):
                if not (c == BTC and h):
                    aperte[c]["spese"] += costo.get(c, 0.0)
                    chiudi(c, g, "fine periodo")
            if h:
                ripartisci("spese", costo.get(BTC, 0.0))
                for c in list(aperte):
                    chiudi(c, g, "fine periodo")
            q, h = {}, 0.0
        if h and BTC in q and q[BTC] == 0:
            q.pop(BTC)
        righe.append((g, E / E0 - 1, (spese) / E0, fund / E0, E, E - peggio))
        if E <= 0:
            print("CONTO A ZERO il", data(g))
            break
    for c in list(aperte):
        chiudi(c, fine, "fine periodo")
    r = pd.DataFrame(righe, columns=["giorno", "netto", "spese", "funding", "conto", "conto_peggiore"]).set_index("giorno")
    r["lordo"] = r.netto + r.spese + r.funding
    return (r, pd.DataFrame(ops), conta) if dettagli else r


# ---------------------------------------------------------------- misure
def settimane(r: pd.DataFrame, lunedi: list) -> pd.Series:
    out = {g: float(np.prod(1 + r.netto.reindex(range(g, g + 7)).fillna(0.0)) - 1) for g in lunedi}
    return pd.Series(out)


def discesa(conti, peggiori=None) -> float:
    picco = np.maximum.accumulate(np.concatenate([[1000.0], conti]))[1:]
    return float(np.max(1 - (conti if peggiori is None else peggiori) / picco))


def misure(r: pd.DataFrame, lunedi: list) -> dict:
    s = settimane(r, lunedi)
    x = r.netto
    return {"netto_composto": float(r.conto.iloc[-1] / 1000 - 1), "netto_somma_sett": float(s.sum()),
            "sharpe_sett": float(s.mean() / s.std(ddof=1) * math.sqrt(52)) if s.std() else 0.0,
            "sharpe_365": float(x.mean() / x.std(ddof=1) * math.sqrt(365)) if x.std() else 0.0,
            "discesa": discesa(r.conto.to_numpy()), "discesa_prezzi_peggiori": discesa(r.conto.to_numpy(), r.conto_peggiore.to_numpy()),
            "lordo_somma": float(r.lordo.sum()), "spese_somma": float(r.spese.sum()), "funding_somma": float(r.funding.sum())}


def per_anno(r: pd.DataFrame) -> dict:
    a = pd.Series([anno(g) for g in r.index], index=r.index)
    return {int(k): {"netto_composto": float(np.prod(1 + v.netto) - 1), "netto_somma": float(v.netto.sum()), "lordo": float(v.lordo.sum()),
                     "spese": float(v.spese.sum()), "funding": float(v.funding.sum())} for k, v in r.groupby(a)}


def operazioni(ops: pd.DataFrame) -> dict:
    def una(o):
        v, p = o[o.netto > 0].netto, o[o.netto <= 0].netto
        return {"entrate": int(len(o)), "durata_media_giorni": float((o.uscita - o.entrata).mean()), "quota_vinte": float((o.netto > 0).mean()),
                "vincita_media_usdt": float(v.mean()), "perdita_media_usdt": float(p.mean()), "costo_medio_usdt": float(o.spese.mean())}
    return {"tutte": una(ops), "per_anno_uscita": {int(a): una(o) for a, o in ops.groupby(ops.uscita.map(anno))},
            "uscite_per_tipo": ops.tipo.value_counts().to_dict(),
            "peggiori": [{"moneta": x.moneta, "lato": x.lato, "entrata": data(x.entrata), "uscita": data(x.uscita), "netto_usdt": round(x.netto, 2)}
                         for x in ops.nsmallest(5, "netto").itertuples()]}


def senza_migliori(r: pd.DataFrame, k: int = 5) -> float:
    x = r.netto.copy()
    x[x.nlargest(k).index] = 0.0
    return float(np.prod(1 + x) - 1)


def esame(serie: dict) -> dict:
    return asticella.esame(serie, list(serie), base=({}, []))["candidate"]


# ---------------------------------------------------------------- programma
def principale(dal: str = "2021-01-04", al: str = "2024-12-30", primo: str = "2021-01-01"):
    CARTELLA.mkdir(exist_ok=True)
    d = Dati()
    uscita = giorno(al)
    lunedi = list(range(giorno(dal), uscita, 7))
    p0, fine = giorno(primo), min(uscita + 1, d.t0 + d.T - 1)
    sett_esame = list(range(giorno(dal), giorno(al), 7))
    amm = {g: ammesse(d, g) for g in lunedi}
    seg = {g: segnali(amm[g]) for g in lunedi}
    seg_di = lambda g, v: seg[g]["B" if v == "B" else "A"]
    # sguardo nel futuro: pannello tagliato alla domenica, stessi segnali
    diversi = 0
    for g in lunedi[::8]:
        t = Dati.__new__(Dati)
        t.__dict__.update(d.__dict__)
        t.C = d.C.copy()
        t.C[g - d.t0:] = np.nan
        vivo = d.vivo.copy()
        vivo[g - d.t0:] = False
        t.mediana = pd.DataFrame(np.where(vivo, d.V, np.nan)).rolling(30, min_periods=30).median().shift(1).to_numpy()
        t.n183 = pd.DataFrame(vivo.astype(float)).rolling(183).sum().shift(1).to_numpy()
        t.serie = {c: (a, {k: v for k, v in s.items() if k <= g - 2}) for c, (a, s) in d.serie.items()}
        diversi += segnali(ammesse(t, g)) != seg[g]

    def fai(decisioni, **k):
        r, o, c = conto(d, decisioni, p0, uscita, dettagli=True, **k)
        return r.reindex(range(p0, fine + 1)).pipe(lambda z: z.assign(
            netto=z.netto.fillna(0), spese=z.spese.fillna(0), funding=z.funding.fillna(0), lordo=z.lordo.fillna(0),
            conto=z.conto.ffill(), conto_peggiore=z.conto_peggiore.fillna(z.conto.ffill()))), o, c

    def dec(versione, fonte=None, **k):
        return {g: pesi((fonte or seg)[g]["B" if versione == "B" else "A"], versione, **k) for g in lunedi}

    n_amm = pd.Series({g: len(a) for g, a in amm.items()})
    ris = {"conteggi": {"serie_con_contratto": len(d.serie),
                        "mediana_ammesse": {int(a): float(v) for a, v in n_amm.groupby(n_amm.index.map(anno)).median().items()},
                        "minimo_ammesse": int(n_amm.min()),
                        "posti": {int(a): int(v) for a, v in (2 * (n_amm // 3)).groupby(n_amm.index.map(anno)).sum().items()},
                        "settimane_decise": len(lunedi), "controllo_futuro_lunedi_diversi": int(diversi)},
           "versioni": {}}
    serie, serie_senza = {}, None
    conti = {}
    for v in "ABC":
        r, o, c = fai(dec(v))
        conti[v] = r
        serie[f"350-{v}"] = settimane(r, sett_esame)
        vault.controlla_serie(serie[f"350-{v}"], "settimane")
        vault.controlla_serie(r.netto, "giorni")
        o.insert(0, "giorno", o.pop("uscita"))
        o.to_csv(CARTELLA / f"operazioni_{v}.csv", index=False, float_format="%.6f")
        o = o.rename(columns={"giorno": "uscita"})
        r.to_csv(CARTELLA / f"giorni_{v}.csv", float_format="%.10f")
        x = {"misure": misure(r, sett_esame), "per_anno": per_anno(r), "operazioni": operazioni(o), "conteggi": c}
        k = {g: len(lati(seg_di(g, v))[0]) for g in lunedi}
        x["monete_per_lato"] = {"min": min(k.values()), "max": max(k.values())}
        x["settimana_migliore_tolta_composto"] = float(np.prod(1 + serie[f"350-{v}"].drop(serie[f"350-{v}"].idxmax())) - 1)
        x["giorni_fuori_esame"] = {data(g): float(r.netto[g]) for g in r.index if g < giorno(dal) or g >= giorno(al)}
        ctr = {"senza_5_giorni_migliori": senza_migliori(r)}
        for nome, altro in (("entrata_un_ora_dopo", fai(dec(v), ora=1)[0]),
                            ("dato_un_giorno_dopo", fai(dec(v, {g: segnali(ammesse(d, g, 3)) for g in lunedi}))[0]),
                            ("senza_btc_eth", fai(dec(v, senza=(BTC, ETH)))[0])):
            ctr[nome] = misure(altro, sett_esame) | {"per_anno": per_anno(altro)}
        if v != "C":
            for lato in ("comprato", "venduto"):
                altro = fai(dec(v, lato=lato))[0]
                ctr["lato_" + lato] = misure(altro, sett_esame) | {"per_anno": per_anno(altro)}
        x["controlli"] = ctr
        ris["versioni"][v] = x
        print(v, "fatto", flush=True)
    serie = dict(serie)
    pd.DataFrame(serie).rename_axis("giorno").to_csv(CARTELLA / "settimane.csv", float_format="%.10f")
    e = esame(serie)
    for v in "ABC":
        ris["versioni"][v]["esame"] = e[f"350-{v}"]["in_vigore"]
        ris["versioni"][v]["sharpe_esame"] = e[f"350-{v}"]["misure"]
    (CARTELLA / "risultati.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False))
    # registro: una riga per versione
    for v in "ABC":
        x = ris["versioni"][v]
        es = x["esame"]
        prove.registra("350", v, {"versione": v, "segnale": "g" if v == "B" else "residuo", "lati": "comprato+BTC venduto" if v == "C" else "due",
                                  "terzi": True, "dal": dal, "al": al}, "settimana", x["operazioni"]["tutte"]["entrate"],
                       x["misure"] | {"t_robusto": es["t"], "probabilita": es["probabilita"]}, es["esito"], "2021-2024", seme=SEME)
    # 200 classifiche a caso (A e B hanno le stesse ammesse e gli stessi posti: le estrazioni valgono per tutte e due)
    for v in ("A", "C"):
        rng = np.random.default_rng(SEME)
        netti, sh = [], []
        for _ in range(200):
            w = {}
            for g in lunedi:
                nomi = sorted(seg[g]["A"])
                w[g] = pesi(dict(zip(rng.permutation(nomi).tolist(), range(len(nomi)))), v)
            r = conto(d, w, p0, uscita)
            s = settimane(r, sett_esame)
            netti.append(float(r.conto.iloc[-1] / 1000 - 1))
            sh.append(float(s.mean() / s.std(ddof=1) * math.sqrt(52)))
        for u in (("A", "B") if v == "A" else ("C",)):
            m = ris["versioni"][u]["misure"]
            ris["versioni"][u]["controlli"]["a_caso_200"] = {
                "quota_netto_almeno_uguale": float(np.mean(np.array(netti) >= m["netto_composto"])),
                "quota_sharpe_almeno_uguale": float(np.mean(np.array(sh) >= m["sharpe_sett"])),
                "netto_quantili_5_50_95": np.quantile(netti, [0.05, 0.5, 0.95]).tolist(),
                "sharpe_quantili_5_50_95": np.quantile(sh, [0.05, 0.5, 0.95]).tolist()}
        print("a caso", v, "fatto", flush=True)
    (CARTELLA / "risultati.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False))
    return ris


def anni_2018_2020():
    """Controllo a pronti (metodo, parte 1, punto 9): informa, non blocca."""
    d = Dati(pronti=True)
    fine = giorno("2020-12-27")
    lun = [g for g in range(giorno("2018-01-01"), fine - 5, 7) if g >= d.t0 + 183]
    amm = {g: ammesse(d, g) for g in lun}
    primo = next(g for g in lun if len(amm[g]) >= 20)
    lun = [g for g in lun if g >= primo]
    out = {"primo_lunedi": data(primo), "settimane": len(lun), "minimo_ammesse": min(len(amm[g]) for g in lun)}
    seg = {g: segnali(amm[g]) for g in lun}
    for v in "ABC":
        r, o, c = conto(d, {g: pesi(seg[g]["B" if v == "B" else "A"], v) for g in lun}, primo, fine + 1, dettagli=True, chiudi_alla_chiusura=True)
        vault.controlla_serie(r.netto, "giorni")
        out[v] = {"misure": misure(r, lun), "per_anno": per_anno(r), "operazioni": int(len(o)), "saltati_minimo": c["saltati_minimo"]}
        r.to_csv(CARTELLA / f"giorni_2018_2020_{v}.csv", float_format="%.10f")
    (CARTELLA / "anni_2018_2020.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def stampa(ris: dict):
    print(json.dumps(ris["conteggi"]))
    for v, x in ris["versioni"].items():
        m, e = x["misure"], x["esame"]
        print(v, "netto %.3f somma %.3f Sh %.2f/%.2f disc %.3f/%.3f spese %.3f fund %.3f" % (
            m["netto_composto"], m["netto_somma_sett"], m["sharpe_sett"], m["sharpe_365"], m["discesa"], m["discesa_prezzi_peggiori"],
            m["spese_somma"], m["funding_somma"]), "| t %.2f p %.2f ops %d" % (e["t"], e["probabilita"], x["operazioni"]["tutte"]["entrate"]))
        print("  anni somma", {a: round(q, 3) for a, q in e["per_anno"].items()}, "composto", {a: round(q["netto_composto"], 3) for a, q in x["per_anno"].items()})
        print("  ", e["esito"])


if __name__ == "__main__":
    stampa(principale())
    a = anni_2018_2020()
    print("2018-2020", a["primo_lunedi"], a["settimane"], {v: round(a[v]["misure"]["netto_composto"], 3) for v in "ABC"})
