"""Prova 331, periodo chiuso (TRECENTOTRENTUNESIMA.md, sezione «Apertura del periodo chiuso»): la versione C (sorelle e marea quando
scattano) con la base F5. Lo stesso conto della prova: segnali, posizioni e spese vengono dalle funzioni di `trecentotrentunesima.py`,
`trecentoventinovesima.py` e `trecentotrentesima.py`; la base F5 da quelle della 257/174 (stop orario). Qui lunedì, settimane e pannello
arrivano da fuori: si sostituiscono i nomi dei moduli (date e lettura dei dati), senza toccare i file.

Uso, dalla radice del repo:
  python3 -W ignore -m research.programma7.trecentotrentunesima_vault prova   # 2021-2024, pannello di sviluppo: parità e prova del programma
  python3 -W ignore -m research.programma7.trecentotrentunesima_vault apri    # periodo chiuso, UNA VOLTA; solo con l'apertura della 331 scritta

`apri` si ferma se: l'apertura non è segnata, il codice non è committato, i risultati ci sono già, i dati non arrivano interi all'ultima
uscita (ULTIMA_USCITA), mancano le candele a 1 ora per più dell'1% del peso di F5.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
import traceback
import types
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc
from research.programma7 import (centosettantaquattresima as c174, duecentocinquantasettesima as d257, duecentonovantacinquesima as d295,
                                 duecentosettantacinquesima as d275, duecentosettantottesima as d278, trecentotrentunesima as t,
                                 trecentoventinovesima as d329, trecentotrentesima as d330)
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import comp, disc, riferimento_g1, sharpe
from research.src import prove, vault

PROVA = 331
QUI = Path(__file__).resolve().parent
RIS = t.RIS
LUN_SVILUPPO = np.array(d295.LUNEDI)
PRIMO_CHIUSO = sc.giorno(2024, 12, 30)
ULTIMA_USCITA = sc.giorno(2026, 11, 30)                 # ultimo lunedì d'uscita; se i dati non ci arrivano il programma si ferma
LUN_CHIUSO = np.arange(PRIMO_CHIUSO, ULTIMA_USCITA, 7)  # 100 settimane, dal 30 dicembre 2024 al 23 novembre 2026
MONETE_MINIME = 100                                     # come nella 314: un giorno con meno monete è un buco dei dati
GIRI_CASO, SEME = 300, t.SEME
SENZA_ORE_MASSIMO = 0.01                                # oltre l'1% del peso di F5 senza candele a 1 ora `apri` si ferma prima dei risultati
FAM = ("sorelle", "marea")


# ------------------------------------------------------------------ date e dati da fuori
def configura(pan: dict, lunedi: np.ndarray) -> None:
    """Cambia nei moduli delle prove solo date e lettura dei dati; le funzioni restano quelle."""
    d0, n = int(lunedi[0]), len(lunedi) * 7
    giorni = np.arange(d0, d0 + n)
    fine_dati = int(pan["t0"]) + len(pan["close"]) - 1

    def controlla(serie, tipo="giorni"):
        i = np.asarray(serie.index, dtype=np.int64)
        assert len(i) == 0 or i.max() + (6 if tipo == "settimane" else 0) <= fine_dati, "serie oltre i dati caricati"

    finto = types.SimpleNamespace(pannello_sviluppo=lambda: pan, controlla_serie=controlla, GIORNO_FINE=fine_dati)
    d330.vault, d329.vault = finto, finto
    d330.d295 = types.SimpleNamespace(LUNEDI=lunedi)
    d329.LUNEDI = lunedi
    t.LUNEDI, t.D0, t.N, t.GIORNI = lunedi, d0, n, giorni
    t.ANNO_G = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    t.ANNO_W = pd.to_datetime((lunedi + 6) * 86400, unit="s").year.to_numpy()


def operazioni_marea(dm, cartella: Path) -> dict:
    """Il conto della 329 sui lunedì configurati; le operazioni si salvano nello stesso formato della prova e la 331 le rilegge
    (`gambe_salvate`, `gambe_ritardate`). Ritorna il netto settimanale delle tre varianti."""
    netti = {}
    for v in "ABC":
        w, o, _ = dm.calcola(v)
        o.sort_values("giorno_uscita", kind="stable").to_csv(cartella / f"operazioni_{v}.csv.gz", index=False, float_format="%.10g")
        netti[v] = w.netto.to_numpy()
    d329.RIS = cartella
    return netti


class Compagne:
    """Posizioni delle due compagne (tre varianti ciascuna) e i loro conti giorno per giorno."""

    def __init__(self, ds, dm, netti_marea: dict):
        self.ds, self.dm = ds, dm
        self.pos = {v: d330.scegli(ds, H) for v, H in d330.VARIANTI.items()}
        self.gambe = {v: t.gambe_salvate(dm, v) for v in "ABC"}
        self.conti = {"sorelle": {v: t.sorelle_giorni(ds, self.pos[v][0]) for v in "ABC"},
                      "marea": {v: t.marea_giorni(dm, self.gambe[v]) for v in "ABC"}}
        self.med = {f: t.media([self.conti[f][v] for v in "ABC"]) for f in FAM}
        rit = {"sorelle": {}, "marea": {}}
        for v, H in d330.VARIANTI.items():
            rit["sorelle"][v] = t.sorelle_giorni(ds, d330.ritardate(ds, self.pos[v][0], H)[0])
            rit["marea"][v] = t.marea_giorni(dm, t.gambe_ritardate(dm, v)[0])
        self.ritardo = {f: t.media([rit[f][v] for v in "ABC"]) for f in FAM}
        # parità interna: il conto per giorno, sommato a settimana, ridà quello delle prove 330 e 329. Il conto settimanale della
        # 330 (`conto`) pretende 208 settimane: per le sorelle il confronto si fa solo lì (nel periodo chiuso resta quello della marea)
        self.parita = {}
        for v in "ABC":
            attesi = [("marea", netti_marea[v])]
            if len(t.LUNEDI) == 208:
                attesi.append(("sorelle", d330.conto(ds, self.pos[v][0])["w"].to_numpy()))
            for f, w in attesi:
                self.parita[f"{f}_{v}"] = float(np.abs(self.conti[f][v]["c"].reshape(-1, 7).sum(axis=1) - w).max())

    def dopo(self, riga: int) -> dict:
        """Le compagne con le sole posizioni entrate dalla riga `riga` del pannello (ripartenza dopo uno stop del conto intero)."""
        so = [t.sorelle_giorni(self.ds, [p for p in self.pos[v][0] if p["e"] >= riga]) for v in "ABC"]
        ma = [t.marea_giorni(self.dm, [g for g in self.gambe[v] if g[2] >= riga]) for v in "ABC"]
        return {"sorelle": t.media(so), "marea": t.media(ma)}

    def lunghe(self, riga: int = 0) -> dict:
        """{moneta: quantità comprata per giorno, su capitale 1 di una compagna}, media delle tre varianti."""
        k0, out = t.D0 - self.ds.t0, {}
        voci = [(p["j"], p["e"], p["z"], d330.TAGLIA / p["p_in"]) for v in "ABC" for p in self.pos[v][0]]
        voci += [(j, e, z, amt / p_in) for v in "ABC" for j, verso, e, z, p_in, _, amt in self.gambe[v] if verso == 1]
        for j, e, z, q in voci:
            if e >= riga:
                out.setdefault(j, np.zeros(t.N))[e - k0:z - k0] += q / 1000 / 3
        return out


# ------------------------------------------------------------------ la base F5 (257/174), lunedì da fuori
def contesto_f5(pan: dict, ore_di) -> dict:
    from research.programma6 import ottava as ot, sesta as se, terza as te, ventiquattresima as vq
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = ore_di(s)
        return cache[s]

    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, lun), np.nan), ps["U"], sig)
    W5T = d275.pesi_sm(W5, sig, d278.tendenze278(pan, lun)["T1"], "s")[0]
    ctx = {"R": ps["R"], "F": ps["F"], "simboli": pan["simboli"], "costo": sc.costi_moneta(pan["simboli"]), "lunedi": ps["lunedi"],
           "ore": ore}
    return {"pan": pan, "lun_all": ps["lunedi"], "W": {"F5": W5, "F5T": W5T}, "ctx": ctx, "ore": ore}


def periodi_f5(cx: dict, nome: str, lunedi: np.ndarray) -> dict:
    """`duecentocinquantasettesima.periodi_F5` con i lunedì passati da fuori (là sono le 208 settimane dal 1° gennaio 2021)."""
    from research.programma6 import cinquantaseiesima as cs
    ctx = {**cx["ctx"], "W5": cx["W"][nome]}
    lun_all, W5, MM = cx["lun_all"], ctx["W5"], d257.MM
    r0 = int(np.searchsorted(lun_all, lunedi[0]))
    righe = np.arange(r0, r0 + len(lunedi))
    assert np.array_equal(lun_all[righe], lunedi), "il pannello non ha tutte le settimane chieste"
    sen = c174.conta(ctx, MM, int(righe[-1]) + 1).iloc[righe[0]:]
    anno = pd.to_datetime(lunedi * 86400, unit="s").year.to_numpy()
    G, st = c174.rapporti_orari(ctx, righe, lunedi, anno)
    simboli, costo, ore, ap = ctx["simboli"], ctx["costo"], ctx["ore"], {}

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(W5.shape[1]), W5[righe[k]] * MM])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lunedi[k], lunedi[k]]), simboli, costo, ore_di=ore)
            ap[k] = float(s[1])
        return ap[k]

    stimato = cx["pan"].get("funding_stimato")
    tenute = stimate = 0
    if stimato is not None:
        for k in range(len(lunedi)):
            i = int(lunedi[k]) - int(cx["pan"]["t0"])
            m = stimato[i:i + 7][:, G[k][0]]
            tenute, stimate = tenute + m.size, stimate + int(m.sum())
    return {"nome": nome, "H": 168, "n": len(righe), "day0": lunedi.astype(np.int64), "nz": [g[0] for g in G], "C": [g[1] for g in G],
            "w": [W5[righe[k], G[k][0]] * MM for k in range(len(righe))], "sp_n": sen["spese"].to_numpy(), "lordo": sen["lordo"].to_numpy(),
            "fund": sen["funding"].to_numpy(), "costo": costo, "apertura": apertura,
            "stat": {"monete_settimana": st["totale"], "senza_candele_orarie": st["coppie"],
                     "quota_peso_senza_candele_orarie": st["quota_peso_senza_candele"], "ore_mancanti_dentro": st["ore_mancanti_dentro"],
                     "monete_giorno_tenute": tenute, "con_funding_stimato": stimate}}


def base_f5(cx: dict, nome: str, lunedi: np.ndarray) -> dict:
    P = periodi_f5(cx, nome, lunedi)
    s = d257.simula(P, None, True, "giusto")
    E = s["E"]
    return {"P": P, "r": E / np.r_[1.0, E[:-1]] - 1, "stop": [[sc.data(e["giorno"]), int(e["ora"])] for e in s["eventi"]], "stat": P["stat"]}


# ------------------------------------------------------------------ lo stop sul conto intero (si riporta, non decide)
def stop_conto_intero(cx: dict, P: dict, K: Compagne, con_compagne: bool = True) -> dict:
    """Base senza il suo stop + compagne, ora per ora; a -35% dal massimo (chiusure orarie, come la 257) si chiude tutto e si riparte il
    primo lunedì da tre giorni dopo, con le sole posizioni nuove delle compagne. Senza compagne deve ridare la base salvata."""
    ds, N, D0 = K.ds, t.N, t.D0
    k0 = D0 - ds.t0
    cache = {}

    def chiusure(j):                                     # (N, 24): chiusure orarie meno l'apertura del giorno
        if j not in cache:
            o = ds.O[k0:k0 + N, j]
            o = np.where(np.isfinite(o), o, ds.CF[k0 - 1:k0 + N - 1, j])
            h = cx["ore"](ds.sim[j])
            idx = np.arange(D0 * 24, (D0 + N) * 24)
            x = np.full((N, 24), np.nan) if h.empty else h["close"].reindex(idx).to_numpy(float).reshape(N, 24)
            cache[j] = np.where(np.isfinite(x), x, o[:, None]) - o[:, None]
        return cache[j]

    def prepara(med, riga):
        cs = [med[f] for f in FAM] if con_compagne else []
        f = t.frazione_base(cs) if cs else np.ones(N)
        gc = t.guadagno_compagne(cs) if cs else np.zeros(N)
        dentro = np.zeros((N, 24))
        if cs:
            for j, q in K.lunghe(riga).items():
                g = np.flatnonzero(q)
                dentro[g] += q[g, None] * chiusure(j)[g]
            btc = sum(x["btc_tenuto"] for x in cs) / 1000
            dentro -= btc[:, None] * chiusure(ds.b)
            dentro *= t.Q * t.LEVA
            dentro += sum(t.Q * t.LEVA * x["funding"] for x in cs)[:, None] * (np.arange(1, 25) / 24)[None, :]
            dentro -= sum(t.Q * t.LEVA * x["spese"] for x in cs)[:, None]
        dentro[:, 23] = gc
        lordo_c = sum(t.Q * t.LEVA * (x["lungo"] + x["btc_tenuto"] * ds.O[k0:k0 + N, ds.b]) / 1000 for x in cs) if cs else np.zeros(N)
        return f, gc, dentro, lordo_c

    f, gc, dentro, lordo_c = prepara(K.med, 0)
    day0, costo = P["day0"], P["costo"]
    E = np.zeros(N)
    cap = massimo = fase = prima = 1.0
    fuori, piatto, eventi = -1, False, []
    for k in range(P["n"]):
        if k < fuori:
            E[k * 7:(k + 1) * 7] = cap
            continue
        if k == fuori:
            fase, massimo, piatto, prima = cap, cap, True, 1.0
            f, gc, dentro, lordo_c = prepara(K.dopo(int(day0[k]) - ds.t0), int(day0[k]) - ds.t0) if con_compagne else (f, gc, dentro, lordo_c)
        nz, C, w = P["nz"][k], P["C"][k], P["w"][k]
        sp = P["apertura"](k) if (piatto and k > 0) else P["sp_n"][k]
        piatto = False
        V = 1 + (C - 1) @ w - sp
        fine = np.r_[V[23::24][:6] - P["fund"][k] * np.arange(1, 7) / 7, 1 + P["lordo"][k] - sp - P["fund"][k]]
        e_prec = 1.0
        for d in range(7):
            i = k * 7 + d
            pas = abs(f[i] - prima) * t.PASSO + (abs(1 - f[i]) * t.PASSO if i == N - 1 else 0.0)
            prima = f[i]
            A = cap
            v = A * (1 + f[i] * (V[24 * d:24 * d + 24] / e_prec - 1) + dentro[i] - pas)
            colpo = None
            for h in range(24):
                massimo = max(massimo, v[h])
                if v[h] <= max(d257.SOGLIA_STOP * massimo, d257.SOGLIA_STOP * fase):
                    colpo = h
                    break
            if colpo is None:
                cap = A * (1 + f[i] * (fine[d] / e_prec - 1) + gc[i] - pas)
                E[i], e_prec = cap, fine[d]
                continue
            j = 24 * d + colpo
            chius = float((np.abs(w) * C[j] * costo[nz]).sum())
            base_qui = V[j] - P["fund"][k] * (j + 1) / 168 - chius
            cap = A * (1 + f[i] * (base_qui / e_prec - 1) + dentro[i, colpo] - pas - lordo_c[i] * 0.0007)
            E[i:(k + 1) * 7] = cap
            D = int(day0[k]) + d
            fuori = int(np.searchsorted(day0, d257.lun_ok(D + 3), side="left"))
            eventi.append([sc.data(D), colpo])
            break
        massimo = max(massimo, cap)
    return {"r": E / np.r_[1.0, E[:-1]] - 1, "stop": eventi}


# ------------------------------------------------------------------ misure, criterio e dati che non decidono
def settimanale(r: np.ndarray) -> pd.Series:
    return t.settimane(r)


def per_anno(x: pd.Series) -> dict:
    anni = pd.to_datetime((x.index.to_numpy() + 6) * 86400, unit="s").year        # l'anno della domenica
    return {int(a): float(v) for a, v in ((1 + x).groupby(anni).prod() - 1).items()}


def misure(x: pd.Series) -> dict:
    return {"composto": comp(x), "annuo": t.annuo(x), "sharpe": sharpe(x), "discesa": disc(x), "per_anno": per_anno(x),
            "settimana_peggiore": float(x.min()), "settimane": int(len(x))}


def criterio(m: pd.Series, b: pd.Series, rif: pd.Series, gcw: pd.Series) -> dict:
    """I sei punti scritti nella sezione «Apertura del periodo chiuso»."""
    male = b < -0.05
    d = m - b
    senza = d.index != d.idxmax()
    extra = comp(m[senza]) - comp(b[senza])
    p = {"1_conto_positivo": comp(m) > 0,
         "2_annuo_e_sharpe_sopra_F5": t.annuo(m) > t.annuo(b) and sharpe(m) > sharpe(b),
         "3_discesa_entro_2_punti": disc(m) >= disc(b) - 0.02,
         "4_compagne_in_guadagno": bool(comp(gcw) > 0 and male.any() and gcw[male].mean() > 0),
         "5_sharpe_sopra_F5_piu_bitcoin": sharpe(m) > sharpe(rif),
         "6_guadagno_in_piu_senza_la_migliore": extra > 0}
    return {"punti": {k: bool(v) for k, v in p.items()}, "passa": bool(all(p.values())),
            "compagne_composto": comp(gcw), "compagne_somma": float(gcw.sum()), "settimane_F5_sotto_-5": int(male.sum()),
            "compagne_media_in_quelle": float(gcw[male].mean()) if male.any() else None,
            "guadagno_in_piu_senza_la_migliore": float(extra), "settimana_migliore": sc.data(int(d.idxmax())),
            "somma_differenze_senza_la_migliore": float(d[senza].sum())}


def a_caso(K: Compagne, b_g: np.ndarray, giri: int) -> dict:
    """Le sorelle contro scelte a caso: stesse esplosioni, stesse monete ammesse, stesse regole di posto e di conto (`scegli` con le
    correlazioni sostituite da numeri a caso), stessa marea."""
    ds, vero = K.ds, K.ds.corr
    def numeri(so):
        m = settimanale(t.insieme(b_g, [so, K.med["marea"]]))
        return {"somma_sorelle": float(so["c"].sum()), "annuo_C": t.annuo(m), "sharpe_C": sharpe(m)}
    mio, righe = numeri(K.med["sorelle"]), []
    try:
        for g in range(giri):
            rng = np.random.default_rng(1000 * SEME + g)
            ds.corr = {i: (xs, el, np.where(np.isfinite(M), rng.random(M.shape), np.nan)) for i, (xs, el, M) in vero.items()}
            righe.append(numeri(t.media([t.sorelle_giorni(ds, d330.scegli(ds, H)[0]) for H in d330.VARIANTI.values()])))
    finally:
        ds.corr = vero
    x = pd.DataFrame(righe)
    return {"giri": giri, "vero": mio, "caso_mediana": {k: float(x[k].median()) for k in x},
            "percentile_del_vero": {k: float((x[k] < mio[k]).mean() * 100) for k in x}}


def conto(pan: dict, lunedi: np.ndarray, ore_di, cartella: Path, giri: int, senza_ore_massimo: float | None = None) -> tuple:
    """Tutto il conto su un pannello e una lista di lunedì. Ritorna (risultati, serie)."""
    t0 = time.time()
    configura(pan, lunedi)
    ds, dm = d330.Dati(), d329.Dati()
    assert ds.sim == dm.sim and ds.t0 == dm.t0
    netti = operazioni_marea(dm, cartella)
    K = Compagne(ds, dm, netti)
    assert max(K.parita.values()) < 1e-4, f"parità interna delle compagne: {K.parita}"
    print(f"[compagne] {time.time() - t0:.0f}s", flush=True)
    cx = contesto_f5(pan, ore_di)
    basi = {n: base_f5(cx, n, lunedi) for n in ("F5", "F5T")}
    print(f"[basi] {time.time() - t0:.0f}s", flush=True)
    if senza_ore_massimo is not None:                    # solo conteggi: ci si ferma prima di calcolare o mostrare qualunque risultato
        x = basi["F5"]["stat"]
        if x["quota_peso_senza_candele_orarie"] > senza_ore_massimo:
            raise SystemExit(f"candele a 1 ora mancanti per {x['senza_candele_orarie']} monete-settimana su {x['monete_settimana']} "
                             f"({100 * x['quota_peso_senza_candele_orarie']:.1f}% del peso di F5): completare i dati e rilanciare")
    cs, cr = [K.med[f] for f in FAM], [K.ritardo[f] for f in FAM]
    q = quota(pan, pd.Index(lunedi), False)
    gcw = settimanale(t.guadagno_compagne(cs))
    ris, serie = {}, {}
    for nb, B in basi.items():
        b, m = settimanale(B["r"]), settimanale(t.insieme(B["r"], cs))
        rif = riferimento_g1(b, q)
        r = {"versione": misure(m), "base": misure(b), "base_piu_btc": misure(rif), "guadagno_sharpe": sharpe(m) - sharpe(b),
             "criterio": criterio(m, b, rif, gcw)}
        mr = settimanale(t.insieme(B["r"], cr))
        r["un_giorno_di_ritardo"] = {"versione": misure(mr), "criterio": criterio(mr, b, rif, settimanale(t.guadagno_compagne(cr)))}
        ris[nb] = r
        serie[nb] = {"giorni_versione": t.insieme(B["r"], cs), "giorni_base": B["r"], "settimane_versione": m, "settimane_base": b}
    si = stop_conto_intero(cx, basi["F5"]["P"], K)
    sola = stop_conto_intero(cx, basi["F5"]["P"], K, con_compagne=False)
    ms = settimanale(si["r"])
    ris["stop_sul_conto_intero"] = {"versione": misure(ms), "stop": si["stop"], "criterio": criterio(ms, serie["F5"]["settimane_base"],
                                    riferimento_g1(serie["F5"]["settimane_base"], q), gcw),
                                    "controllo_base_sola_scarto_massimo": float(np.abs(sola["r"] - basi["F5"]["r"]).max()),
                                    "stop_base_sola": sola["stop"]}
    print(f"[stop sul conto] {time.time() - t0:.0f}s", flush=True)
    ris["compagne_da_sole"] = {f: misure(settimanale(t.guadagno_compagne([K.med[f]]))) for f in FAM}
    ris["sorelle_contro_il_caso"] = a_caso(K, basi["F5"]["r"], giri)
    ris["base_stop"] = {n: B["stop"] for n, B in basi.items()}
    ris["dati"] = {"basi": {n: B["stat"] for n, B in basi.items()}, "parita_compagne": K.parita,
                   "posizioni_sorelle": {v: len(K.pos[v][0]) for v in "ABC"}, "salti_sorelle": {v: K.pos[v][1] for v in "ABC"},
                   "tipi_uscita_sorelle": {v: dict(pd.Series([p["tipo"] for p in K.pos[v][0]]).value_counts().astype(int)) for v in "ABC"},
                   "gambe_marea": {v: len(K.gambe[v]) for v in "ABC"}, "funding_stimato_compagne": funding_stimato(pan, K),
                   "lunedi": [sc.data(int(lunedi[0])), sc.data(int(lunedi[-1]))], "settimane": int(len(lunedi))}
    serie["cs"], serie["cr"] = cs, cr
    male = serie["F5"]["settimane_base"] < -0.05
    for f in FAM:
        x = settimanale(t.guadagno_compagne([K.med[f]]))
        ris["compagne_da_sole"][f]["media_settimane_F5_sotto_-5"] = float(x[male].mean()) if male.any() else None
    print(f"[fine conto] {time.time() - t0:.0f}s", flush=True)
    return ris, serie


def funding_stimato(pan: dict, K: Compagne) -> dict:
    M = pan.get("funding_stimato")
    if M is None:
        return {}
    voci = [(p["j"], p["e"], p["z"]) for v in "ABC" for p in K.pos[v][0]] + [(g[0], g[2], g[3]) for v in "ABC" for g in K.gambe[v]]
    return {"monete_giorno_tenute": int(sum(z - e for _, e, z in voci)), "con_funding_stimato": int(sum(M[e:z, j].sum() for j, e, z in voci))}


def stampa(ris: dict) -> None:
    for nb in ("F5", "F5T"):
        r = ris[nb]
        for n, x in (("C", r["versione"]), (nb, r["base"]), (nb + "+btc", r["base_piu_btc"])):
            print(f"{nb} {n:8s} annuo {100 * x['annuo']:+.1f}% sh {x['sharpe']:.2f} disc {100 * x['discesa']:.1f}% comp {100 * x['composto']:+.0f}%")
        c = r["criterio"]
        print(f"{nb} punti", "".join("SN"[not v] for v in c["punti"].values()), "passa" if c["passa"] else "non passa",
              f"| guadagno Sharpe {r['guadagno_sharpe']:+.2f} | ritardo sh {r['un_giorno_di_ritardo']['versione']['sharpe']:.2f}"
              + (" (F5 con la tendenza: non decide)" if nb == "F5T" else ""))
    s, k = ris["stop_sul_conto_intero"], ris["sorelle_contro_il_caso"]
    print(f"stop sul conto intero: sh {s['versione']['sharpe']:.2f} disc {100 * s['versione']['discesa']:.1f}% stop {len(s['stop'])}"
          f" (controllo base sola {s['controllo_base_sola_scarto_massimo']:.1e})")
    print("sorelle contro il caso, percentili:", {a: round(b, 1) for a, b in k["percentile_del_vero"].items()}, "giri", k["giri"])
    print("anni C", {a: round(100 * v, 1) for a, v in ris["F5"]["versione"]["per_anno"].items()},
          "F5", {a: round(100 * v, 1) for a, v in ris["F5"]["base"]["per_anno"].items()})


def puro(o):
    return json.loads(json.dumps(o, default=lambda z: z.item() if hasattr(z, "item") else str(z)))


# ------------------------------------------------------------------ i due modi
def codice_257_oggi() -> dict:
    """Le basi F5 e F5 con la tendenza rifatte ORA con le funzioni originali (`duecentocinquantasettesima.periodi_F5`, lunedì fissi)."""
    cx = d257.contesto()
    W = {"F5": cx["W5"], "F5T": contesto_f5(cx["pan"], vault.ore_sviluppo)["W"]["F5T"]}
    out = {}
    for n, w in W.items():
        E = d257.simula(d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": w}}), None, True, "giusto")["E"]
        out[n] = E / np.r_[1.0, E[:-1]] - 1
    return out


def prova() -> int:
    """2021-2024 con il pannello di sviluppo. Due parità: (1) il conto insieme, con le basi salvate, ridà la 331 salvata; (2) le basi di
    questo programma sono quelle delle funzioni originali della 257. Lo scarto fra le basi rifatte oggi e quelle salvate si scrive."""
    registro = prove.CARTELLA / "trecentotrentunesima.csv"
    with tempfile.TemporaryDirectory() as tmp:
        ris, serie = conto(vault.pannello_sviluppo(), LUN_SVILUPPO, vault.ore_sviluppo, Path(tmp), GIRI_CASO)
        scarti = {}
        for v in "ABC":
            nuovo, salv = (pd.read_csv(p / f"operazioni_{v}.csv.gz") for p in (Path(tmp), QUI / "risultati_trecentoventinovesima"))
            num = salv.select_dtypes("number").columns
            uguali = len(nuovo) == len(salv) and (nuovo["moneta"] == salv["moneta"]).all()
            scarti[f"operazioni_marea_{v}"] = float(np.abs(nuovo[num] - salv[num]).to_numpy().max()) if uguali else float("inf")
    originali = codice_257_oggi()
    leggi = lambda p, col: pd.read_csv(p)[col].to_numpy(float)
    vecchi = json.loads((RIS / "risultati.json").read_text())["versioni"]["C"]["basi"]
    cambiate = {}
    for nb, base, mix in (("F5", d257.RIS / "base_F5.csv.gz", RIS / "settimane_C.csv.gz"),
                          ("F5T", d329.P289 / "confronto_T1s_F5.csv.gz", RIS / "miscela_C_F5T.csv.gz")):
        salvata = leggi(base, "rendimento")
        tot = t.insieme(salvata, serie["cs"])
        scarti[f"C_{nb}_giorni"] = float(np.abs(tot - leggi(RIS / "giorni_C.csv.gz", nb)).max())
        scarti[f"C_{nb}_settimane"] = float(np.abs(settimanale(tot).to_numpy() - leggi(mix, "netto")).max())
        for nome, cs, attesi in (("", serie["cs"], vecchi[nb]["versione"]), ("ritardo_", serie["cr"], vecchi[nb]["ritardo"]["versione"])):
            w = settimanale(t.insieme(salvata, cs))
            for k, x in (("annuo", t.annuo(w)), ("sharpe", sharpe(w)), ("discesa", disc(w))):
                scarti[f"{nome}{nb}_{k}"] = abs(x - attesi[k])
        scarti[f"base_{nb}_contro_codice_originale"] = float(np.abs(serie[nb]["giorni_base"] - originali[nb]).max())
        g = np.abs(serie[nb]["giorni_base"] - salvata)
        dw = (settimanale(serie[nb]["giorni_base"]) - settimanale(salvata)).abs()
        b, bs = settimanale(serie[nb]["giorni_base"]), settimanale(salvata)
        cambiate[nb] = {"scarto_massimo_giorno": float(g.max()), "giorni_diversi": int((g > 1e-9).sum()),
                        "primo_giorno_diverso": sc.data(int(t.GIORNI[g > 1e-9][0])) if (g > 1e-9).any() else None,
                        "scarto_massimo_settimana": float(dw.max()), "settimane_diverse": int((dw > 1e-9).sum()),
                        "annuo_oggi": t.annuo(b), "annuo_salvata": t.annuo(bs), "sharpe_oggi": sharpe(b), "sharpe_salvata": sharpe(bs),
                        "discesa_oggi": disc(b), "discesa_salvata": disc(bs),
                        "criterio_con_base_salvata": criterio(settimanale(t.insieme(salvata, serie["cs"])), bs,
                                                              riferimento_g1(bs, quota(vault.pannello_sviluppo(), pd.Index(LUN_SVILUPPO), False)),
                                                              settimanale(t.guadagno_compagne(serie["cs"])))["punti"]}
    massimo = max(scarti.values())
    ok = bool(massimo < 1e-8)
    (RIS / "prova_vault.json").write_text(json.dumps(puro({"commit": prove._commit(), "scarti": scarti, "scarto_massimo": massimo,
                                                           "parita": ok, "basi_oggi_contro_salvate": cambiate, "risultati": ris}), indent=1))
    prove.registra(t.ID, f"controllo_vault_parita_{registro.read_text().count(',controllo_vault_parita') + 1}",
                   {"controllo": "programma del periodo chiuso sul 2021-2024: conto contro la 331 salvata (basi salvate), basi contro il codice 257"},
                   "giorno", len(LUN_SVILUPPO) * 7,
                   {"scarto_massimo": massimo, "base_F5_oggi_contro_salvata": cambiate["F5"]["scarto_massimo_giorno"]},
                   "regge" if ok else "NON regge", note="controllo, non variante; solo sviluppo; le basi rifatte oggi differiscono da quelle salvate",
                   seme=SEME)
    stampa(ris)
    print(f"parità: scarto massimo {massimo:.1e} su {len(scarti)} confronti ->", "regge" if ok else "NON regge")
    for nb, x in cambiate.items():
        print(f"base {nb} oggi contro salvata: giorno {x['scarto_massimo_giorno']:.1e} ({x['giorni_diversi']}), settimana "
              f"{x['scarto_massimo_settimana']:.1e} ({x['settimane_diverse']}), annuo {100 * x['annuo_oggi']:.2f}/{100 * x['annuo_salvata']:.2f}")
    return 0 if ok else 2


def pronto_per_aprire(pan: dict) -> None:
    """Solo conteggi sui dati, prima di calcolare: il pannello deve arrivare intero all'ultima uscita."""
    t0, V = int(pan["t0"]), pan["quote_volume"]
    buchi = [sc.data(g) for g in range(PRIMO_CHIUSO - 120, ULTIMA_USCITA + 1)
             if not (0 <= g - t0 < len(V)) or int(np.isfinite(V[g - t0]).sum()) < MONETE_MINIME]
    if buchi:
        raise SystemExit(f"{len(buchi)} giorni mancanti o con meno di {MONETE_MINIME} monete (primi: {buchi[:5]}, ultimo: {buchi[-1]}): "
                         "completare i dati, o scrivere prima di aprire un'ultima uscita più indietro (ULTIMA_USCITA)")


def apri() -> int:
    vault._deve_essere_aperto(PROVA)
    esito = RIS / "vault_risultati.json"
    if esito.exists():
        raise SystemExit(f"{esito} c'è già: il periodo chiuso si calcola una volta sola")
    file = [str(QUI / f"{n}.py") for n in ("trecentotrentunesima_vault", "trecentotrentunesima", "trecentoventinovesima", "trecentotrentesima")]
    stato = subprocess.run(["git", "status", "--porcelain", "--"] + file, capture_output=True, text=True, cwd=QUI).stdout.strip()
    if stato:
        raise SystemExit(f"codice non committato: {stato}")
    pan = vault.pannello_aperto(PROVA)
    pronto_per_aprire(pan)
    pan = vault._taglia(pan, ULTIMA_USCITA + 1)          # niente dopo l'ultima uscita (più un giorno, come nello sviluppo)
    pan.pop("fine_sviluppo")
    with tempfile.TemporaryDirectory() as tmp:
        ris, serie = conto(pan, LUN_CHIUSO, lambda s: vault.ore_aperte(PROVA, s), Path(tmp), GIRI_CASO, SENZA_ORE_MASSIMO)
        for v in "ABC":
            pd.read_csv(Path(tmp) / f"operazioni_{v}.csv.gz").to_csv(RIS / f"vault_operazioni_marea_{v}.csv.gz", index=False)
    S = serie["F5"]
    S["settimane_versione"].rename("netto").rename_axis("lunedi").to_frame().to_csv(RIS / "vault_settimane_C.csv.gz", float_format="%.12g")
    pd.DataFrame({"F5": S["giorni_versione"], "base_F5": S["giorni_base"], "F5T": serie["F5T"]["giorni_versione"],
                  "base_F5T": serie["F5T"]["giorni_base"]}, index=pd.Index(t.GIORNI, name="giorno")
                 ).to_csv(RIS / "vault_giorni_C.csv.gz", float_format="%.12g")
    cm = prove._commit()
    esito.write_text(json.dumps(puro({"commit": cm, "seme": SEME, "apertura": vault.aperture()[str(PROVA)], **ris}), indent=1))
    c = ris["F5"]["criterio"]
    prove.registra(t.ID, "vault_C_F5", {"versione": "C", "base": "F5", "quota": t.Q, "leva": t.LEVA,
                                        "periodo": f"{ris['dati']['lunedi'][0]}..{sc.data(ULTIMA_USCITA)}"}, "giorno", len(LUN_CHIUSO) * 7,
                   puro({**{k: ris["F5"]["versione"][k] for k in ("annuo", "sharpe", "discesa", "per_anno")},
                         "guadagno_sharpe": ris["F5"]["guadagno_sharpe"], "criterio": c["punti"]}),
                   "passa" if c["passa"] else "non passa", note="periodo chiuso, una volta sola", seme=SEME, commit=cm)
    stampa(ris)
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) == 2 else ""
    if modo not in ("prova", "apri"):
        raise SystemExit("uso: trecentotrentunesima_vault prova|apri")
    try:
        sys.exit(prova() if modo == "prova" else apri())
    except Exception:
        prove.registra(t.ID, f"errore_vault_{modo}", {"modo": modo}, "giorno", 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
