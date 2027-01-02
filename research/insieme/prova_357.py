"""Prova 357: i crolli (prova 348 C) sopra F5 con la tendenza solo sulle comprate, un conto solo (PROVA_357.md, con «Chiuso prima del calcolo» e «Correzione dopo la revisione»).
Solo 2021-2024 (il periodo chiuso ha il suo programma, `prova_357_chiuso.py`). F5 e' quella del paper: **quantita' ferme dal lunedi' al lunedi' dopo** (periodi di una settimana).

Uso (dalla radice del repo):  python3 -m research.insieme.prova_357 prepara | parita | versioni | prepara_ritardo | robustezza | caso <da> <a> | chiudi | minuto | cinque
prepara: le entrate possibili dei crolli (motore della 348, candele a 5 minuti gia' in casa: se ne manca una ci si ferma) in un file temporaneo."""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.insieme import prova_323 as m3
from research.programma6 import asticella as ast, terza as te
from research.programma7 import centosettantaquattresima as c174
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentottantaduesima as d282
from research.programma7 import trecentoquarantottesima as m348
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_357"
ID = "trecentocinquantasettesima"
ND, GIORNI, PRIMO, LUNEDI, CAP = m3.ND, m3.GIORNI, m3.PRIMO, m3.LUNEDI, m3.CAPITALE
NS, MM, H = ND // 7, 1.5, 168
CONTROLLA = True                                             # le serie dello sviluppo passano da vault.controlla_serie
CROLLI = "__crolli__"
log, numeri = m3.log, m3.numeri
QB = {"A": (1.0, 1 / 30), "B": (0.8, 0.02)}                  # versione: (quota di F5TL, quota per posizione dei crolli)
BTC, M5, LIM, MKT = m348.BTC, 288, m348.LIMITE, m348.MERCATO
LEVA, POSTI, MONETE = 5.0, 10, 50


# ------------------------------------------------------------------ passo 0: le entrate possibili dei crolli
def prepara_crolli(cartella: Path):
    pan = vault.pannello_sviluppo()
    u = json.loads((m348.RIS / "universo.json").read_text())
    filtri = json.loads((m348.RIS.parent / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json").read_text())["vero"]
    vuoti = {(r["simbolo"], r["mese"]) for r in map(json.loads, (m348.RIS / "scarico.jsonl").open()) if r["stato"] != 200}
    manca = [(s, x) for s, mesi in json.loads((m348.RIS / "mesi_da_scaricare.json").read_text()).items() for x in mesi
             if (s, x) not in vuoti and not (m348.DATI / s / f"{x}.npz").exists()]
    assert not manca, f"mancano candele a 5 minuti: {manca[:5]} ({len(manca)} file): mi fermo"
    rac = {}
    E, ops, _ = m348.calcola("C", False, pan, u, filtri, raccolta=rac)
    cand, f = rac["cand"], rac["funding"]
    reg = {(c["s"], c["t"]): [(k, r, pc, pb, chi) for chi in (c["s"], BTC) for k, r, pc, pb in f(chi, c["t"], c["u"])] for c in cand}
    C = {}
    for s in sorted({c["s"] for c in cand} | {BTC}):
        base, _, al = m348.sc.simbolo_base(s, pan.get("rilanci"))
        a = m348.cinque(base)
        fine = m348.N if al is None else max(0, min(m348.N, (al - m348.G0) * M5))
        a[:, fine:] = np.nan
        C[s] = pd.Series(a[3]).ffill().to_numpy()
    pickle.dump(dict(cand=cand, reg=reg, C=C, u=u, filtri=filtri, G0=int(m348.G0), N=int(m348.N), E=E, ops=ops), open(cartella / "crolli.pkl", "wb"), protocol=4)
    log("entrate possibili", len(cand), "operazioni della 348", len(ops))


# ------------------------------------------------------------------ i crolli: una operazione
def unita(cr, x, V, esatta=False, volte=1.0, minimi=True, u=None):
    """(candela d'uscita, percorso in USDT per USDT di posizione sulle candele t..u, coperta, quantita' coperta). None se sotto i minimi."""
    s, t, L, b0 = x["s"], x["t"], x["L"], x["b0"]
    u2 = x["u"] if u is None or u >= x["u"] else u
    if u2 == x["u"]:
        px, bx, limite = x["px"], x["bx"], x["tipo"] == "limite"
    else:                                                    # chiusa dallo stop: a mercato, alla chiusura di quella candela
        px, bx, limite = cr["C"][s][u2], cr["C"][BTC][u2], False
    f, fb = cr["filtri"].get(s, {}), cr["filtri"][BTC]
    if esatta:
        q, qb = V / L, V / b0
    else:
        q = m348._giu(V / L, f.get("passo", 0))
        qb = m348._giu(V / b0, fb["passo"])
        if minimi and q * L < f.get("valore_minimo", 5.0):
            return None
        if qb * b0 < fb["valore_minimo"]:
            qb = 0.0
    sm, sb = m348.scarto(s), m348.scarto(BTC)
    spese_in = (q * L * LIM + qb * b0 * (MKT + sb)) * volte
    spese_out = (q * px * (LIM if limite else MKT + sm) + qb * bx * (MKT + sb)) * volte
    percorso = q * (cr["C"][s][t:u2 + 1] - L) - qb * (cr["C"][BTC][t:u2 + 1] - b0) - spese_in
    fnd = np.zeros(u2 - t + 1)
    for k, tasso, pc, pb, chi in cr["reg"][(s, t)]:
        if k <= u2:
            fnd[int(k) - t] += -q * pc * tasso if chi == s else qb * pb * tasso
    fnd = np.cumsum(fnd)
    percorso = percorso + fnd
    percorso[-1] = q * (px - L) - qb * (bx - b0) - spese_in - spese_out + fnd[-1]
    return u2, np.nan_to_num(percorso / V), qb * b0 / (q * L), fnd[-1] / V


def scegli(cr, ordinati, mese_di_t, stato, q, opz, cache):
    """La scelta cronologica delle entrate: 50 ordini sulle monete del mese, riposo, 10 posti, margine (leva 5), stop."""
    off = (PRIMO - cr["G0"]) * M5 + opz.get("delta", 0) * 12
    fine = off + ND * M5
    Eh, E00, gh, blocchi = stato["Eh"], stato["E00"], stato["g"], stato["blocchi"]
    aperte, riposo, presi, decima, conti = [], {}, [], {}, {"posti": 0, "riposo": 0, "margine": 0, "stop": 0, "minimi": 0}
    btc = cr["C"][BTC]
    t_ora, n_ordini = None, MONETE
    for x in ordinati:
        s, t = x["s"], x["t"]
        if not off <= t < fine:
            continue
        if any(a <= t < b for a, b, _ in blocchi):
            conti["stop"] += 1
            continue
        if t <= riposo.get(s, -1):
            conti["riposo"] += 1
            continue
        d = (t - off) // M5
        aperte = [o for o in aperte if o["u"] >= t]
        posti = opz.get("posti", POSTI)
        if len(aperte) >= posti and not (opz.get("tutti") and decima.get(t)):
            conti["posti"] += 1
            continue
        if opz.get("margine", True):
            if t != t_ora:                                    # gli ordini che stanno su, con i valori della candela prima
                t_ora = t
                h = (t - off) // 12
                e = Eh[h - 1] if h else 1.0
                g = gh[h - 1] if h else gh[0]
                ncr, coperti = 0.0, False
                for o in aperte:
                    peso = q * E00[o["d"]] / e
                    ncr += peso * (cr["C"][o["s"]][t - 1] / o["L"] + o["cop"] * btc[t - 1] / o["b0"])
                V = (q * CAP) if not opz.get("esatta") else None
                possibile = True if V is None else m348._giu(V / btc[t - 1], cr["filtri"][BTC]["passo"]) * btc[t - 1] >= cr["filtri"][BTC]["valore_minimo"]
                ordine = q * E00[d] / e
                libero = LEVA - g - ncr - (ordine * (posti - len(aperte)) if possibile else 0.0)
                n_ordini = int(min(MONETE, max(0.0, np.floor(libero / ordine + 1e-9))))
                stato["ordini_tolti"].append((t, n_ordini))
            if n_ordini < MONETE:
                occupate = {o["s"] for o in aperte} | {k for k, v in riposo.items() if t <= v}
                in_attesa = [c for c in cr["u"][mese_di_t[d]] if c not in occupate][:n_ordini]
                if s not in in_attesa:
                    conti["margine"] += 1
                    continue
        stop_u = next((a for a, _, _ in blocchi if t < a), None)
        stop_u = None if stop_u is None else stop_u - 1
        chiave = (s, t, stop_u if stop_u is not None and stop_u < x["u"] else None)
        r = cache.get(chiave, 0)
        if r == 0:
            r = cache[chiave] = unita(cr, x, q * CAP, opz.get("esatta", False), opz.get("volte", 1.0), opz.get("minimi", True), chiave[2])
        if r is None:
            conti["minimi"] += 1
            continue
        u2, percorso, cop, fnd = r
        o = dict(s=s, t=t, u=u2, d=d, L=x["L"], b0=x["b0"], cop=cop, percorso=percorso, fnd=fnd, tipo=x["tipo"] if u2 == x["u"] else "stop")
        aperte.append(o)
        presi.append(o)
        if len(aperte) == posti:
            decima[t] = True
        riposo[s] = u2 + M5
    return presi, conti


def cumulato(cr, presi, E00, q, delta=0):
    """Guadagno in USDT dei crolli, cumulato, alla fine di ogni ora del conto (unita': conto iniziale = 1)."""
    off = (PRIMO - cr["G0"]) * M5 + delta * 12
    NH = ND * 24
    cum = np.zeros(NH)
    for o in presi:
        peso = q * E00[o["d"]]
        h0, h1 = (o["t"] - off) // 12, (o["u"] - off) // 12
        if h1 > h0:
            m = off + np.arange(h0, min(h1, NH)) * 12 + 11
            cum[h0:min(h1, NH)] += peso * o["percorso"][m - o["t"]]
        if h1 < NH:
            cum[h1:] += peso * o["percorso"][-1]
    return cum


# ------------------------------------------------------------------ il conto: F5 ferma nella settimana (motore con cui e' nata), i crolli come una colonna in piu'
def ore_della_settimana(cx):
    """{riga del lunedi': (monete, C, Lo, Hi)} per tutte le monete di F5 (`centosettantaquattresima.rapporti_orari`), calcolate una volta: dipendono dai
    prezzi, non dai pesi (le quote filtrate di F5TL stanno dentro le monete di F5). Dove mancano le ore, minimo e massimo dal pannello."""
    if "_ore_settimana" not in cx:
        ctx, pan, lun = cx["ctx5"], cx["pan"], cx["ps"]["lunedi"]
        righe = np.flatnonzero((lun >= PRIMO) & (lun < PRIMO + 7 * NS))
        assert len(righe) == NS and righe[0] + NS - 1 == righe[-1], len(righe)
        lg = lun[righe]
        G, _ = c174.rapporti_orari(ctx, righe, lg, pd.to_datetime(lg * 86400, unit="s").year.to_numpy())
        t0, out = int(pan["t0"]), {}
        for k, (nz, C, Lo, Hi) in enumerate(G):
            Lo, Hi = Lo.copy(), Hi.copy()
            i = int(lg[k] - t0)
            for q, j in enumerate(nz):
                if np.all(C[:-1, q] == 1.0) and np.all(Lo[:-1, q] == 1.0) and np.isfinite(pan["open"][i, j]) and pan["open"][i, j] > 0:
                    for dd in range(7):
                        lo_, hi_ = pan["low"][i + dd, j], pan["high"][i + dd, j]
                        if np.isfinite(lo_) and np.isfinite(hi_):
                            Lo[dd * 24:(dd + 1) * 24, q], Hi[dd * 24:(dd + 1) * 24, q] = lo_ / pan["open"][i, j], hi_ / pan["open"][i, j]
            out[int(righe[k])] = (nz, C, Lo, Hi)
        cx["_ore_settimana"], cx["_costi"] = out, {}
    return cx["_ore_settimana"]


def costo_ordine(cx, w, j, compra):
    """Il costo per unita' di un ordine del lunedi' (`cinquantaseiesima.spese_a_limite`, per una sola variazione), tenuto in memoria."""
    from research.programma6 import cinquantaseiesima as cs
    chiave = (w, j, compra)
    if chiave not in cx["_costi"]:
        ctx = cx["ctx5"]
        b = ctx["ore"](ctx["simboli"][j])
        ora = int(ctx["lunedi"][w]) * 24
        if b.empty or ora not in b.index or ora + 1 not in b.index or not np.isfinite(b.loc[[ora, ora + 1]].to_numpy()).all():
            cx["_costi"][chiave] = ctx["costo"][j]
        else:
            cx["_costi"][chiave] = cs.costo_limite(b.loc[ora, "open"], b.loc[ora, "high"], b.loc[ora, "low"], b.loc[ora + 1, "open"], compra, ctx["costo"][j])[0]
    return cx["_costi"][chiave]


def periodi_f5(cx, W):
    """`duecentocinquantasettesima.periodi_F5` per le righe dei lunedi' in [PRIMO, PRIMO + NS settimane) (stessi conti, scritti per essere rifatti
    centinaia di volte): lordo, funding e spese a limite come `c174.conta`, ore dalla memoria. ``W``: tutte le righe, senza il 300%."""
    from research.programma6 import cinquantunesima as cu
    ctx, lun = cx["ctx5"], cx["ps"]["lunedi"]
    ore_s = ore_della_settimana(cx)
    righe = np.array(sorted(ore_s))
    fino = int(righe[-1]) + 1
    X = W[:fino] * MM
    R0, F = np.nan_to_num(ctx["R"][:fino]), ctx["F"][:fino]
    D = cu.variazioni(X, ctx["R"][:fino])
    simboli, costo = list(ctx["simboli"]), ctx["costo"]
    sp = np.array([sum(abs(D[w, j]) * costo_ordine(cx, int(w), int(j), bool(D[w, j] > 0)) for j in np.flatnonzero(np.abs(D[w]) > 1e-9)) for w in righe], float)
    nz_, C_, Lo_, Hi_, w_ = [], [], [], [], []
    for w in righe:
        nz, C, Lo, Hi = ore_s[int(w)]
        sel = W[w, nz] != 0
        assert int(sel.sum()) == int((W[w] != 0).sum()), "peso su una moneta senza ore preparate"
        nz_.append(nz[sel]), C_.append(C[:, sel]), Lo_.append(Lo[:, sel]), Hi_.append(Hi[:, sel]), w_.append(W[w, nz[sel]] * MM)
    ap = {}

    def apertura(k):
        if k not in ap:
            w = int(righe[k])
            x = W[w] * MM
            ap[k] = float(sum(abs(x[j]) * costo_ordine(cx, w, int(j), bool(x[j] > 0)) for j in np.flatnonzero(np.abs(x) > 1e-9)))
        return ap[k]

    return {"nome": "F5", "H": H, "n": NS, "day0": lun[righe].astype(np.int64), "nz": nz_, "C": C_, "Lo": Lo_, "Hi": Hi_, "w": w_, "sp_n": sp,
            "lordo": (X[righe] * R0[righe]).sum(axis=1), "fund": (X[righe] * F[righe]).sum(axis=1), "costo": costo, "apertura": apertura, "simboli": simboli, "righe": righe}


def minimi_sett(cx, W, minimi_usdt, minimo=None):
    """La trasformazione di `prova_324.minimi` sui lunedi': una variazione che a 1.000 USDT vale meno del minimo non parte (resta la quantita' della settimana
    prima, mossa dal prezzo); le chiusure complete partono sempre; una posizione nuova o girata sotto il minimo non si apre. Con minimo zero ridà ``W``."""
    mn = minimi_usdt if minimo is None else minimo
    lun, R = cx["ps"]["lunedi"], np.nan_to_num(cx["ctx5"]["R"])
    righe = np.flatnonzero((lun >= PRIMO) & (lun < PRIMO + 7 * NS))
    out = W.copy()
    i0 = int(righe[0])
    deriva = np.zeros(W.shape[1])
    if i0:
        x = W[i0 - 1] * MM
        lordo = float(x @ R[i0 - 1])
        deriva = x * (1 + R[i0 - 1]) / (1 + lordo) if 1 + lordo > 0 else deriva
    voluti = partiti = 0
    for k in righe:
        t = W[k] * MM
        nuovo = (deriva == 0) | (np.sign(t) != np.sign(deriva))
        x = np.where(~nuovo & (np.abs(t - deriva) * CAP < mn), deriva, t)
        x = np.where(nuovo & (np.abs(t) * CAP < mn), 0.0, x)
        x = np.where(t == 0, 0.0, x)
        voluti += int((np.abs(t - deriva) > 1e-9).sum())
        partiti += int((np.abs(x - deriva) > 1e-9).sum())
        out[k] = np.where(x == t, W[k], x / MM)
        lordo = float(x @ R[k])
        deriva = x * (1 + R[k]) / (1 + lordo) if 1 + lordo > 0 else np.zeros(W.shape[1])
    return out, {"ordini_voluti_a_settimana": voluti / NS, "ordini_partiti_a_settimana": partiti / NS}


def ritardato(cx, monete):
    """Il contesto di F5 con tutto un'ora dopo: candele spostate di un'ora e rendimenti della settimana dall'apertura dell'una di notte (funding invariato)."""
    ore0, cache = cx["ctx5"]["ore"], {}

    def ore(s):
        if s not in cache:
            b = ore0(s)
            cache[s] = b if b.empty else b.set_axis(b.index - 1)
        return cache[s]

    cx = {k: v for k, v in cx.items() if not k.startswith("_")}

    R = cx["ctx5"]["R"].copy()
    lun, sim = cx["ps"]["lunedi"], list(cx["ctx5"]["simboli"])
    for j in monete:
        b = ore0(sim[j])
        if b.empty:
            continue
        o = b["open"]
        a0, a1 = o.reindex(lun * 24).to_numpy(float), o.reindex((lun + 7) * 24).to_numpy(float)
        b0, b1 = o.reindex(lun * 24 + 1).to_numpy(float), o.reindex((lun + 7) * 24 + 1).to_numpy(float)
        with np.errstate(all="ignore"):
            v = R[:, j] + (b1 / b0 - a1 / a0)
        R[:, j] = np.where(np.isfinite(v), v, R[:, j])
    return {**cx, "ctx5": {**cx["ctx5"], "ore": ore, "R": R}}


def corri(P):
    s = d275.simula(P, None, True, "giusto")
    E = s["E"]
    rg = E / np.concatenate([[1.0], E[:-1]]) - 1
    if CONTROLLA:
        vault.controlla_serie(pd.Series(rg, index=GIORNI), "giorni")
    return {"E": E, "Xh": np.asarray(s["Xh"]), "rg": rg, "eventi": s["eventi"]}


def misure(r):
    v = numeri(r["rg"])
    X = np.concatenate([[1.0], r["Xh"]])
    v["discesa_giorno"], v["discesa"] = v["discesa"], float((X / np.maximum.accumulate(X) - 1).min())
    v["stop"] = [str(pd.Timestamp(int(e["giorno"]) * 86400, unit="s").date()) for e in r["eventi"]]
    return v


def lordo_orario(P):
    """Nominale di F5 diviso il conto di F5, ora per ora (per la regola del margine)."""
    nom = np.zeros(ND * 24)
    for k in range(NS):
        C, w = P["C"][k], P["w"][k]
        V = 1 + (C - 1) @ w - P["sp_n"][k]
        nom[k * H:(k + 1) * H] = (C @ np.abs(w)) / V
    return nom


def con_crolli(P, corr, basso=None, alto=None):
    """Il periodo con una colonna in piu' di peso 1: 1 + guadagno dei crolli dall'inizio della settimana, in quota del conto di allora."""
    S = len(P["simboli"])
    c = corr.reshape(NS, H)
    lo, hi = (c if basso is None else basso.reshape(NS, H)), (c if alto is None else alto.reshape(NS, H))
    vive = [bool(c[k].any() or lo[k].any() or hi[k].any()) for k in range(NS)]
    piu = lambda M, x, k: np.column_stack([M, 1 + x[k]]) if vive[k] else M
    return {**P, "nz": [np.append(P["nz"][k], S) if vive[k] else P["nz"][k] for k in range(NS)], "C": [piu(P["C"][k], c, k) for k in range(NS)],
            "Lo": [piu(P["Lo"][k], lo, k) for k in range(NS)], "Hi": [piu(P["Hi"][k], hi, k) for k in range(NS)],
            "w": [np.append(P["w"][k], 1.0) if vive[k] else P["w"][k] for k in range(NS)], "lordo": np.asarray(P["lordo"]) + c[:, -1],
            "costo": np.append(P["costo"], 0.0), "simboli": list(P["simboli"]) + [CROLLI]}


def settimane_prima(cum):
    """Il guadagno dei crolli alla fine della settimana prima, ripetuto per ogni ora."""
    return np.repeat(np.concatenate([[0.0], cum[H - 1::H][:-1]]), H)


def blocchi_di(cr, eventi):
    off = (PRIMO - cr["G0"]) * M5
    out = []
    for e in eventi:
        h = (int(e["giorno"]) - PRIMO) * 24 + int(e["ora"])
        out.append((off + h * 12 + 12, off + int(e["riparte_periodo"]) * 7 * M5, h))
    return out


class Conto:
    def __init__(self, cx, cr):
        self.cx, self.cr = cx, cr
        self.mese = [str(pd.Timestamp(int(g) * 86400, unit="s").strftime("%Y-%m")) for g in GIORNI]
        self.ordinati = sorted(cr["cand"], key=lambda x: (x["t"], x["cl"] / x["L"], x["s"]))
        nomi = list(cx["ctx5"]["simboli"])
        veri = json.loads((QUI.parents[1] / "bot" / "portafoglio" / "filtri_conto_vero.json").read_text())["filtri"]
        self.minimi_usdt = np.array([float(veri.get(s, {}).get("valore_minimo", 5.0)) for s in nomi])
        self._rit, self._f5 = None, {}

    def f5(self, W, quota=1.0, rit=0, volte=1.0, minimo=None, apri=False):
        """F5 da sola nel conto. ``W``: pesi del lunedi' (tutte le righe, senza il 300%); ``quota``: 0,8 in B o la leva dei confronti."""
        X, st = minimi_sett(self.cx, W * quota, self.minimi_usdt, minimo)
        cx = self.cx
        if rit:
            if self._rit is None:
                self._rit = ritardato(cx, np.flatnonzero((W != 0).any(axis=0)))
            cx = self._rit
        P = periodi_f5(cx, X)
        if apri:                                                    # il conto che riparte da zero paga l'apertura della prima settimana
            P["sp_n"] = np.asarray(P["sp_n"]).copy()
            P["sp_n"][0] = P["apertura"](0)
        if volte != 1.0:
            ap = P["apertura"]
            P = {**P, "sp_n": np.asarray(P["sp_n"]) * volte, "apertura": lambda k, ap=ap: ap(k) * volte, "costo": P["costo"] * volte}
        r = corri(P)
        r.update(X=X[P["righe"]] * MM, P=P, ordini=st)
        return r

    def insieme(self, W, quota, q, rit=0, volte=1.0, minimo=None, apri=False, **opz):
        base = self.f5(W, quota, rit, volte, minimo, apri)
        if not q:
            return base
        opz.setdefault("volte", volte)
        opz.setdefault("delta", rit)
        cache, eventi, Xh, E = {}, base["eventi"], base["Xh"], base["E"]
        g = lordo_orario(base["P"])
        cum = np.zeros(ND * 24)
        for giro in range(40):
            E00 = np.concatenate([[1.0], E[:-1]])
            peso_f5 = np.maximum(Xh - (cum - settimane_prima(cum)), 0) / np.maximum(Xh, 1e-12)          # nominale di F5 diviso il conto intero
            stato = {"Eh": Xh, "E00": E00, "g": g * peso_f5, "blocchi": blocchi_di(self.cr, eventi), "ordini_tolti": []}
            for a, b, h in stato["blocchi"]:
                stato["g"][h + 1:(b - (PRIMO - self.cr["G0"]) * M5) // 12] = 0.0
            presi, conti = scegli(self.cr, self.ordinati, self.mese, stato, q, opz, cache)
            cum = cumulato(self.cr, presi, E00, q, rit)
            corr = (cum - settimane_prima(cum)) / np.repeat(E00[::7], H)
            P = con_crolli(base["P"], corr)
            r = corri(P)
            uguale = (np.abs(r["E"] / E - 1).max() < 1e-10 and [(e["giorno"], e["ora"]) for e in r["eventi"]] == [(e["giorno"], e["ora"]) for e in eventi])
            E, eventi, Xh = r["E"], r["eventi"], r["Xh"]
            if uguale:
                break
        assert uguale, "il conto non si assesta"
        oggi = np.diff(np.concatenate([[0.0], cum[23::24]])) / E00
        r.update(X=base["X"], P=P, base=base["P"], ordini=base["ordini"], presi=presi, conti=conti, cum=cum, corr=oggi, g=stato["g"], E00=E00, tolti=stato["ordini_tolti"], giri=giro + 1)
        return r


def scala(P, k):
    ap = P["apertura"]
    return {**P, "w": [w * k for w in P["w"]], "sp_n": np.asarray(P["sp_n"]) * k, "lordo": np.asarray(P["lordo"]) * k, "fund": np.asarray(P["fund"]) * k,
            "apertura": lambda i: ap(i) * k}


# ------------------------------------------------------------------ confronti
def carica(cartella):
    cx, sett, gior = m3.carica()
    cr = pickle.load(open(cartella / "crolli.pkl", "rb"))
    return cx, sett, cr, Conto(cx, cr), gior


def crolli_salvati():
    d = pd.read_csv(m348.RIS / "giorni_C.csv.gz").set_index("giorno")["netto"]
    return d.reindex(GIORNI).to_numpy()


def stessa_discesa(fai, voluta):
    """La quota piu' grande di F5TL (da 0,30 a 4/3 = 400%) la cui discesa oraria non e' peggiore di quella della versione."""
    for k in np.arange(400, 89, -1) / 300:
        r = fai(float(k))
        v = misure(r)
        if v["discesa"] >= voluta - 1e-12:
            return {"quota_di_F5TL": float(k), "lordo": float(3 * k), **v}, r
    return None, None


def passo_parita(cartella):
    RIS.mkdir(parents=True, exist_ok=True)
    cx, sett, cr, conto, gior = carica(cartella)
    cm = d275.commit()
    par = {}
    # 1. il motore dei crolli della 348
    salv = pd.read_csv(m348.RIS / "operazioni_C.csv.gz")
    n = pd.DataFrame(cr["ops"])
    gS = pd.read_csv(m348.RIS / "giorni_C.csv.gz")["netto"].to_numpy()
    gN = cr["E"][1:] / cr["E"][:-1] - 1
    par["crolli_348"] = {"operazioni": [len(n), len(salv)], "scarto_netto": float(np.abs(n["netto"].to_numpy() - salv["netto"].to_numpy()).max()) if len(n) == len(salv) else None,
                         "scarto_giorni": float(np.abs(gN - gS).max())}
    par["crolli_348"]["regge"] = bool(len(n) == len(salv) and par["crolli_348"]["scarto_netto"] < 1e-6 and par["crolli_348"]["scarto_giorni"] < 1e-9)
    # 2. la F5 ferma di questo programma, senza minimi e senza crolli, ridà la serie salvata di F5TL (giorno per giorno)
    s = m3.salvata("F5TL")["rendimento"].to_numpy()
    a = conto.f5(sett["F5TL"], minimo=np.zeros(sett["F5TL"].shape[1]))
    cf = float(np.prod(1 + s))
    par["F5TL_ferma"] = {"finale_rifatto": float(a["E"][-1]), "finale_salvato": cf, "scarto": float(abs(a["E"][-1] / cf - 1)), "scarto_giorno_massimo": float(np.abs(a["rg"] - s).max())}
    par["F5TL_ferma"]["regge"] = bool(par["F5TL_ferma"]["scarto"] < 1e-6 and par["F5TL_ferma"]["scarto_giorno_massimo"] < 1e-6)
    # 3a. una quota dei crolli quasi zero ridà il conto di F5TL
    a = conto.f5(sett["F5TL"])
    b = conto.insieme(sett["F5TL"], 1.0, 1e-12, margine=False, minimi=False)
    par["q_zero"] = {"scarto": float(np.abs(b["E"] / a["E"] - 1).max()), "entrate": len(b["presi"])}
    par["q_zero"]["regge"] = par["q_zero"]["scarto"] < 1e-6
    # 3b. il mio ciclo dei crolli, F5 a zero, quota 10% composta, senza margine, stop e minimi di moneta = le operazioni della 348
    ordinati, E_d, presi, cache = conto.ordinati, {}, [], {}
    G = cr["N"] // M5
    tot = np.zeros(G + 1)
    eq = np.full(G + 1, CAP)
    aperte, riposo, i = [], {}, 0
    netti = []
    for d in range(G):
        eq[d] = CAP + tot[d]
        while i < len(ordinati) and ordinati[i]["t"] < (d + 1) * M5:
            x = ordinati[i]
            i += 1
            s, t = x["s"], x["t"]
            if t <= riposo.get(s, -1):
                continue
            aperte = [u for u in aperte if u >= t]
            if len(aperte) >= POSTI:
                continue
            V = 0.10 * eq[d]
            r = unita(cr, x, V, minimi=True)
            if r is None:
                continue
            u2, percorso, _, _ = r
            netti.append(percorso[-1] * V)
            aperte.append(u2)
            riposo[s] = u2 + M5
            for dd in range(d + 1, G + 1):
                m = dd * M5 - 1
                tot[dd] += V * (percorso[m - t] if m < u2 else percorso[-1])
    eq[G] = CAP + tot[G]
    sc = float(np.abs(np.array(netti) - salv["netto"].to_numpy()).max()) if len(netti) == len(salv) else None
    par["ciclo_nuovo"] = {"operazioni": [len(netti), len(salv)], "scarto_netto": sc, "scarto_equity": float(np.abs(eq / cr["E"] - 1).max())}
    par["ciclo_nuovo"]["regge"] = bool(sc is not None and sc < 1e-6)
    (RIS / "parita.json").write_text(json.dumps(par, indent=1, default=d275.conv))
    for k, v in par.items():
        prove.registra(ID, f"controllo_parita_{k}_f5ferma", {"controllo": k, "f5": "ferma nella settimana", "periodo": "2021-01-04..2024-12-29"}, m3.SCALA, ND, v,
                       "regge" if v["regge"] else "NON regge", note="controllo, non variante", seme=m3.SEME, commit=cm)
        log(k, v)


# ------------------------------------------------------------------ passo 2: le versioni e i criteri
def orari(r):
    X = np.concatenate([[1.0], r["Xh"]])
    return X[1:] / X[:-1] - 1


def da_serie(rg, rh):
    E = np.cumprod(1 + rg)
    X = np.concatenate([[1.0], np.cumprod(1 + rh)])
    return {"annuo": float(E[-1] ** (365 / len(rg)) - 1), "discesa": float((X / np.maximum.accumulate(X) - 1).min())}


def senza_quattro_settimane(v, b):
    d = np.log1p(m3.settimanale(v["rg"])) - np.log1p(m3.settimanale(b["rg"]))
    i = int(np.argmax(np.convolve(d, np.ones(4), "valid")))
    tieni = np.ones(ND, bool)
    tieni[i * 7:(i + 4) * 7] = False
    ore_t = np.repeat(tieni, 24)
    x, y = da_serie(v["rg"][tieni], orari(v)[ore_t]), da_serie(b["rg"][tieni], orari(b)[ore_t])
    return {"regge": m3.criterio1(x, y), "dal": str(pd.Timestamp(int(LUNEDI[i]) * 86400, unit="s").date()), "versione": x, "F5TL": y}


def crolli_al_giorno(r):
    fine = r["corr"]
    return fine                                              # guadagno dei crolli del giorno, in quota del conto della mezzanotte


def senza_dieci_giorni(v, b):
    top = np.argsort(-crolli_al_giorno(v))[:10]
    rg, rh = v["rg"].copy(), orari(v).copy()
    bh = orari(b)
    for k in top:
        rg[k] = b["rg"][k]
        rh[k * 24:(k + 1) * 24] = bh[k * 24:(k + 1) * 24]
    x, y = da_serie(rg, rh), da_serie(b["rg"], bh)
    return {"regge": m3.criterio1(x, y), "giorni": [str(pd.Timestamp(int(GIORNI[k]) * 86400, unit="s").date()) for k in sorted(top)],
            "guadagno_dei_dieci": [float(crolli_al_giorno(v)[k]) for k in sorted(top)], "versione": x, "F5TL": y}


def nominale_crolli(cr, r, q):
    """Nominale dei crolli (moneta piu' copertura) diviso il conto, alla fine di ogni ora."""
    off = (PRIMO - cr["G0"]) * M5
    n = np.zeros(ND * 24)
    for o in r["presi"]:
        h0, h1 = (o["t"] - off) // 12, (o["u"] - off) // 12
        for h in range(h0, min(h1, ND * 24)):
            n[h] += q * r["E00"][o["d"]] * (cr["C"][o["s"]][off + h * 12 + 11] / o["L"] + o["cop"] * cr["C"][BTC][off + h * 12 + 11] / o["b0"])
    return n / r["Xh"]


def descrivi(cr, r, q):
    presi = r["presi"]
    nc = nominale_crolli(cr, r, q)
    tot = r["g"] + nc
    nomi = {s: j for j, s in enumerate(r["base"]["simboli"])}
    corto = [o for o in presi if o["s"] in nomi and r["X"][o["d"] // 7, nomi[o["s"]]] < 0]
    netti = np.array([o["percorso"][-1] * q * r["E00"][o["d"]] for o in presi])
    return {"entrate": len(presi), "per_anno": {a: int(sum(m3.ANNO[o["d"]] == a for o in presi)) for a in m3.ANNI},
            "non_fatte": r["conti"], "candele_con_ordini_tolti": int(sum(n < MONETE for _, n in r["tolti"])), "candele_guardate": len(r["tolti"]),
            "minimo_ordini_su": int(min((n for _, n in r["tolti"]), default=MONETE)),
            "coperte": int(sum(o["cop"] > 0 for o in presi)), "uscite": pd.Series([o["tipo"] for o in presi]).value_counts().to_dict(),
            "F5_venduta_sulla_stessa_moneta": len(corto), "lordo_massimo_orario": float(tot.max()), "ore_oltre_300": float((tot > 3.0 + 1e-9).mean()),
            "ore_oltre_il_margine_con_le_sole_posizioni": int((tot > LEVA + 1e-9).sum()), "somma_netto_su_conto_iniziale": float(netti.sum()), "giri": r["giri"]}


def giorni_peggiori(cr, r, q):
    off = (PRIMO - cr["G0"]) * M5
    out = []
    X = np.concatenate([[1.0], r["Xh"]])
    for k in np.argsort(r["rg"])[:10]:
        inizio = X[k * 24]
        peggio = float((X[k * 24 + 1:(k + 1) * 24 + 1] / inizio - 1).min())
        a, b = off + k * M5, off + (k + 1) * M5
        cinque = np.zeros(M5)
        for o in r["presi"]:
            if o["u"] < a or o["t"] >= b:
                continue
            peso = q * r["E00"][o["d"]]
            prima = o["percorso"][a - 1 - o["t"]] if o["t"] < a else 0.0
            m = np.arange(a, b)
            v = np.where(m < o["t"], 0.0, o["percorso"][np.clip(m - o["t"], 0, len(o["percorso"]) - 1)] - prima)
            cinque += peso * v
        out.append({"data": str(pd.Timestamp(int(GIORNI[k]) * 86400, unit="s").date()), "giorno": float(r["rg"][k]), "peggiore_ora": peggio,
                    "crolli_nel_giorno": float(r["corr"][k]), "crolli_peggior_momento_5m": float(cinque.min() / r["E00"][k])})
    return out


def passo_versioni(cartella):
    cm = d275.commit()
    par = json.loads((RIS / "parita.json").read_text())
    assert all(v["regge"] for v in par.values()), "parita' non passata"
    cx, sett, cr, conto, gior = carica(cartella)
    Wtl = sett["F5TL"]
    zero = np.zeros(Wtl.shape[1])
    Pa = conto.f5(Wtl, minimo=zero)["P"]
    confr = {"salvata": corri(Pa), "conto": conto.f5(Wtl)}
    assert np.abs(confr["salvata"]["rg"] - m3.salvata("F5TL")["rendimento"].to_numpy()).max() < 1e-6
    serie3 = pd.read_csv(m3.RIS / "giorni_strategie.csv.gz", index_col="giorno")
    assert serie3.shape[1] == 11 and np.array_equal(serie3.index.to_numpy(), GIORNI)
    serie12 = serie3.assign(crolli=crolli_salvati())
    ru = m3.parti_uguali(serie12)
    U = numeri(ru)
    r5050 = m3.parti_uguali(pd.DataFrame({"F5TL": confr["salvata"]["rg"], "crolli": crolli_salvati()}))
    res = {"commit": cm, "confronti": {"F5TL_salvata": misure(confr["salvata"]), "F5TL_nel_conto": misure(confr["conto"]), "parti_uguali_12": U,
                                       "F5TL_e_crolli_a_meta": numeri(r5050)}, "versioni": {}}
    for k, v in res["confronti"].items():
        log(k, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items() if a != "anni"}, {a: round(b, 3) for a, b in v["anni"].items()})
    colonne = {"F5TL_salvata": confr["salvata"]["rg"], "F5TL_nel_conto": confr["conto"]["rg"], "parti_uguali_12": ru}
    nuove, cand, corse = {}, {}, {}
    for n, (w5, q) in QB.items():
        r = corse[n] = conto.insieme(Wtl, w5, q)
        nuove[f"{n}_357"] = pd.Series(m3.settimanale(r["rg"]), index=LUNEDI)
        cand[f"{n}_357"] = {**te.numeri_settimana(nuove[f"{n}_357"]), "annuo": numeri(r["rg"])["annuo"], "per_anno": numeri(r["rg"])["anni"]}
        log(n, "fatto, giri", r["giri"])
    ex = ast.esame(nuove, cand)
    for n, (w5, q) in QB.items():
        r = corse[n]
        v = misure(r)
        dett, stessa = {}, {}
        for k, b in confr.items():
            B = misure(b)
            fai = (lambda z: corri(scala(Pa, z))) if k == "salvata" else (lambda z: conto.f5(Wtl, z))
            st, rs = stessa_discesa(fai, v["discesa"])
            stessa[k] = st
            if rs is not None:
                colonne[f"F5TL_{k}_stessa_discesa_{n}"] = rs["rg"]
            dett[k] = {"c1": m3.criterio1(v, B), "c3": bool(st is not None and v["annuo"] > st["annuo"]),
                       "senza_4_settimane": senza_quattro_settimane(r, b), "senza_10_giorni": senza_dieci_giorni(r, b)}
        B = misure(confr["conto"])
        anni = {a: v["anni"][a] - B["anni"][a] for a in m3.ANNI}
        e = ex["candidate"][f"{n}_357"]["in_vigore"]
        c = {"c1": all(d["c1"] for d in dett.values()), "c2": m3.criterio2(v, U), "c3": all(d["c3"] for d in dett.values()),
             "c4": bool(all(y > 0 for y in v["anni"].values()) and all(x >= -0.02 for x in anni.values())),
             "c5": bool(all(d["senza_4_settimane"]["regge"] and d["senza_10_giorni"]["regge"] for d in dett.values())),
             "c8": bool(e["esito"] == "PROMETTENTE")}
        servizio = {}
        def serv(nome, **kw):
            s = conto.insieme(Wtl, w5, q, **kw)
            servizio[nome] = {**misure(s), "entrate": len(s["presi"]), "coperte": int(sum(o["cop"] > 0 for o in s["presi"]))}
        serv("copertura_esatta", esatta=True)
        serv("tutti_i_riempimenti_della_decima", tutti=True)
        serv("senza_regola_del_margine", margine=False)
        serv("fino_a_20_posizioni", posti=20)
        res["versioni"][n] = {"quota_F5TL": w5, "quota_crolli": q, "misure": v, "criteri": c, "anni_meno_F5TL_nel_conto": anni, "contro_ogni_F5TL": dett,
                              "F5TL_alla_stessa_discesa": stessa, "esame": e, "descrizione": descrivi(cr, r, q), "giorni_peggiori": giorni_peggiori(cr, r, q),
                              "a_parte": servizio}
        colonne[n] = r["rg"]
        pd.DataFrame({"giorno": GIORNI, "rendimento": r["rg"], "capitale_fine_giorno": r["E"], "crolli": r["corr"]}).to_csv(RIS / f"giorni_{n}.csv.gz", index=False)
        w = pd.DataFrame({"lunedi": LUNEDI, "netto": m3.settimanale(r["rg"])})
        vault.controlla_serie(pd.Series(w["netto"].to_numpy(), index=LUNEDI), "settimane")
        w.to_csv(RIS / f"settimane_{n}.csv.gz", index=False)
        off = (PRIMO - cr["G0"]) * M5
        pd.DataFrame([{"giorno_uscita": int(cr["G0"] + o["u"] // M5), "moneta": o["s"], "candela_entrata": o["t"] - off, "candela_uscita": o["u"] - off, "tipo": o["tipo"],
                       "netto_su_posizione": float(o["percorso"][-1]), "copertura": o["cop"], "netto_sul_conto_iniziale": float(o["percorso"][-1] * q * r["E00"][o["d"]])}
                      for o in r["presi"]]).sort_values("giorno_uscita").to_csv(RIS / f"operazioni_{n}.csv.gz", index=False)
        log(n, c)
    # la stessa A con F5 con la tendenza e il tetto al 50% come base (quella del demo): di servizio
    Wtb = sett["F5TB"]
    res["a_parte_base_F5TB"] = {"F5TB_nel_conto": misure(conto.f5(Wtb)), "A_su_F5TB": misure(conto.insieme(Wtb, 1.0, QB["A"][1]))}
    pd.DataFrame(colonne, index=pd.Index(GIORNI, name="giorno")).to_csv(RIS / "giorni_confronti.csv.gz")
    (RIS / "riepilogo.json").write_text(json.dumps(res, indent=1, default=d275.conv))
    regole = {"A": "F5 tendenza solo sulle comprate 300% + crolli sopra, 1/30 del conto per posizione", "B": "F5TL x0,8 (240%) + crolli 2% per posizione"}
    for n, v in res["versioni"].items():
        primi = all(v["criteri"][k] for k in ("c1", "c2", "c3", "c4"))
        prove.registra(ID, n, {"versione": n, "regola": regole[n], "f5": "ferma nella settimana", "stop": 0.35, "leva": LEVA, "capitale": CAP, "periodo": "2021-01-04..2024-12-29"}, m3.SCALA, ND,
                       {"misure": v["misure"], "criteri": v["criteri"], "esame": v["esame"]},
                       "da completare (ritardo, spese, caso)" if primi and v["criteri"]["c5"] and v["criteri"]["c8"] else "non promettente", seme=m3.SEME, commit=cm)


# ------------------------------------------------------------------ passo 3: ritardo, spese doppie, caso (solo chi passa 1-4)
def prepara_ritardo(cartella):
    """Le stesse entrate con l'ordine agganciato al Bitcoin di una candela piu' vecchia."""
    vera = m348.candidati
    m348.candidati = lambda s, A, B, Bp, *a: vera(s, A, B, np.r_[np.nan, Bp[:-1]], *a)
    d = cartella / "ritardo"
    d.mkdir(exist_ok=True)
    prepara_crolli(d)


def da_completare(res):
    return [n for n, v in res["versioni"].items() if all(v["criteri"][k] for k in ("c1", "c2", "c3", "c4"))]


def contro(r, basi, fai):
    """Criteri 1 e 3 e anni positivi di una corsa contro le due F5TL."""
    v = misure(r)
    out = {"versione": v, "anni_positivi": bool(all(y > 0 for y in v["anni"].values()))}
    for k, b in basi.items():
        B = misure(b)
        st, _ = stessa_discesa(fai[k], v["discesa"])
        out[k] = {"F5TL": B, "c1": m3.criterio1(v, B), "F5TL_stessa_discesa": st, "c3": bool(st is not None and v["annuo"] > st["annuo"])}
    out["regge"] = bool(out["anni_positivi"] and all(out[k]["c1"] and out[k]["c3"] for k in basi))
    return out


def passo_robustezza(cartella):
    res = json.loads((RIS / "riepilogo.json").read_text())
    cx, sett, cr, conto, gior = carica(cartella)
    Wtl = sett["F5TL"]
    zero = np.zeros(Wtl.shape[1])
    crR = pickle.load(open(cartella / "ritardo" / "crolli.pkl", "rb"))
    contoR = Conto(cx, crR)
    Pa = conto.f5(Wtl, minimo=zero)["P"]
    Pa2 = conto.f5(Wtl, minimo=zero, volte=2.0)["P"]
    basi = {"salvata": corri(Pa), "conto": conto.f5(Wtl)}
    fai = {"salvata": lambda z: corri(scala(Pa, z)), "conto": lambda z: conto.f5(Wtl, z)}
    basi2 = {"salvata": corri(Pa2), "conto": conto.f5(Wtl, volte=2.0)}
    fai2 = {"salvata": lambda z: corri(scala(Pa2, z)), "conto": lambda z: conto.f5(Wtl, z, volte=2.0)}
    for n in da_completare(res):
        w5, q = QB[n]
        rit = contro(contoR.insieme(Wtl, w5, q, rit=1), basi, fai)
        log(n, "ritardo", rit["regge"])
        dop = contro(conto.insieme(Wtl, w5, q, volte=2.0), basi2, fai2)
        log(n, "spese doppie", dop["regge"])
        solo = {"F5_in_ritardo_soltanto": misure(conto.insieme(Wtl, w5, q, rit=1)), "crolli_in_ritardo_soltanto": misure(contoR.insieme(Wtl, w5, q)),
                "F5TL_nel_conto_in_ritardo": misure(conto.f5(Wtl, rit=1))}
        v = res["versioni"][n]
        v["ritardo"], v["spese_doppie"], v["ritardo_a_pezzi"] = rit, dop, solo
        v["criteri"]["c6"] = bool(rit["regge"] and dop["regge"])
    (RIS / "riepilogo.json").write_text(json.dumps(res, indent=1, default=d275.conv))


def passo_caso(cartella, da, a):
    """Estrazioni da ``da`` ad ``a``: le entrate della versione A, ognuna a un'ora a caso dello stesso mese su una moneta a caso dell'universo del mese."""
    cx, sett, cr, conto, gior = carica(cartella)
    w5, q = QB["A"]
    base = conto.f5(sett["F5TL"], w5)
    ops = pd.read_csv(RIS / "operazioni_A.csv.gz")
    pan = cx["pan"]
    off = (PRIMO - cr["G0"]) * 24                           # ore fra l'inizio delle candele dei crolli e l'inizio del conto
    ora0, NH = PRIMO * 24, ND * 24
    mesi = conto.mese
    ore_del = {m: (24 * mesi.index(m), 24 * (ND - mesi[::-1].index(m))) for m in dict.fromkeys(mesi)}
    prezzi, fondi = {}, {}

    def moneta(s):
        if s not in prezzi:
            o = vault.ore_sviluppo(s)["close"]
            prezzi[s] = o.reindex(np.arange(ora0, ora0 + NH)).to_numpy(float)
            x = m348.sc._regolamenti(m348.sc.simbolo_base(s, pan.get("rilanci"))[0], api=False)[0]
            h = x["ts"].to_numpy(np.int64) // 3_600_000 - ora0
            f = np.zeros(NH)
            k = (h >= 0) & (h < NH)
            np.add.at(f, h[k], x["tasso"].to_numpy(float)[k])
            fondi[s] = f
        return prezzi[s], fondi[s]

    righe = [(mesi[int(o.candela_entrata) // M5], max(1, int(np.ceil((o.candela_uscita - o.candela_entrata) / 12))), o.moneta, o.tipo == "limite") for o in ops.itertuples()]
    out = RIS / f"caso_A_{da:03d}.csv"
    fatte = []
    for i in range(da, a):
        rng = np.random.default_rng([m3.SEME, i])
        aperte = np.zeros(NH + 400, int)
        estratte = []
        for mese, n, _, limite in righe:
            x0, x1 = ore_del[mese]
            for _t in range(1000):
                s = cr["u"][mese][rng.integers(len(cr["u"][mese]))]
                h = int(rng.integers(x0, x1))
                fine = min(h + n, NH - 1)
                c, f = moneta(s)
                if fine <= h or not np.isfinite(c[h]) or not np.isfinite(c[fine]) or aperte[h:fine].max() >= POSTI:
                    continue
                break
            else:
                raise RuntimeError("nessuna estrazione possibile")
            aperte[h:fine] += 1
            tratto = pd.Series(c[h:fine + 1]).ffill().to_numpy()
            fnd = np.concatenate([[0.0], np.cumsum(-f[h + 1:fine + 1] * tratto[1:] / tratto[0])])
            percorso = tratto / tratto[0] - 1 - LIM + fnd
            percorso[-1] -= tratto[-1] / tratto[0] * (LIM if limite else MKT + m348.scarto(s))
            estratte.append((h, fine, percorso))
        E, eventi = base["E"], base["eventi"]
        for giro in range(30):
            E00 = np.concatenate([[1.0], E[:-1]])
            fermi = [((int(e["giorno"]) - PRIMO) * 24 + int(e["ora"]), int(e["riparte_periodo"]) * H) for e in eventi]
            cum = np.zeros(NH)
            for h, fine, percorso in estratte:
                if any(s0 < h < s1 for s0, s1 in fermi):
                    continue
                stop = next((s0 for s0, _ in fermi if h <= s0 < fine), None)
                if stop is not None:
                    percorso, fine = percorso[:stop - h + 1].copy(), stop
                    percorso[-1] -= MKT + 0.0002
                peso = q * E00[h // 24]
                cum[h:fine] += peso * percorso[:fine - h]
                cum[fine:] += peso * percorso[-1]
            r = corri(con_crolli(base["P"], (cum - settimane_prima(cum)) / np.repeat(E00[::7], H)))
            uguale = np.abs(r["E"] / E - 1).max() < 1e-7 and len(r["eventi"]) == len(eventi)
            E, eventi = r["E"], r["eventi"]
            if uguale:
                break
        assert uguale
        v = misure(r)
        fatte.append({"i": i, "sharpe": v["sharpe"], "annuo": v["annuo"], "discesa": v["discesa"]})
        pd.DataFrame(fatte).to_csv(out, index=False)
    log("caso", da, a, "fatto")


def passo_chiudi(cartella):
    cm = d275.commit()
    res = json.loads((RIS / "riepilogo.json").read_text())
    v = res["versioni"]["A"]
    pezzi = sorted(RIS.glob("caso_A_*.csv"))
    d = pd.concat([pd.read_csv(f) for f in pezzi]).sort_values("i")
    assert len(d) == m3.N_CASO and d["i"].nunique() == m3.N_CASO
    d.to_csv(RIS / "caso_A.csv", index=False)
    for f in pezzi:
        f.unlink()
    p = float((d["sharpe"] < v["misure"]["sharpe"]).mean())
    v["caso"] = {"percentile": p, "sharpe_mediano": float(d["sharpe"].median()), "sharpe_95": float(d["sharpe"].quantile(0.95)), "annuo_mediano": float(d["annuo"].median()),
                 "discesa_mediana": float(d["discesa"].median())}
    v["criteri"]["c7"] = bool(p >= 0.95)
    res["passano"] = [n for n in "AB" if all(res["versioni"][n]["criteri"].get(k, False) for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"))]
    res["proposta"] = res["passano"][0] if res["passano"] else None
    (RIS / "riepilogo.json").write_text(json.dumps(res, indent=1, default=d275.conv))
    prove.registra(ID, "A", {"versione": "A", "f5": "ferma nella settimana", "regola": "F5 tendenza solo sulle comprate 300% + crolli sopra, 1/30 del conto per posizione", "stop": 0.35, "leva": LEVA, "capitale": CAP,
                             "periodo": "2021-01-04..2024-12-29", "completa": True}, m3.SCALA, ND,
                   {"misure": v["misure"], "criteri": v["criteri"], "caso": v["caso"], "esame": v["esame"]}, "promettente" if "A" in res["passano"] else "non promettente",
                   note="riga finale: ritardo, spese doppie e caso", seme=m3.SEME, commit=cm)
    log("passano", res["passano"], v["caso"], v["criteri"])


# ------------------------------------------------------------------ di fianco: ogni 5 minuti e stop al minuto (informano soltanto)
def cinque_del_conto(cr, r, q):
    """Il guadagno cumulato dei crolli a ogni candela da 5 minuti (unita': conto iniziale = 1)."""
    off, n5 = (PRIMO - cr["G0"]) * M5, ND * M5
    c = np.zeros(n5)
    for o in r["presi"]:
        peso, a, b = q * r["E00"][o["d"]], o["t"] - off, o["u"] - off
        c[a:min(b, n5)] += peso * o["percorso"][:min(b, n5) - a]
        if b < n5:
            c[b:] += peso * o["percorso"][-1]
    return c


def passo_cinque(cartella):
    """`cinque_minuti.json`: il conto con F5 al valore dell'ora prima e i crolli candela per candela."""
    cx, sett, cr, conto, gior = carica(cartella)
    out = {}
    for n, (w5, q) in QB.items():
        r = conto.insieme(sett["F5TL"], w5, q)
        c = cinque_del_conto(cr, r, q)
        ore = c[11::12]
        prima = np.concatenate([[1.0], r["Xh"][:-1]])
        serie = np.concatenate([[1.0], np.repeat(prima, 12) + c - np.repeat(np.concatenate([[0.0], ore[:-1]]), 12)])
        serie[12::12] = r["Xh"]
        dd = serie / np.maximum.accumulate(serie) - 1
        k = int(dd.argmin())
        giorno = (c - np.repeat(np.concatenate([[0.0], c[M5 - 1::M5][:-1]]), M5)) / np.repeat(r["E00"], M5)
        j = int(giorno.argmin())
        ora = lambda x: str(pd.Timestamp(PRIMO * 86400 + x * 300, unit="s"))
        out[n] = {"discesa_5m": float(dd[k]), "quando": ora(k - 1), "crolli_peggior_momento_del_giorno": float(giorno[j]), "quando_crolli": ora(j)}
    (RIS / "cinque_minuti.json").write_text(json.dumps(out, indent=1))
    log(out)


class MarkInCasa(d282.Mark):
    """Solo i minuti del mark gia' in casa (nessuno scaricamento), piu' la colonna dei crolli al posto del mark di una moneta."""

    def __init__(self):
        super().__init__()
        self.crolli, self.senza = None, set()

    def _scarica(self, simb, data):
        for suf in (".npz", ".mese.npz"):
            f = d282.MARK / f"{simb}-1m-{data}{suf}"
            if f.exists():
                z = np.load(f)
                return float(z["o0"]), z["c"]
        self.senza.add((simb, data))
        return None

    def leggi(self, simb, giorno):
        if simb != CROLLI:
            return super().leggi(simb, giorno)
        k, d = divmod(int(giorno) - PRIMO, 7)
        c5, E00 = self.crolli
        prima = c5[k * 7 * M5 - 1] if k else 0.0
        rel = 1 + (c5[k * 7 * M5:(k + 1) * 7 * M5] - prima) / E00[k * 7]
        A = rel[d * M5 - 1] if d else 1.0
        return float(A), np.repeat(rel[d * M5:(d + 1) * M5], 5)            # il motore fa A * chiusure / primo valore


def passo_minuto(cartella):
    """Lo stesso conto con lo stop al minuto (`duecentottantaduesima.simula_m`); i crolli si chiudono alla fine dell'ora dello stop."""
    cm = d275.commit()
    cx, sett, cr, conto, gior = carica(cartella)
    d282.MAX_GIORNI, d282.MAX_FILE = 2000, 200000                            # qui non si scarica niente
    mark = MarkInCasa()
    out = {}

    def fai(P):
        s = d282.simula_m(P, "minuto", mark)
        E = s["E"]
        st = s["stat"]
        r = {"E": E, "Xh": s["Xh"], "rg": E / np.concatenate([[1.0], E[:-1]]) - 1, "eventi": s["eventi"]}
        vault.controlla_serie(pd.Series(r["rg"], index=GIORNI), "giorni")
        punti = [np.concatenate([[1.0], s["Xh"]])]
        pos = 0
        pezzi = []
        for k, d in sorted(s["seg"]):
            a = k * H + 24 * d
            pezzi += [s["Xh"][pos:a], s["seg"][(k, d)]]
            pos = a + 24
        X = np.concatenate([[1.0], *pezzi, s["Xh"][pos:]])
        v = misure(r)
        v["discesa_al_minuto"] = float((X / np.maximum.accumulate(X) - 1).min())
        v["minuti_dello_stop"] = [f"{pd.Timestamp(int(e['giorno']) * 86400, unit='s').date()} {e['ora']:02d}:{e['minuto'] or 0:02d}" for e in s["eventi"]]
        v["giorni_letti"], v["giorni_non_letti"] = st["giorni_letti"], len(st["giorni_non_letti_per_monete_mancanti"])
        return r, v

    for nome, (w5, q) in {"F5TL_da_sola": (1.0, 0), **QB}.items():
        base = conto.f5(sett["F5TL"], w5)
        if not q:
            out[nome] = fai(base["P"])[1]
        else:
            r = conto.insieme(sett["F5TL"], w5, q)
            eventi, conto.E_noto = r["eventi"], r
            for giro in range(6):
                presi_r = conto_con_stop(conto, sett["F5TL"], w5, q, eventi)
                c5 = cinque_del_conto(cr, presi_r, q)
                mark.crolli = (c5, presi_r["E00"])
                ore = c5.reshape(-1, 12)
                prima = settimane_prima(c5[11::12])
                E0 = np.repeat(presi_r["E00"][::7], H)
                P = con_crolli(base["P"], (c5[11::12] - prima) / E0, (ore.min(axis=1) - prima) / E0, (ore.max(axis=1) - prima) / E0)
                nuovo, v = fai(P)
                uguale = [(e["giorno"], e["ora"]) for e in nuovo["eventi"]] == [(e["giorno"], e["ora"]) for e in eventi] and np.abs(nuovo["E"] / presi_r["Eprima"] - 1).max() < 1e-6
                eventi = nuovo["eventi"]
                conto.E_noto = nuovo
                if uguale:
                    break
            v["si_assesta"] = bool(uguale)
            conto.E_noto = None
            out[nome] = v
        log(nome, {k: out[nome][k] for k in ("annuo", "discesa", "discesa_al_minuto", "minuti_dello_stop", "giorni_letti", "giorni_non_letti")})
    out["monete_giorno_senza_mark"] = len(mark.senza)
    (RIS / "stop_al_minuto.json").write_text(json.dumps(out, indent=1, default=d275.conv))
    for n in QB:
        prove.registra(ID, f"{n}_stop_al_minuto", {"versione": n, "f5": "ferma nella settimana", "stop_controllo": "minuto"}, m3.SCALA, ND,
                       {k: out[n][k] for k in ("annuo", "discesa_al_minuto", "minuti_dello_stop", "giorni_non_letti")}, "informa soltanto", note="di fianco, non e' una versione",
                       seme=m3.SEME, commit=cm)


def conto_con_stop(conto, W, w5, q, eventi):
    """Le entrate e il percorso dei crolli per stop dati (di quelli al minuto): conto di F5, stop gia' noti."""
    base = conto.f5(W, w5)
    prec = getattr(conto, "E_noto", None)
    E, Xh = (prec["E"], prec["Xh"]) if prec else (base["E"], base["Xh"])
    g = lordo_orario(base["P"])
    cache, cum = {}, np.zeros(ND * 24)
    for _ in range(3):
        E00 = np.concatenate([[1.0], E[:-1]])
        peso = np.maximum(Xh - (cum - settimane_prima(cum)), 0) / np.maximum(Xh, 1e-12)
        stato = {"Eh": Xh, "E00": E00, "g": g * peso, "blocchi": blocchi_di(conto.cr, eventi), "ordini_tolti": []}
        for a, b, h in stato["blocchi"]:
            stato["g"][h + 1:(b - (PRIMO - conto.cr["G0"]) * M5) // 12] = 0.0
        presi, _c = scegli(conto.cr, conto.ordinati, conto.mese, stato, q, {}, cache)
        cum = cumulato(conto.cr, presi, E00, q)
    return {"presi": presi, "E00": E00, "Eprima": E}


if __name__ == "__main__":
    passo, cart = sys.argv[1], Path(sys.argv[2])
    if passo == "prepara":
        prepara_crolli(cart)
    elif passo == "parita":
        passo_parita(cart)
    elif passo == "versioni":
        passo_versioni(cart)
    elif passo == "prepara_ritardo":
        prepara_ritardo(cart)
    elif passo == "robustezza":
        passo_robustezza(cart)
    elif passo == "minuto":
        passo_minuto(cart)
    elif passo == "cinque":
        passo_cinque(cart)
    elif passo == "caso":
        passo_caso(cart, int(sys.argv[3]), int(sys.argv[4]))
    else:
        passo_chiudi(cart)
