"""Il confronto per il conto vero di gennaio (allocazione/CONFRONTO_GENNAIO.md, regole 0c25f22).

Sei conti al 300% nel motore orario delle prove 257 e 258, con lo stop del conto vero (-35% dal massimo): F5, G1, G11, G1 neutra da sole;
F5 e G11 meta' e meta'; le quattro un quarto a testa. Periodi: sviluppo (4 gen 2021 - 29 dic 2024), periodo chiuso gia' aperto per la prova 258
(30 dic 2024 - 6 dic 2026) e il totale (le due serie in fila).
Le quattro da sole si calcolano con `simula2` (le basi gia' salvate); le miscele con `conto` (un conto solo diviso in parti, stop sul conto intero);
`conto` con una parte sola e' controllato contro `simula2`.

Uso (dalla radice del repo):  python3 -m allocazione.confronto_gennaio
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as m7
from research.programma7 import duecentocinquantottesima as m8
from research.programma7 import duecentocinquantottesima_chiuso as ch

QUI = Path(__file__).resolve().parent
OUT = QUI / "confronto_gennaio"
RIS7 = m7.RIS
RIS8 = m8.RIS
SOGLIA_STOP = m7.SOGLIA_STOP
lun_ok = m7.lun_ok
COSTO_QUOTE = 0.0007
MINIMO_USDT = 5.0
STRAT = ("F5", "G1", "G11", "G1N")
CONTI = {
    "F5": {"F5": 1.0}, "G1": {"G1": 1.0}, "G11": {"G11": 1.0}, "G1N": {"G1N": 1.0},
    "F5_G11": {"F5": 0.5, "G11": 0.5},
    "quattro": {"F5": 0.25, "G1": 0.25, "G11": 0.25, "G1N": 0.25},
}


class Tab:
    """Valori orari e passi di una strategia, per periodo (giorno per G1, G11, G1N; settimana per F5)."""

    def __init__(self, P):
        self.P = P
        self.H, self.n = P["H"], P["n"]
        self.ND = self.H // 24
        self.cache = {}

    def v(self, k, riapre):
        key = (k, riapre)
        if key not in self.cache:
            P = self.P
            sp = P["apertura"](k) if riapre else P["sp_n"][k]
            V = 1 + (P["C"][k] - 1) @ P["w"][k] - sp
            r = P["lordo"][k] - sp - P["fund"][k]
            self.cache[key] = (V, r)
        return self.cache[key]

    def chius(self, k):
        key = ("ch", k)
        if key not in self.cache:
            P = self.P
            self.cache[key] = (np.abs(P["w"][k])[None, :] * P["C"][k] * P["costo"][P["nz"][k]][None, :]).sum(axis=1)
        return self.cache[key]

    def ucap(self, k0):
        """Capitale unitario all'inizio di ogni periodo, partendo da 1 al periodo k0 (k0 = 0: spese normali; k0 > 0: riapertura con spese piene)."""
        u = np.ones(self.n + 1)
        for k in range(k0, self.n):
            _, r = self.v(k, k > 0 and k == k0)
            u[k + 1] = u[k] * (1 + r)
        return u


def conto(tabs, quote, giorni):
    """Un conto solo diviso in parti (quote fisse riportate ogni lunedi'), stop sul conto intero alle chiusure orarie che chiude tutte le parti."""
    parti = list(quote)
    nd = len(giorni)
    nsett = nd // 7
    cap, massimo, cap_fase = 1.0, 1.0, 1.0
    fuori_fino = -1
    E = np.zeros(nd)
    Xh = np.zeros(nd * 24)
    eventi = []
    costo_rib = 0.0
    first = True
    c, U, Eu0, K0 = {}, {}, {}, {}
    ore = np.arange(24)
    for w in range(nsett):
        d0 = 7 * w
        if w < fuori_fino:
            E[d0:d0 + 7] = cap
            Xh[d0 * 24:(d0 + 7) * 24] = cap
            continue
        if w == fuori_fino or first:
            cap_fase, massimo = cap, cap
            for i in parti:
                c[i] = quote[i] * cap
                K0[i] = w if tabs[i].ND == 7 else d0
                U[i] = tabs[i].ucap(K0[i])
            first = False
        else:
            tot = sum(c.values())
            delta = sum(abs(c[i] / tot - quote[i]) for i in parti)
            cap = tot * (1 - COSTO_QUOTE * delta)
            costo_rib += COSTO_QUOTE * delta
            for i in parti:
                c[i] = quote[i] * cap
        for i in parti:
            Eu0[i] = U[i][w] if tabs[i].ND == 7 else U[i][d0]
        run_max = massimo
        fermato = False
        for dd in range(7):
            d = d0 + dd
            run_max = massimo
            A = np.zeros(24)
            fine = 0.0
            dopo = {}
            for i in parti:
                t = tabs[i]
                if t.ND == 7:
                    k = w
                    V, r = t.v(k, K0[i] > 0 and k == K0[i])
                    unit = U[i][k] * V[24 * dd:24 * dd + 24]
                    fine_u = U[i][w + 1] if dd == 6 else U[i][k] * (V[24 * dd + 23] - t.P["fund"][k] * (24 * dd + 24) / t.H)
                    fu = t.P["fund"][k] * (24 * dd + ore + 1) / t.H
                    chv = t.chius(k)[24 * dd:24 * dd + 24]
                    capS = c[i] * U[i][k] / Eu0[i]
                    dopo[i] = capS * (V[24 * dd:24 * dd + 24] - fu - chv)
                else:
                    k = d
                    V, r = t.v(k, K0[i] > 0 and k == K0[i])
                    unit = U[i][k] * V
                    fine_u = U[i][k + 1]
                    fu = t.P["fund"][k] * (ore + 1) / 24
                    chv = t.chius(k)
                    capS = c[i] * U[i][k] / Eu0[i]
                    dopo[i] = capS * (V - fu - chv)
                A += c[i] * unit / Eu0[i]
                fine += c[i] * fine_u / Eu0[i]
            hit = None
            for h in range(24):
                run_max = max(run_max, A[h])
                if A[h] <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                    hit = h
                    break
            if hit is None:
                Xh[d * 24:d * 24 + 24] = A
                E[d] = fine
                massimo = max(run_max, fine)
                continue
            valore = A[hit]
            cap = sum(dopo[i][hit] for i in parti)
            Xh[d * 24:d * 24 + hit + 1] = A[:hit + 1]
            Xh[d * 24 + hit + 1:(d0 + 7) * 24] = cap
            E[d:d0 + 7] = cap
            tgt = lun_ok(int(giorni[d]) + 3)
            fuori_fino = int(np.searchsorted(giorni, tgt, side="left")) // 7
            eventi.append({"giorno": int(giorni[d]), "ora": int(hit), "valore_conto": float(valore), "conto_dopo": float(cap), "riparte_settimana": int(fuori_fino)})
            fermato = True
            break
        if not fermato:
            nxt = {i: (U[i][w + 1] if tabs[i].ND == 7 else U[i][d0 + 7]) for i in parti}
            for i in parti:
                c[i] = c[i] * nxt[i] / Eu0[i]
            cap = sum(c.values())
    return {"E": E, "Xh": Xh, "eventi": eventi, "costo_riporto_quote_somma": costo_rib}


def metriche(E, Xh, giorni, eventi_n):
    nd = len(E)
    Eall = np.concatenate([[1.0], E])
    rg = E / Eall[:-1] - 1
    sd = rg.std(ddof=1)
    X = np.concatenate([[1.0], Xh])
    d = pd.to_datetime(giorni * 86400, unit="s")
    anni = d.year.to_numpy()
    mesi = pd.Series(rg, index=d).groupby([d.year, d.month]).apply(lambda s: float(np.prod(1 + s) - 1))
    mp = mesi.idxmin()
    return {"giorni": nd, "composto": float(E[-1] - 1), "annuo_composto": float(E[-1] ** (365 / nd) - 1),
            "sharpe_365": float(rg.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0,
            "discesa_oraria": float((X / np.maximum.accumulate(X) - 1).min()), "discesa_fine_giorno": float((Eall / np.maximum.accumulate(Eall) - 1).min()),
            "stop": int(eventi_n), "per_anno": {int(a): float(np.prod(1 + rg[anni == a]) - 1) for a in sorted(set(anni))},
            "mese_peggiore": [f"{mp[0]}-{mp[1]:02d}", float(mesi.min())], "saldo_da_1000": float(1000 * E[-1])}


def piccolo(P_per_strat, quote, capitale=1000.0):
    """Conto piccolo: posizioni sotto i 5 USDT e peso perso, giorno per giorno (capitale fisso di partenza)."""
    num, den, nconta, nsotto = None, None, None, None
    for i, q in quote.items():
        P = P_per_strat[i]
        H, n = P["H"], P["n"]
        nd = n * (H // 24)
        capp = capitale * q
        perso = np.zeros(n)
        tot = np.zeros(n)
        npos = np.zeros(n)
        nbel = np.zeros(n)
        for k in range(n):
            w = np.abs(P["w"][k])
            w = w[w > 0]
            tot[k] = w.sum()
            m = w * capp < MINIMO_USDT
            perso[k] = w[m].sum()
            npos[k] = len(w)
            nbel[k] = m.sum()
        rep = H // 24
        f = lambda a: np.repeat(a, rep)
        a1, a2, a3, a4 = q * f(perso), q * f(tot), f(npos), f(nbel)
        num = a1 if num is None else num + a1
        den = a2 if den is None else den + a2
        nconta = a3 if nconta is None else nconta + a3
        nsotto = a4 if nsotto is None else nsotto + a4
    frac = np.where(den > 0, num / np.where(den > 0, den, 1), 0.0)
    return {"peso_perso_medio": float(num.sum() / den.sum()), "peso_perso_giorno_peggiore": float(frac.max()), "posizioni_medie": float(nconta.mean()),
            "posizioni_sotto_5_usdt_medie": float(nsotto.mean()), "quota_posizioni_sotto_5_usdt": float(nsotto.sum() / nconta.sum())}, num, den


def cattura(modo):
    """`ch.costruisci(modo)` e, in piu', i dati del suo primo periodo giornaliero (rendimenti, funding, monete, candele, pesi) senza cambiare il programma."""
    orig = m7.periodi_G
    box = []

    def w(cx, nome):
        box.append(cx)
        return orig(cx, nome)
    m7.periodi_G = w
    try:
        r = ch.costruisci(modo)
    finally:
        m7.periodi_G = orig
    return r, box[0]


def pesi_giornalieri(P, cx2):
    """Pesi (non scalati) di F5 e G11 per ogni giorno, e i pesi voluti della miscela come li porta il bot: 0,5 x F5 della settimana + 0,5 x G11 del giorno."""
    nsym = cx2["W"]["G11"].shape[1]
    nd = len(cx2["giorni"])
    W5 = np.zeros((nd, nsym))
    for k in range(P["F5"]["n"]):
        v = np.zeros(nsym)
        v[P["F5"]["nz"][k]] = P["F5"]["w"][k] / m7.MM
        W5[7 * k:7 * k + 7] = v
    W11 = cx2["W"]["G11"]
    return W5, W11, 0.5 * W5 + 0.5 * W11


def main() -> int:
    t0 = time.time()
    log = lambda x: print(x, flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (Pd, gsd, infod), cxd = cattura("sviluppo")
    log(f"[sviluppo] {time.time() - t0:.0f}s")
    (Pc, gsc, infoc), cxc = cattura("chiuso")
    log(f"[chiuso] {time.time() - t0:.0f}s ultimo giorno {infoc['ultimo_giorno_G']}")
    assert infoc["ultimo_giorno_G"] == 20793 and infoc["ultimo_giorno_F5"] == 20793 and infod["ultimo_giorno_G"] == 20086
    giorni = {"dev": gsd["G1"], "chiuso": gsc["G1"]}
    for s in STRAT:
        assert (gsd[s] == giorni["dev"]).all() and (gsc[s] == giorni["chiuso"]).all()
    PP = {"dev": Pd, "chiuso": Pc}
    tabs = {p: {s: Tab(PP[p][s]) for s in STRAT} for p in PP}

    # ------------------------------------------------ controlli: le quattro da sole contro le basi salvate
    ctrl = {"da_sole_contro_le_basi": {}, "conto_a_parte_sola_contro_simula2": {}}
    sole = {}
    for p in PP:
        for s in STRAT:
            sim = m8.simula2(PP[p][s], lambda g: None, True)
            sole[(p, s)] = sim
            if p == "dev" and s != "G1N":
                rif = pd.read_csv(RIS7 / f"base_{s}.csv.gz")["capitale_fine_giorno"].to_numpy()
            elif p == "chiuso":
                rif = pd.read_csv(QUI.parent / "research/programma7/risultati_duecentocinquantottesima_chiuso" / f"giorni_chiuso_{s}_senza_regola.csv.gz")["capitale_fine_giorno"].to_numpy()
            else:
                rifa = pd.read_csv(RIS8 / "giorni_avanti_G1N_senza_regola.csv.gz")["capitale_fine_giorno"].to_numpy()
                i0 = len(sim["E"]) - len(rifa)
                rif = None
                ctrl["da_sole_contro_le_basi"][f"{p}_{s}"] = float(np.abs(sim["E"][i0:] / sim["E"][i0 - 1] / rifa - 1).max())
            if rif is not None:
                ctrl["da_sole_contro_le_basi"][f"{p}_{s}"] = float(np.abs(sim["E"] / rif - 1).max())
            c1 = conto(tabs[p], {s: 1.0}, giorni[p])
            ctrl["conto_a_parte_sola_contro_simula2"][f"{p}_{s}"] = {"E_differenza_relativa_massima": float(np.abs(c1["E"] / sim["E"] - 1).max()),
                                                                    "stop": [len(c1["eventi"]), len(sim["eventi"])]}
    (OUT / "controlli.json").write_text(json.dumps(ctrl, indent=1, default=m7.conv))
    log("[controlli] da sole contro le basi (differenza relativa massima): " + ", ".join(f"{k} {v:.1e}" for k, v in ctrl["da_sole_contro_le_basi"].items()))
    log("[controlli] conto a parte sola contro simula2: " + ", ".join(f"{k} {v['E_differenza_relativa_massima']:.1e}/{v['stop']}" for k, v in ctrl["conto_a_parte_sola_contro_simula2"].items()))
    if max(ctrl["da_sole_contro_le_basi"].values()) > 1e-12:
        log("LE QUATTRO DA SOLE NON RIDANNO LE BASI A 1e-12: mi fermo")
        return 1

    # ------------------------------------------------ i sei conti
    serie = {}
    for nome, quote in CONTI.items():
        for p in PP:
            if len(quote) == 1:
                s = next(iter(quote))
                r = {"E": sole[(p, s)]["E"], "Xh": sole[(p, s)]["Xh"], "eventi": sole[(p, s)]["eventi"]}
            else:
                r = conto(tabs[p], quote, giorni[p])
            serie[(nome, p)] = r
    risultati = {}
    for nome in CONTI:
        rd, rc = serie[(nome, "dev")], serie[(nome, "chiuso")]
        Etot = np.concatenate([rd["E"], rd["E"][-1] * rc["E"]])
        Xtot = np.concatenate([rd["Xh"], rd["E"][-1] * rc["Xh"]])
        gtot = np.concatenate([giorni["dev"], giorni["chiuso"]])
        risultati[nome] = {"sviluppo": metriche(rd["E"], rd["Xh"], giorni["dev"], len(rd["eventi"])),
                           "chiuso": metriche(rc["E"], rc["Xh"], giorni["chiuso"], len(rc["eventi"])),
                           "totale": metriche(Etot, Xtot, gtot, len(rd["eventi"]) + len(rc["eventi"])),
                           "stop_eventi": {"sviluppo": rd["eventi"], "chiuso": rc["eventi"]}}
        Eall = np.concatenate([[1.0], Etot])
        pd.DataFrame({"giorno": gtot, "rendimento": Etot / Eall[:-1] - 1, "capitale_fine_giorno": Etot}).to_csv(
            OUT / (("strategia_" if len(CONTI[nome]) == 1 else "miscela_") + f"{nome}.csv.gz"), index=False)
    # ------------------------------------------------ F5+G11 come il bot: un file di pesi unico, riportato ogni giorno alle 00:05
    from research.programma6 import terza as te
    bot, extra = {}, {}
    for p, cx2, P_ in (("dev", cxd, Pd), ("chiuso", cxc, Pc)):
        W5, W11, Wc = pesi_giornalieri(P_, cx2)
        cx3 = dict(cx2)
        cx3["W"] = {"FG": Wc}
        Pfg = m7.periodi_G(cx3, "FG")
        sim = m8.simula2(Pfg, lambda g: None, True)
        bot[p] = sim
        nd = len(giorni[p])
        anni = nd / 365.25
        # spese in punti l'anno (spese dei motori sulle variazioni di peso, ordini limite; la miscela a parti separate piu' il riporto delle quote)
        sp_bot = float(Pfg["sp_n"].mean() * 365)
        sp_f5 = float(P_["F5"]["sp_n"].sum() / nd * 365)
        sp_g11 = float(P_["G11"]["sp_n"].mean() * 365)
        mis = serie[("F5_G11", p)]
        sp_mis = 0.5 * sp_f5 + 0.5 * sp_g11
        rib = None
        if "costo_riporto_quote_somma" in mis:
            rib = float(mis["costo_riporto_quote_somma"] / nd * 365)
        giro_bot = float(np.abs(np.diff(Wc, axis=0, prepend=0.0)).sum(axis=1).mean() * m7.MM)
        giro_mis = float((0.5 * np.abs(np.diff(W5, axis=0, prepend=0.0)).sum(axis=1) + 0.5 * np.abs(np.diff(W11, axis=0, prepend=0.0)).sum(axis=1)).mean() * m7.MM)
        extra[p] = {"spese_punti_anno_bot": sp_bot, "spese_punti_anno_miscela_parti_separate": sp_mis, "riporto_quote_punti_anno_miscela": rib,
                    "scambio_medio_giornaliero_bot": giro_bot, "scambio_medio_giornaliero_miscela": giro_mis}
    rd, rc = bot["dev"], bot["chiuso"]
    Etot = np.concatenate([rd["E"], rd["E"][-1] * rc["E"]])
    Xtot = np.concatenate([rd["Xh"], rd["E"][-1] * rc["Xh"]])
    gtot = np.concatenate([giorni["dev"], giorni["chiuso"]])
    risultati["F5_G11_bot"] = {"sviluppo": metriche(rd["E"], rd["Xh"], giorni["dev"], len(rd["eventi"])), "chiuso": metriche(rc["E"], rc["Xh"], giorni["chiuso"], len(rc["eventi"])),
                               "totale": metriche(Etot, Xtot, gtot, len(rd["eventi"]) + len(rc["eventi"])), "stop_eventi": {"sviluppo": rd["eventi"], "chiuso": rc["eventi"]}, "extra": extra}
    Eall = np.concatenate([[1.0], Etot])
    pd.DataFrame({"giorno": gtot, "rendimento": Etot / Eall[:-1] - 1, "capitale_fine_giorno": Etot}).to_csv(OUT / "miscela_F5_G11_come_il_bot.csv.gz", index=False)
    prima = json.load(open(OUT / "risultati.json"))["conti"]
    identiche = {k: bool(json.dumps(prima[k]["sviluppo"], sort_keys=True) == json.dumps(risultati[k]["sviluppo"], sort_keys=True, default=m7.conv)
                         and json.dumps(prima[k]["chiuso"], sort_keys=True) == json.dumps(risultati[k]["chiuso"], sort_keys=True, default=m7.conv)
                         and json.dumps(prima[k]["totale"], sort_keys=True) == json.dumps(risultati[k]["totale"], sort_keys=True, default=m7.conv)) for k in CONTI}
    log(f"[le sei gia' calcolate identiche a prima: {identiche}]")
    ctrl["le_sei_identiche_a_prima"] = identiche
    # ------------------------------------------------ il conto piccolo
    pic = {}
    for nome, quote in CONTI.items():
        a, b = {}, {}
        res, num, den = None, None, None
        nums, dens, ncs, nss = [], [], [], []
        for p in PP:
            r, nu, de = piccolo(PP[p], quote)
            nums.append(nu), dens.append(de)
        num, den = np.concatenate(nums), np.concatenate(dens)
        # le medie su tutti i giorni (sviluppo e chiuso insieme)
        rr = {}
        for p in PP:
            r, nu, de = piccolo(PP[p], quote)
            rr[p] = r
        pic[nome] = {"1000_USDT": {"peso_perso_medio": float(num.sum() / den.sum()), "peso_perso_giorno_peggiore": float(np.where(den > 0, num / np.where(den > 0, den, 1), 0).max()),
                                   "posizioni_sotto_5_usdt_medie_al_giorno": float(np.mean([rr[p]["posizioni_sotto_5_usdt_medie"] for p in PP])),
                                   "posizioni_medie_al_giorno": float(np.mean([rr[p]["posizioni_medie"] for p in PP]))}}
    (OUT / "risultati.json").write_text(json.dumps({"controlli": ctrl, "conti": risultati, "conto_piccolo": pic}, indent=1, default=m7.conv))
    for nome in CONTI:
        r = risultati[nome]
        t, s_, c_ = r["totale"], r["sviluppo"], r["chiuso"]
        log(f"{nome:8s} tot ann {t['annuo_composto']:+.2f} sh {t['sharpe_365']:.2f} dd {t['discesa_oraria']:.3f} stop {t['stop']} saldo {t['saldo_da_1000']:.0f} | dev ann {s_['annuo_composto']:+.2f} sh {s_['sharpe_365']:.2f} | chiuso ann {c_['annuo_composto']:+.2f} sh {c_['sharpe_365']:.2f}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
