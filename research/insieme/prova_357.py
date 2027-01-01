"""Prova 357: i crolli (prova 348 C) sopra F5 con la tendenza solo sulle comprate, un conto solo (PROVA_357.md, con «Chiuso prima del calcolo»). Solo 2021-2024.

Uso (dalla radice del repo):  python3 -m research.insieme.prova_357 prepara <cartella temporanea> | parita <cartella> | versioni <cartella> [A|B]
prepara: le entrate possibili dei crolli (motore della 348, candele a 5 minuti gia' in casa: se ne manca una ci si ferma) in un file temporaneo."""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.insieme import prova_323 as m3
from research.insieme import prova_324 as m4
from research.programma6 import asticella as ast, terza as te
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import trecentoquarantottesima as m348
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_357"
ID = "trecentocinquantasettesima"
ND, GIORNI, PRIMO, LUNEDI, CAP = m3.ND, m3.GIORNI, m3.PRIMO, m3.LUNEDI, m3.CAPITALE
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
        if len(aperte) >= POSTI and not (opz.get("tutti") and decima.get(t)):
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
                libero = LEVA - g - ncr - (ordine * (POSTI - len(aperte)) if possibile else 0.0)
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
        if len(aperte) == POSTI:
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


# ------------------------------------------------------------------ il conto: F5 con il motore orario, i crolli come correzione
def corri(P):
    s = d275.simula(P, None, True, "giusto")
    E = s["E"]
    rg = E / np.concatenate([[1.0], E[:-1]]) - 1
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
    H = P["H"]
    nom = np.zeros(ND * 24)
    for k in range(P["n"]):
        sp = P["sp_n"][k]
        C, w = P["C"][k], P["w"][k]
        V = 1 + (C - 1) @ w - sp
        nom[k * H:(k + 1) * H] = (C @ np.abs(w)) / V
    return nom


def blocchi_di(cr, eventi):
    off = (PRIMO - cr["G0"]) * M5
    out = []
    for e in eventi:
        h = (int(e["giorno"]) - PRIMO) * 24 + int(e["ora"])
        P_giorni = int(e["riparte_periodo"])                   # periodo giornaliero = giorno
        out.append((off + h * 12 + 12, off + P_giorni * M5, h))
    return out


class Conto:
    def __init__(self, dati, cr):
        self.dati, self.cr = dati, cr
        self.mese = [str(pd.Timestamp(int(g) * 86400, unit="s").strftime("%Y-%m")) for g in GIORNI]
        self.ordinati = sorted(cr["cand"], key=lambda x: (x["t"], x["cl"] / x["L"], x["s"]))

    def f5(self, W, delta=0, volte=1.0, minimo=None):
        """F5 da sola nel conto (Wtl gia' moltiplicato per la sua quota); i minimi come a 1.000 USDT."""
        X, st = m4.minimi(self.dati, W, delta, minimo)
        P = self.dati.periodi(X, delta, volte)
        r = corri(P)
        r.update(X=X, P=P, ordini=st)
        return r

    def insieme(self, W, q, delta=0, volte=1.0, minimo=None, **opz):
        base = self.f5(W, delta, volte, minimo)
        if not q:
            return base
        X = base["X"]
        opz.setdefault("volte", volte)
        opz.setdefault("delta", delta)
        cache, eventi, Xh = {}, base["eventi"], base["Xh"]
        E = base["E"]
        g = lordo_orario(base["P"])
        cum = np.zeros(ND * 24)
        for giro in range(40):
            E00 = np.concatenate([[1.0], E[:-1]])
            prima_h = np.repeat(np.concatenate([[0.0], cum[23::24][:-1]]), 24)
            peso_f5 = np.maximum(Xh - (cum - prima_h), 0) / np.maximum(Xh, 1e-12)          # F5 sul conto di tutti: nominale diviso il conto intero
            stato = {"Eh": Xh, "E00": E00, "g": g * peso_f5, "blocchi": blocchi_di(self.cr, eventi), "ordini_tolti": []}
            for a, b, h in stato["blocchi"]:
                stato["g"][h + 1:(b - (PRIMO - self.cr["G0"]) * M5) // 12] = 0.0
            presi, conti = scegli(self.cr, self.ordinati, self.mese, stato, q, opz, cache)
            cum = cumulato(self.cr, presi, E00, q, delta)
            prima = np.concatenate([[0.0], cum[23::24][:-1]])
            corr = (cum.reshape(ND, 24) - prima[:, None]) / E00[:, None]
            P = self.dati.periodi(X, delta, volte, corr=corr)
            r = corri(P)
            uguale = (np.abs(r["E"] / E - 1).max() < 1e-10 and [(e["giorno"], e["ora"]) for e in r["eventi"]] == [(e["giorno"], e["ora"]) for e in eventi])
            E, eventi, Xh = r["E"], r["eventi"], r["Xh"]
            if uguale:
                break
        assert uguale, "il conto non si assesta"
        r.update(X=X, P=P, ordini=base["ordini"], presi=presi, conti=conti, corr=corr, g=stato["g"], E00=E00, tolti=stato["ordini_tolti"], giri=giro + 1)
        return r


# ------------------------------------------------------------------ confronti
def carica(cartella):
    cx, sett, gior = m3.carica()
    usate = set(np.flatnonzero((sett["F5TL"] != 0).any(axis=0)).tolist()) | set(np.flatnonzero((sett["F5TB"] != 0).any(axis=0)).tolist())
    usate.add(list(cx["pan"]["simboli"]).index("BTCUSDT"))
    dati = m3.Dati(cx, sorted(usate))
    log("monete di F5", len(usate), "senza candele", sum(dati.h[j] is None for j in usate))
    cr = pickle.load(open(cartella / "crolli.pkl", "rb"))
    return cx, sett, gior, dati, cr, Conto(dati, cr)


def crolli_salvati():
    d = pd.read_csv(m348.RIS / "giorni_C.csv.gz").set_index("giorno")["netto"]
    return d.reindex(GIORNI).to_numpy()


def scala(P, k):
    ap = P["apertura"]
    return {**P, "w": [w * k for w in P["w"]], "sp_n": np.asarray(P["sp_n"]) * k, "lordo": np.asarray(P["lordo"]) * k, "fund": np.asarray(P["fund"]) * k,
            "apertura": lambda i: ap(i) * k}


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
    cx, sett, gior, dati, cr, conto = carica(cartella)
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
    # 2. F5TL da sola
    _, E, _ = m3.motore_proprio(cx, "F5TL", sett, gior)
    cf = float(np.prod(1 + m3.salvata("F5TL")["rendimento"].to_numpy()))
    par["F5TL"] = {"finale_rifatto": float(E[-1]), "finale_salvato": cf, "scarto": float(abs(E[-1] / cf - 1))}
    par["F5TL"]["regge"] = par["F5TL"]["scarto"] <= 0.01
    # 3a. q = 0 ridà il conto di F5TL
    Wtl = m4.sett_giorni(cx, sett["F5TL"])
    a = conto.f5(Wtl)
    b = conto.insieme(Wtl, 1e-12, margine=False)
    par["q_zero"] = {"scarto": float(np.abs(b["E"] / a["E"] - 1).max())}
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
        prove.registra(ID, f"controllo_parita_{k}", {"controllo": k, "periodo": "2021-01-04..2024-12-29"}, m3.SCALA, ND, v,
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
    fine = r["corr"][:, 23]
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


def descrivi(cr, dati, r, q):
    presi = r["presi"]
    nc = nominale_crolli(cr, r, q)
    tot = r["g"] + nc
    corto = [o for o in presi if r["X"][o["d"], dati.sim.index(o["s"])] < 0] if all(o["s"] in dati.sim for o in presi) else []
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
                    "crolli_nel_giorno": float(r["corr"][k, 23]), "crolli_peggior_momento_5m": float(cinque.min() / r["E00"][k])})
    return out


def passo_versioni(cartella):
    cm = d275.commit()
    par = json.loads((RIS / "parita.json").read_text())
    assert all(v["regge"] for v in par.values()), "parita' non passata"
    cx, sett, gior, dati, cr, conto = carica(cartella)
    Wtl = m4.sett_giorni(cx, sett["F5TL"])
    _, _, Pa = m3.motore_proprio(cx, "F5TL", sett, gior)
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
        r = corse[n] = conto.insieme(Wtl * w5, q)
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
            fai = (lambda z: corri(scala(Pa, z))) if k == "salvata" else (lambda z: conto.f5(Wtl * z))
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
            s = conto.insieme(Wtl * w5, q, **kw)
            servizio[nome] = {**misure(s), "entrate": len(s["presi"]), "coperte": int(sum(o["cop"] > 0 for o in s["presi"]))}
        serv("copertura_esatta", esatta=True)
        serv("tutti_i_riempimenti_della_decima", tutti=True)
        serv("senza_regola_del_margine", margine=False)
        res["versioni"][n] = {"quota_F5TL": w5, "quota_crolli": q, "misure": v, "criteri": c, "anni_meno_F5TL_nel_conto": anni, "contro_ogni_F5TL": dett,
                              "F5TL_alla_stessa_discesa": stessa, "esame": e, "descrizione": descrivi(cr, dati, r, q), "giorni_peggiori": giorni_peggiori(cr, r, q),
                              "a_parte": servizio}
        colonne[n] = r["rg"]
        pd.DataFrame({"giorno": GIORNI, "rendimento": r["rg"], "capitale_fine_giorno": r["E"], "crolli": r["corr"][:, 23]}).to_csv(RIS / f"giorni_{n}.csv.gz", index=False)
        w = pd.DataFrame({"lunedi": LUNEDI, "netto": m3.settimanale(r["rg"])})
        vault.controlla_serie(pd.Series(w["netto"].to_numpy(), index=LUNEDI), "settimane")
        w.to_csv(RIS / f"settimane_{n}.csv.gz", index=False)
        off = (PRIMO - cr["G0"]) * M5
        pd.DataFrame([{"giorno_uscita": int(cr["G0"] + o["u"] // M5), "moneta": o["s"], "candela_entrata": o["t"] - off, "candela_uscita": o["u"] - off, "tipo": o["tipo"],
                       "netto_su_posizione": float(o["percorso"][-1]), "copertura": o["cop"], "netto_sul_conto_iniziale": float(o["percorso"][-1] * q * r["E00"][o["d"]])}
                      for o in r["presi"]]).sort_values("giorno_uscita").to_csv(RIS / f"operazioni_{n}.csv.gz", index=False)
        log(n, c)
    # la stessa A con F5 con la tendenza e il tetto al 50% come base (quella del demo): di servizio
    Wtb = m4.sett_giorni(cx, sett["F5TB"])
    res["a_parte_base_F5TB"] = {"F5TB_nel_conto": misure(conto.f5(Wtb)), "A_su_F5TB": misure(conto.insieme(Wtb, QB["A"][1]))}
    pd.DataFrame(colonne, index=pd.Index(GIORNI, name="giorno")).to_csv(RIS / "giorni_confronti.csv.gz")
    (RIS / "riepilogo.json").write_text(json.dumps(res, indent=1, default=d275.conv))
    regole = {"A": "F5 tendenza solo sulle comprate 300% + crolli sopra, 1/30 del conto per posizione", "B": "F5TL x0,8 (240%) + crolli 2% per posizione"}
    for n, v in res["versioni"].items():
        primi = all(v["criteri"][k] for k in ("c1", "c2", "c3", "c4"))
        prove.registra(ID, n, {"versione": n, "regola": regole[n], "stop": 0.35, "leva": LEVA, "capitale": CAP, "periodo": "2021-01-04..2024-12-29"}, m3.SCALA, ND,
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
    cx, sett, gior, dati, cr, conto = carica(cartella)
    Wtl = m4.sett_giorni(cx, sett["F5TL"])
    crR = pickle.load(open(cartella / "ritardo" / "crolli.pkl", "rb"))
    contoR = Conto(dati, crR)
    _, _, Pa = m3.motore_proprio(cx, "F5TL", sett, gior)
    _, _, Pa2 = m3.motore_proprio(cx, "F5TL", sett, gior, volte=2.0)
    basi = {"salvata": corri(Pa), "conto": conto.f5(Wtl)}
    fai = {"salvata": lambda z: corri(scala(Pa, z)), "conto": lambda z: conto.f5(Wtl * z)}
    basi2 = {"salvata": corri(Pa2), "conto": conto.f5(Wtl, volte=2.0)}
    fai2 = {"salvata": lambda z: corri(scala(Pa2, z)), "conto": lambda z: conto.f5(Wtl * z, volte=2.0)}
    for n in da_completare(res):
        w5, q = QB[n]
        rit = contro(contoR.insieme(Wtl * w5, q, delta=1), basi, fai)
        log(n, "ritardo", rit["regge"])
        dop = contro(conto.insieme(Wtl * w5, q, volte=2.0), basi2, fai2)
        log(n, "spese doppie", dop["regge"])
        solo = {"F5_in_ritardo_soltanto": misure(conto.insieme(Wtl * w5, q, delta=1)), "crolli_in_ritardo_soltanto": misure(contoR.insieme(Wtl * w5, q)),
                "F5TL_nel_conto_in_ritardo": misure(conto.f5(Wtl, delta=1))}
        v = res["versioni"][n]
        v["ritardo"], v["spese_doppie"], v["ritardo_a_pezzi"] = rit, dop, solo
        v["criteri"]["c6"] = bool(rit["regge"] and dop["regge"])
    (RIS / "riepilogo.json").write_text(json.dumps(res, indent=1, default=d275.conv))


def passo_caso(cartella, da, a):
    """Estrazioni da ``da`` ad ``a``: le entrate della versione A, ognuna a un'ora a caso dello stesso mese su una moneta a caso dell'universo del mese."""
    cx, sett, gior, dati, cr, conto = carica(cartella)
    w5, q = QB["A"]
    base = conto.f5(m4.sett_giorni(cx, sett["F5TL"]) * w5)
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
            fermi = [((int(e["giorno"]) - PRIMO) * 24 + int(e["ora"]), int(e["riparte_periodo"]) * 24) for e in eventi]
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
            prima = np.concatenate([[0.0], cum[23::24][:-1]])
            r = corri(dati.periodi(base["X"], corr=(cum.reshape(ND, 24) - prima[:, None]) / E00[:, None]))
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
    prove.registra(ID, "A", {"versione": "A", "regola": "F5 tendenza solo sulle comprate 300% + crolli sopra, 1/30 del conto per posizione", "stop": 0.35, "leva": LEVA, "capitale": CAP,
                             "periodo": "2021-01-04..2024-12-29", "completa": True}, m3.SCALA, ND,
                   {"misure": v["misure"], "criteri": v["criteri"], "caso": v["caso"], "esame": v["esame"]}, "promettente" if "A" in res["passano"] else "non promettente",
                   note="riga finale: ritardo, spese doppie e caso", seme=m3.SEME, commit=cm)
    log("passano", res["passano"], v["caso"], v["criteri"])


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
    elif passo == "caso":
        passo_caso(cart, int(sys.argv[3]), int(sys.argv[4]))
    else:
        passo_chiudi(cart)
