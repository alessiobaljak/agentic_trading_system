"""Prova 334 (TRECENTOTRENTAQUATTRESIMA.md con «Chiuso prima del calcolo», commit da36c15): la marea del volume. Quando la quota di dollari
scambiati sulle monete che non sono Bitcoin ed Ether sale, si compra il paniere delle 20 e si vende il Bitcoin; quando scende, il contrario.
Tre varianti fisse (A 7 contro 28 giorni, B 7 contro 90, C settimana contro settimana). Solo periodo di sviluppo.

Uso (dalla radice del repo):  python3 -W ignore -m research.programma7.trecentotrentaquattresima
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc
from research.programma6.esclusi import ESCLUSI
from research.programma7 import duecentonovantacinquesima as d295, pannello_pieno, trecentocinquesima as d305
from research.programma7 import trecentotrentaduesima as t332
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentotrentaquattresima"
ID = "trecentotrentaquattresima"
SEME, SPOSTAMENTI = 379, 200
SCALA = "giorno (segnale alla chiusura, ordini all'apertura dopo)"
VARIANTI = {"A": 28, "B": 90, "C": None}
N_PANIERE, VOL_GIORNI, STORIA = 20, 30, 60
STABILI = {s + "USDT" for s in "USDC BUSD TUSD FDUSD USDP DAI EUR GBP".split()} | {"BTCDOMUSDT", "DEFIUSDT"}
FILTRI = QUI / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json"
MIN_BTC, PENALE = 100.0, 0.05
CAPITALE = 1000.0
COSTI = {"partenza": (0.0005, 0.0001, 0.0002), "allora": (0.001, 0.0005, 0.0005)}   # commissione, scarto Bitcoin, scarto altre
# tabella «Quanti casi» del file di regole (comprato, venduto, cambi), per il cancello
TABELLA = {
    "A": [(171, 194, 21), (178, 187, 24), (174, 192, 18), (187, 178, 19), (157, 208, 40), (188, 177, 32), (172, 194, 27)],
    "B": [(144, 221, 11), (153, 212, 18), (149, 217, 14), (221, 144, 11), (137, 228, 10), (218, 147, 20), (159, 207, 26)],
    "C": [(181, 184, 31), (182, 183, 26), (166, 200, 23), (204, 161, 20), (169, 196, 24), (197, 168, 26), (156, 210, 32)],
}


def g(*a) -> int:
    return (pd.Timestamp(*a) - pd.Timestamp(0)).days


def data(d: int) -> str:
    return str(pd.Timestamp(int(d), unit="D").date())


class Mondo:
    """Un pannello con quota del volume, panieri per giorno di decisione e segnali."""

    def __init__(self, pan: dict, lunedi: np.ndarray, anni: tuple):
        self.anni, self.lunedi = anni, lunedi
        self.t0, self.nomi = int(pan["t0"]), list(pan["simboli"])
        self.O, self.C, self.H, self.L = (np.asarray(pan[k], float) for k in ("open", "close", "high", "low"))
        self.F = np.nan_to_num(np.asarray(pan["funding"], float))
        V = np.nan_to_num(np.asarray(pan["quote_volume"], float))
        self.T, self.S = self.C.shape
        base = [sc.simbolo_base(n)[0] for n in self.nomi]
        fuori = STABILI | set(ESCLUSI) | set(pan.get("non_monete", {}))
        self.altre = np.array([b not in fuori and b not in ("BTCUSDT", "ETHUSDT") for b in base])
        self.jb = self.nomi.index("BTCUSDT")
        btc_eth = V[:, [j for j, b in enumerate(base) if b in ("BTCUSDT", "ETHUSDT")]].sum(1)
        oth = V[:, self.altre].sum(1)
        self.s = oth / (oth + btc_eth)
        self.scambia = np.isfinite(self.C) & (V > 0) & np.isfinite(self.O) & (self.O > 0)
        self.ultimo = np.where(self.scambia.any(0), self.T - 1 - self.scambia[::-1].argmax(0), -1)
        # ultima chiusura con scambi fino al giorno compreso
        self.ult_c = pd.DataFrame(np.where(self.scambia, self.C, np.nan)).ffill().to_numpy()
        filtri = json.loads(FILTRI.read_text(encoding="utf-8"))["vero"]
        self.vmin = np.array([filtri[b]["valore_minimo"] if b in filtri else 5.0 for b in base])
        self.vmin[self.jb] = MIN_BTC
        self._panieri(V)
        self._indice_prezzo(V)

    def _panieri(self, V):
        cum = self.scambia.cumsum(0)
        cv = np.vstack([np.zeros(self.S), V.cumsum(0)])
        self.paniere, self.idonee = {}, {}
        for i in range(self.T):
            vol = cv[i + 1] - cv[max(0, i + 1 - VOL_GIORNI)]
            idx = np.flatnonzero(self.altre & (cum[i] >= STORIA) & self.scambia[i])
            self.idonee[i] = len(idx)
            if len(idx) < N_PANIERE:          # solo per l'indice di prezzo, all'inizio del pannello
                idx = np.flatnonzero(self.altre & self.scambia[i])
            self.paniere[i] = idx[np.argsort(-vol[idx], kind="stable")][:N_PANIERE]

    def _indice_prezzo(self, V):
        liv = np.full(self.T, np.nan)
        x, lista = 1.0, None
        for i in range(1, self.T):
            if (self.t0 + i + 3) % 7 == 0:    # lunedì: paniere con i dati fino a domenica
                lista = self.paniere[i - 1]
            if lista is None or not len(lista):
                continue
            ok = lista[self.scambia[i, lista] & self.scambia[i - 1, lista]]
            rm = float((self.C[i, ok] / self.C[i - 1, ok] - 1).mean()) if len(ok) else 0.0
            x *= (1 + rm) / (self.C[i, self.jb] / self.C[i - 1, self.jb])
            liv[i] = x
        self.rapporto = liv

    def segnale(self, serie: np.ndarray, v: str) -> np.ndarray:
        """+1/-1 per giorno di decisione (0 = non ancora definito); in parità resta la posizione di prima."""
        idx = pd.to_datetime(np.arange(self.T) + self.t0, unit="D")
        S = pd.Series(serie, index=idx)
        if VARIANTI[v] is not None:
            d = np.sign(S.rolling(7).mean() - S.rolling(VARIANTI[v]).mean())
            d = d.replace(0, np.nan).ffill()
        else:
            w = S.rolling(7).mean()
            w = w[w.index.dayofweek == 6]
            d = np.sign(w - w.shift(1)).replace(0, np.nan).ffill().reindex(idx).ffill()
        return d.fillna(0).to_numpy(int)

    def casi(self, p: np.ndarray) -> list:
        out = []
        for a in self.anni:
            i, j = g(a, 1, 1) - self.t0, g(a, 12, 31) - self.t0 + 1
            x, prima = p[i:j], p[i - 1:j - 1]
            out.append((int((x == 1).sum()), int((x == -1).sum()), int(((x != prima) & (prima != 0)).sum())))
        return out


def conto(m: Mondo, p: np.ndarray, costi: str, ritardo: int = 1, dettagli: bool = False) -> dict:
    """Il conto composto da 1.000 USDT. Ordini decisi sulla chiusura di d, eseguiti all'apertura di d+ritardo."""
    comm, scarto_btc, scarto_alt = COSTI[costi]
    costo = np.full(m.S, comm + scarto_alt)
    costo[m.jb] = comm + scarto_btc
    inizio, fine = int(m.lunedi[0]) - m.t0, int(m.lunedi[-1]) + 7 - m.t0
    nw, ng = len(m.lunedi), fine - inizio
    O, H, L, F = m.O, m.H, m.L, m.F
    q, mark = np.zeros(m.S), np.zeros(m.S)
    E = CAPITALE
    netto, spese, fund, lordo, btc = (np.zeros(ng) for _ in range(5))
    E_g, avverso = np.zeros(ng), np.zeros(ng)
    moneta = np.zeros(m.S)
    saltati = tolte = sospese = 0
    cambi, esposizione, salita = [], np.zeros(ng), (0.0, "", "")
    rif_salita = np.zeros(m.S)
    E_sett = E
    for k in range(ng + 1):
        e = inizio + k
        # 1. valore all'apertura di e (chi non scambia resta all'ultima chiusura con scambi)
        held = np.flatnonzero(q)
        pnl = np.zeros(m.S)
        if len(held):
            prezzo = np.where(m.scambia[e, held], O[e, held], m.ult_c[e - 1, held])
            via = m.ultimo[held] < e                      # tolta dal listino: nessuno scambio fino alla fine del pannello
            if via.any():
                prezzo = np.where(via, m.ult_c[e - 1, held] * (1 - PENALE * np.sign(q[held])), prezzo)
            pnl[held] = q[held] * (prezzo - mark[held])
            mark[held] = prezzo
        if k:
            # il movimento del prezzo dall'apertura di e-1 a quella di e appartiene al giorno e-1
            d_ = k - 1
            tot = pnl.sum()
            lordo[d_] += tot
            netto[d_] += tot
            btc[d_] += pnl[m.jb]
            moneta += pnl / E_sett
            E += tot
        fuori = held[m.ultimo[held] < e] if len(held) else held
        if len(fuori):
            c = np.abs(q[fuori] * mark[fuori]) * costo[fuori]
            d_ = k - 1
            spese[d_] += c.sum()
            netto[d_] -= c.sum()
            moneta[fuori] -= c / E_sett
            E -= c.sum()
            q[fuori] = 0.0
            tolte += len(fuori)
        if k == ng:                                        # chiusura finale
            held = np.flatnonzero(q)
            c = np.abs(q[held] * mark[held]) * costo[held]
            spese[-1] += c.sum()
            netto[-1] -= c.sum()
            moneta[held] -= c / E_sett
            btc[-1] -= c[held == m.jb].sum()
            E -= c.sum()
            break
        if k % 7 == 0:
            E_sett = E
        E_g[k] = E
        # 2. ordini
        d = e - ritardo
        ordini_costo = 0.0
        if d >= inizio - 1 and p[d] != 0:
            cambio = p[d] != p[d - 1] and d > inizio - 1
            lun = (m.t0 + d + 1 + 3) % 7 == 0
            primo = d == inizio - 1
            if cambio or lun or primo:
                obiettivo = np.zeros(m.S)
                if 0.5 * E >= MIN_BTC:
                    lista = m.paniere[d]
                    lista = lista[m.scambia[e, lista]]
                    obiettivo[lista] = p[d] * 0.5 * E / N_PANIERE
                    obiettivo[m.jb] = -p[d] * 0.5 * E
                tocca = np.flatnonzero((q != 0) | (obiettivo != 0))
                girato = 0.0
                for j in tocca:
                    if not m.scambia[e, j]:
                        sospese += 1
                        continue
                    ora = q[j] * O[e, j]
                    delta = obiettivo[j] - ora
                    if delta == 0:
                        continue
                    if obiettivo[j] != 0 and abs(delta) < m.vmin[j]:
                        saltati += 1
                        if q[j] != 0:
                            rif_salita[j] = O[e, j]
                        continue
                    c = abs(delta) * costo[j]
                    ordini_costo += c
                    moneta[j] -= c / E_sett
                    if j == m.jb:
                        btc[k] -= c
                    girato += abs(delta)
                    q[j] = obiettivo[j] / O[e, j]
                    mark[j] = O[e, j]
                    rif_salita[j] = O[e, j]
                if cambio:
                    cambi.append((e, girato / E, int(len(tocca))))
        spese[k] += ordini_costo
        netto[k] -= ordini_costo
        E -= ordini_costo
        # 3. funding del giorno sul valore all'apertura
        held = np.flatnonzero(q)
        if len(held):
            f = np.where(m.scambia[e, held], q[held] * O[e, held] * F[e, held], 0.0)
            fund[k] += f.sum()
            netto[k] -= f.sum()
            moneta[held] -= f / E_sett
            btc[k] -= f[held == m.jb].sum()
            E -= f.sum()
            esposizione[k] = np.abs(q[held] * mark[held]).sum() / E
            if dettagli:
                ok = held[m.scambia[e, held]]
                peggio = np.where(q[ok] > 0, L[e, ok], H[e, ok])
                avverso[k] = float((q[ok] * (peggio - O[e, ok])).sum())
                corte = ok[(q[ok] < 0) & (ok != m.jb)]
                if len(corte):
                    su = H[e, corte] / rif_salita[corte] - 1
                    z = int(np.argmax(su))
                    if su[z] > salita[0]:
                        salita = (float(su[z]), m.nomi[corte[z]], data(m.t0 + e))
    # in frazione del capitale di inizio settimana (le giornate sommano alle settimane)
    base = np.repeat(E_g[::7], 7)
    out = {k_: v_ / base for k_, v_ in (("netto", netto), ("lordo", lordo), ("spese", spese), ("funding", fund), ("btc", btc))}
    out["paniere"] = out["netto"] - out["btc"]
    idx = pd.Index(m.lunedi, name="lunedi")
    w = pd.Series(out["netto"].reshape(nw, 7).sum(1), index=idx, name="netto")
    assert np.isclose(comp(w), E / CAPITALE - 1, rtol=1e-6, atol=1e-8), (comp(w), E / CAPITALE - 1)
    held_p = np.array([p[inizio + k - ritardo] if inizio + k - ritardo >= inizio - 1 else 0 for k in range(ng)])
    out.update({"w": w, "p_tenuta": held_p, "moneta": moneta, "saltati": saltati, "tolte": tolte, "sospese": sospese,
                "cambi_eseguiti": cambi, "esposizione": esposizione, "salita": salita,
                "avverso": avverso / base, "E_g": E_g, "E_fine": E})
    return out


def operazioni(m: Mondo, r: dict) -> pd.DataFrame:
    """Un'operazione = un periodo di posizione ferma, dall'apertura di un cambio a quella del cambio dopo."""
    p = r["p_tenuta"]
    inizio = int(m.lunedi[0])
    tagli = [0] + [k for k in range(1, len(p)) if p[k] != p[k - 1]] + [len(p)]
    righe = []
    for a, b in zip(tagli[:-1], tagli[1:]):
        if p[a] == 0:
            continue
        righe.append({"giorno_uscita": inizio + b, "giorno_entrata": inizio + a, "posizione": int(p[a]), "durata": b - a}
                     | {k: float(r[k][a:b].sum()) for k in ("netto", "lordo", "spese", "funding", "paniere", "btc")})
    return pd.DataFrame(righe)


def per_anno(m: Mondo, r: dict, op: pd.DataFrame, casi: list) -> dict:
    anno_g = np.repeat(pd.to_datetime(m.lunedi, unit="D").year.to_numpy(), 7)
    anno_op = pd.to_datetime(op["giorno_entrata"], unit="D").dt.year.to_numpy()
    anno_op = np.clip(anno_op, m.anni[0], m.anni[-1])
    anno_w = pd.to_datetime(m.lunedi, unit="D").year.to_numpy()
    out = {}
    for a in (*m.anni, "tutto"):
        mg = np.ones(len(anno_g), bool) if a == "tutto" else anno_g == a
        o = op if a == "tutto" else op[anno_op == a]
        ww = r["w"] if a == "tutto" else r["w"][anno_w == a]
        v, pe = o[o.netto > 0].netto, o[o.netto <= 0].netto
        x = {k: float(r[k][mg].sum()) for k in ("netto", "lordo", "spese", "funding", "paniere", "btc")}
        x |= {"cambi": int(sum(c[2] for c in casi)) if a == "tutto" else casi[m.anni.index(a)][2],
              "operazioni": int(len(o)), "durata_media": float(o.durata.mean()), "quota_vinte": float((o.netto > 0).mean()),
              "vincita_media": float(v.mean()) if len(v) else 0.0, "perdita_media": float(pe.mean()) if len(pe) else 0.0,
              "operazioni_peggiori": [{"entrata": data(z.giorno_entrata), "uscita": data(z.giorno_uscita), "posizione": int(z.posizione),
                                       "netto": float(z.netto)} for z in o.nsmallest(3, "netto").itertuples()],
              "giorno_peggiore": float(r["netto"][mg].min()), "settimana_peggiore": float(ww.min()), "composto": comp(ww)}
        out[str(a)] = x
    return out


def rischi(m: Mondo, r: dict) -> dict:
    E_g, base = r["E_g"], np.repeat(r["E_g"][::7], 7)
    av_usdt = r["avverso"] * base
    netto_usdt = r["netto"] * base
    # dentro il giorno: valore all'apertura, meno spese e funding del giorno, più il movimento contrario di tutte le gambe insieme
    fondo = E_g - (r["spese"] + r["funding"]) * base + av_usdt
    picco = np.maximum.accumulate(E_g)
    sett = fondo.reshape(-1, 7).min(1) / E_g[::7] - 1
    chiusure = np.r_[CAPITALE, E_g + netto_usdt]
    girato = [c[1] for c in r["cambi_eseguiti"]]
    contratti = [c[2] for c in r["cambi_eseguiti"]]
    return {"giorno_peggiore": float(r["netto"].min()), "settimana_peggiore": float(r["w"].min()), "discesa_settimane": disc(r["w"]),
            "discesa_giorni": float((chiusure / np.maximum.accumulate(chiusure) - 1).min()),
            "giorno_peggiore_prezzi_peggiori": float((fondo / E_g - 1).min()), "settimana_peggiore_prezzi_peggiori": float(sett.min()),
            "discesa_prezzi_peggiori": float((fondo / picco - 1).min()),
            "salita_peggiore_moneta_venduta": r["salita"][0], "moneta": r["salita"][1], "giorno": r["salita"][2],
            "quella_salita_sul_conto": r["salita"][0] * 0.5 / N_PANIERE,
            "girato_al_cambio_medio": float(np.mean(girato)), "girato_al_cambio_massimo": float(np.max(girato)),
            "contratti_al_cambio_medio": float(np.mean(contratti)), "contratti_al_cambio_massimo": int(np.max(contratti)),
            "esposizione_media": float(r["esposizione"].mean()), "esposizione_massima": float(r["esposizione"].max())}


def spostamenti(m: Mondo, p: np.ndarray, costi: str, vero: float) -> dict:
    rng = np.random.default_rng(SEME)
    fette = [(g(a, 1, 1) - m.t0, g(a, 12, 31) - m.t0 + 1) for a in m.anni]
    netti = []
    for _ in range(SPOSTAMENTI):
        q = p.copy()
        for i, j in fette:
            q[i:j] = np.roll(p[i:j], int(rng.integers(1, j - i)))
        netti.append(float(conto(m, q, costi)["w"].sum()))
    n = np.array(netti)
    return {"vero": vero, "percentile": float((n < vero).mean() * 100), "media": float(n.mean()), "p05": float(np.quantile(n, 0.05)),
            "mediana": float(np.median(n)), "p95": float(np.quantile(n, 0.95)), "massimo": float(n.max())}


def variante(m: Mondo, v: str, costi: str, controlli: bool) -> tuple:
    p = m.segnale(m.s, v)
    casi = m.casi(p)
    r = conto(m, p, costi, dettagli=True)
    op = operazioni(m, r)
    x = {"casi": casi, "per_anno": per_anno(m, r, op, casi), "rischi": rischi(m, r), "sharpe_52": sharpe(r["w"]), "discesa": disc(r["w"]),
         "composto": comp(r["w"]), "aggiustamenti_saltati": r["saltati"], "monete_tolte_dal_listino": r["tolte"],
         "ordini_non_fatti_per_buco": r["sospese"]}
    if controlli:
        netto = float(r["w"].sum())
        anni_w = pd.to_datetime(m.lunedi, unit="D").year.to_numpy()
        anni_di = lambda w: {str(a): float(w[anni_w == a].sum()) for a in m.anni}
        rr = conto(m, p, costi, ritardo=2)["w"]
        x["ritardo"] = {"netto": float(rr.sum()), "per_anno": anni_di(rr)}
        pp = m.segnale(m.rapporto, v)
        casi_p = m.casi(pp)
        w_p = conto(m, pp, costi)["w"]
        i, j = g(m.anni[0], 1, 1) - m.t0, g(m.anni[-1], 12, 31) - m.t0 + 1
        x["prezzo"] = {"netto": float(w_p.sum()), "per_anno": anni_di(w_p), "giorni_uguali": float((p[i:j] == pp[i:j]).mean()),
                       "casi": casi_p, "giorni_senza_posizione": int((pp[i:j] == 0).sum())}
        x["caso"] = spostamenti(m, p, costi, netto)
        top = np.argsort(r["netto"])[::-1][:5]
        mon = np.where(np.arange(m.S) == m.jb, -np.inf, r["moneta"])
        mon[r["moneta"] == 0] = -np.inf
        z = int(np.argmax(mon))
        x["senza"] = {"netto": netto, "senza_5_giorni_migliori": netto - float(r["netto"][top].sum()),
                      "cinque_giorni": [{"data": data(int(m.lunedi[0]) + int(k)), "netto": float(r["netto"][k])} for k in top],
                      "moneta_migliore": m.nomi[z], "contributo": float(r["moneta"][z]), "senza_moneta_migliore": netto - float(r["moneta"][z])}
    return r, op, x


def esame(serie: dict) -> dict:
    es = ast.esame(serie, list(serie), base=({}, []))       # il mazzo contiene solo queste serie: le altre prove non entrano
    return {n: es["candidate"][n]["in_vigore"] for n in serie}


def gruppi_f5(w: pd.Series, b: pd.Series) -> dict:
    out = {}
    for nome, mask in (("F5 sotto -5%", b < -0.05), ("F5 da -5% a sotto 0", (b >= -0.05) & (b < 0)), ("F5 da 0 in su", b >= 0)):
        x = w[mask.to_numpy()]
        anni = pd.to_datetime(x.index.to_numpy(), unit="D").year.to_numpy()
        out[nome] = {"settimane": int(len(x)), "media": float(x.mean()), "somma": float(x.sum()), "quota_positive": float((x > 0).mean()),
                     "per_anno": {str(a): [int((anni == a).sum()), float(x[anni == a].mean())] for a in sorted(set(anni))}}
    return out


def puro(o):
    return json.loads(json.dumps(o, default=lambda z: z.item() if hasattr(z, "item") else str(z)))


def salva_w(w: pd.Series, nome: str):
    vault.controlla_serie(w, "settimane")
    w.to_frame().to_csv(RIS / nome, float_format="%.12g")


def main() -> int:
    t_in = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    lun21, lun18 = d295.LUNEDI, t332.LUNEDI
    assert len(lun21) == 208 and len(lun18) == 156
    a21, a18 = (2021, 2022, 2023, 2024), (2018, 2019, 2020)
    m18 = Mondo(t332.pannello(), lun18, a18)
    com = Mondo(vault.pannello_sviluppo(), lun21, a21)

    # 1. cancello: la tabella dei casi con il pannello com'è
    casi_come = {v: m18.casi(m18.segnale(m18.s, v)) + com.casi(com.segnale(com.s, v)) for v in VARIANTI}
    passa = all(casi_come[v] == TABELLA[v] for v in VARIANTI)
    print("cancello", "passa" if passa else "NON passa", flush=True)
    pieno = Mondo(pannello_pieno.sviluppo(), lun21, a21)
    casi_pieno = {v: pieno.casi(pieno.segnale(pieno.s, v)) for v in VARIANTI}
    diversi = {v: int((pieno.segnale(pieno.s, v) != com.segnale(com.s, v))[g(2021, 1, 1) - com.t0:].sum()) for v in VARIANTI}
    idonee = {str(a): min(m.idonee[i] for i in range(g(a, 1, 1) - m.t0, g(a, 12, 31) - m.t0 + 1)) for m in (m18, pieno) for a in m.anni}
    (RIS / "cancello.json").write_text(json.dumps(puro({"passa": passa, "com_e": casi_come, "pieno_2021_2024": casi_pieno,
                                                        "giorni_diversi_pieno_com_e": diversi, "idonee_minime": idonee}), indent=1) + "\n")
    if not passa:
        return 2
    print("casi pieni", casi_pieno, "giorni diversi", diversi, flush=True)

    reg = prove.CARTELLA / f"{ID}.csv"
    gia = reg.exists() and "A" in set(pd.read_csv(reg)["id_variante"])       # chi riproduce la prova non aggiunge righe
    try:
        ris = {"pieno": {}, "com_e": {}, "2018_allora": {}, "2018_partenza": {}}
        serie = {k: {} for k in ris}
        for v in VARIANTI:
            r, op, x = variante(pieno, v, "partenza", True)
            ris["pieno"][v], serie["pieno"][v] = x, r["w"]
            salva_w(r["w"], f"settimane_{v}.csv.gz")
            vault.controlla_serie(pd.Series(0.0, index=op["giorno_uscita"]))
            op.to_csv(RIS / f"operazioni_{v}.csv.gz", index=False, float_format="%.10g")
            r, op, x = variante(com, v, "partenza", False)
            ris["com_e"][v], serie["com_e"][v] = x, r["w"]
            salva_w(r["w"], f"controllo_settimane_com_e_{v}.csv.gz")
            r, op, x = variante(m18, v, "allora", True)
            ris["2018_allora"][v], serie["2018_allora"][v] = x, r["w"]
            salva_w(r["w"], f"controllo_settimane_2018_2020_{v}.csv.gz")
            op.to_csv(RIS / f"controllo_operazioni_2018_2020_{v}.csv.gz", index=False, float_format="%.10g")
            r, op, x = variante(m18, v, "partenza", False)
            ris["2018_partenza"][v], serie["2018_partenza"][v] = x, r["w"]
            salva_w(r["w"], f"controllo_settimane_2018_2020_costi_di_partenza_{v}.csv.gz")
            print(v, f"calcolata, {time.time() - t_in:.0f}s", flush=True)

        # esami
        basi_file = {"F5": "risultati_duecentocinquantasettesima/base_F5.csv.gz",
                     "F5T": "risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz",
                     "G1": "risultati_duecentocinquantasettesima/base_G1.csv.gz"}
        basi = {n: d295.base_settimane(QUI / f) for n, f in basi_file.items()}
        q = quota(vault.pannello_sviluppo(), pd.Index(lun21), False)
        esami, compagne, gruppi = {}, {}, {}
        for k in ("pieno", "com_e"):
            e = esame({f"334{v}": serie[k][v] for v in VARIANTI})
            esami[k] = {v: e[f"334{v}"] for v in VARIANTI}
            compagne[k], gruppi[k] = {}, {}
            for v in VARIANTI:
                compagne[k][v] = {}
                for n, b in basi.items():
                    c = d305.compagna(serie[k][v], b, q)
                    c["correlazione"] = float(np.corrcoef(b, serie[k][v])[0, 1])
                    compagne[k][v][n] = c
                gruppi[k][v] = gruppi_f5(serie[k][v], basi["F5"])

        verdetti = {}
        for v in VARIANTI:
            sola = esami["pieno"][v]["esito"] == "PROMETTENTE"
            superate = {n: c["guadagno_sharpe"] for n, c in compagne["pieno"][v].items() if c["passa"]}
            n18 = float(serie["2018_allora"][v].sum())
            verdetti[v] = {"da_sola": sola, "compagna_di": sorted(superate), "netto_2018_2020_costi_di_allora": n18,
                           "promettente": bool((sola or superate) and n18 > 0),
                           "guadagno_sharpe_massimo_basi_superate": max(superate.values()) if superate else None}
        (RIS / "risultati.json").write_text(json.dumps(puro({"commit": cm, "seme": SEME, "conti": ris, "esami": esami, "compagne": compagne,
                                                             "gruppi_f5": gruppi, "verdetti": verdetti}), indent=1, ensure_ascii=False))

        for v in ([] if gia else VARIANTI):
            x, e = ris["pieno"][v], esami["pieno"][v]
            prove.registra(ID, v, {"variante": v, "finestra": VARIANTI[v] or "settimana contro settimana", "paniere": N_PANIERE,
                                   "periodo": "2021-01-04..2024-12-29 e 2018-01-01..2020-12-27", "pannello": "con i giorni 2022 riempiti",
                                   "costi": "0,05% + scarto; 2018-2020 costi di allora 0,15%", "spostamenti": SPOSTAMENTI},
                           SCALA, x["per_anno"]["tutto"]["operazioni"],
                           puro({"netto": x["per_anno"]["tutto"]["netto"], "per_anno": {str(a): x["per_anno"][str(a)]["netto"] for a in a21},
                                 "composto": x["composto"], "discesa": x["discesa"], "sharpe_52": x["sharpe_52"], "t": e["t"],
                                 "probabilita": e["probabilita"], "netto_2018_2020": verdetti[v]["netto_2018_2020_costi_di_allora"],
                                 "compagna_di": verdetti[v]["compagna_di"]}),
                           "promettente" if verdetti[v]["promettente"] else "no",
                           note="regole da36c15; codice non committato", seme=SEME, commit=cm)
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise

    for v in VARIANTI:
        x, e = ris["pieno"][v], esami["pieno"][v]
        print(v, " ".join(f"{100 * ris['2018_allora'][v]['per_anno'][str(a)]['netto']:+.1f}" for a in a18), "|",
              " ".join(f"{100 * x['per_anno'][str(a)]['netto']:+.1f}" for a in a21), f"| t {e['t']:.2f} p {e['probabilita']:.2f}", verdetti[v])
    print(f"tempo {time.time() - t_in:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
