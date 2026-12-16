"""Prova 235 (BT): i corti di Bitfinex su Bitcoin ed Ether come motore del rialzo (regole in `DUECENTOTRENTACINQUESIMA.md`,
commit 8446a43). Solo periodo di sviluppo (fino al 31 dicembre 2024). Dati: `scarico_bitfinex.py` (gia' scaricati, non si riscaricano).

Uso: python3 -m research.programma7.duecentotrentacinquesima fase1    (controlli di dati a-c, Z, serie delle varianti, cancello 0)
     python3 -m research.programma7.duecentotrentacinquesima calcolo  (esame completo: condizioni 1-6)
"""
from __future__ import annotations

import json
import pickle
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as vq
from research.programma7 import duecentotrentaduesima as m2
from research.programma7 import duecentotrentunesima as m
from research.programma7 import prima as g1
from research.programma7.scarico_bitfinex import DATI
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentotrentacinquesima"
ID, SEME = "duecentotrentacinquesima", 235
GIRI = 1000
SEME_CASO = 401
ULTIMO_LUN = 20080
ESP, TETTO = 1.5, 0.9                       # F5 a 300%
H0 = 1614013200000 // 3600000               # prima ora dei dati (dall'epoca)
COIN = {"tBTCUSD": "BTCUSDT", "tETHUSD": "ETHUSDT"}
VARIANTI = {"A": {"regola": "Z > +1: 50% BTC + 50% ETH, altrimenti contanti", "soglia": 1.0, "verso": "alto"},
            "B": {"regola": "Z < -1: 50% BTC + 50% ETH, altrimenti contanti", "soglia": -1.0, "verso": "basso"},
            "C": {"regola": "Z > 0: 50% BTC + 50% ETH, altrimenti contanti", "soglia": 0.0, "verso": "alto"}}


def reg(idv, par, n, mis, esito, note=""):
    return prove.registra(ID, idv, par, "settimana", n, mis, esito, note=note, seme=SEME)


def corr(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")


# ----------------------------------------------------------------------------- dati di Bitfinex (BTC ed ETH)
def carica_q() -> tuple:
    """q = corti/(lunghi+corti) ogni ora per BTC ed ETH, con i controlli (a), (b), (c)."""
    nh = vault.ORA_FINE - H0
    Q, a_righe, b_fuori, c = {}, [], {}, {}
    for cop in COIN:
        lat = {}
        for lato in ("long", "short"):
            arr = pickle.loads((DATI / f"{cop}_{lato}.pkl").read_bytes())
            assert (arr[:, 0] % 3600000 == 0).all(), (cop, lato, "ms non su ore piene")
            assert arr[-1, 0] < vault.ORA_FINE * 3600000, "righe del periodo chiuso nel file"
            h = (arr[:, 0] // 3600000).astype(np.int64) - H0
            ok = (h >= 0) & (h < nh)
            v = np.full(nh, np.nan)
            v[h[ok]] = arr[ok, 1]
            lat[lato] = v
            mancanti = {}
            for anno in (2021, 2022, 2023, 2024):
                a0 = max(int(h[0]) + H0, sc.giorno(anno, 1, 1) * 24)
                a1 = sc.giorno(anno + 1, 1, 1) * 24
                mancanti[anno] = int((a1 - a0) - int(np.isfinite(v[a0 - H0:a1 - H0]).sum()))
            a_righe.append({"moneta": cop, "lato": lato, "righe": int(len(arr)), "primo_giorno": sc.data(int((int(h[0]) + H0) // 24)),
                            **{f"ore_mancanti_{a}": x for a, x in mancanti.items()}})
        lu, co = lat["long"], lat["short"]
        tot = lu + co
        with np.errstate(all="ignore"):
            q = np.where(np.isfinite(tot) & (tot > 0), co / tot, np.nan)
        b_fuori[cop] = int((np.isfinite(q) & ((q < 0) | (q > 1))).sum()) + int((np.isfinite(lu) & (lu < 0)).sum() + (np.isfinite(co) & (co < 0)).sum())
        Q[cop] = q
        a0, a1 = sc.giorno(2021, 2, 24) * 24 - H0, sc.giorno(2021, 3, 1) * 24 - H0
        c[cop] = float(np.nanmean(q[a0:a1]))
    return Q, a_righe, b_fuori, c


def segnale_z(Q: dict, lun: np.ndarray, min_ore_giorno: int = 1) -> dict:
    """Z per ogni lunedi' (regole: m(c,g) media oraria del giorno; q7 = media dei 7 giorni prima; mu e sd (n-1) dei 90 valori da d-97 a d-8).
    ``min_ore_giorno``: ore minime perche' un giorno conti (le regole non lo dicono: 1; 12 solo per il controllo di sensibilita')."""
    base = H0 // 24
    nd = vault.GIORNO_FINE + 1 - base
    out = {}
    for cop in COIN:
        hv = np.full(nd * 24, np.nan)
        off = H0 - base * 24
        q = Q[cop][:nd * 24 - off]
        hv[off:off + len(q)] = q
        M = hv.reshape(nd, 24)
        n = np.isfinite(M).sum(axis=1)
        with np.errstate(all="ignore"):
            md = np.where(n >= min_ore_giorno, np.nansum(M, axis=1) / np.maximum(n, 1), np.nan)
        z, q7s, mus, sds, nvalidi, orem = (np.full(len(lun), np.nan) for _ in range(6))
        for k, d in enumerate(lun):
            j = int(d) - base
            if j - 97 < 0:
                continue
            w7 = md[j - 7:j]
            w90 = md[j - 97:j - 7]
            ore_mancanti = int((~np.isfinite(hv[(j - 7) * 24:j * 24])).sum())
            orem[k] = ore_mancanti
            v90 = w90[np.isfinite(w90)]
            nvalidi[k] = len(v90)
            if ore_mancanti > 12 or not np.isfinite(w7).any() or len(v90) < 2:
                continue
            q7 = float(np.nanmean(w7))
            mu, sd = float(v90.mean()), float(v90.std(ddof=1))
            q7s[k], mus[k], sds[k] = q7, mu, sd
            z[k] = (q7 - mu) / sd if sd > 0 else np.nan
        out[cop] = {"z": z, "q7": q7s, "mu": mus, "sd": sds, "giorni_validi_90": nvalidi, "ore_mancanti_7g": orem}
    zb, ze = out["tBTCUSD"]["z"], out["tETHUSD"]["z"]
    with np.errstate(all="ignore"):
        Z = np.nanmean(np.stack([zb, ze]), axis=0)
    Z[~np.isfinite(zb) & ~np.isfinite(ze)] = np.nan
    return {"Z": Z, "coin": out}


# ----------------------------------------------------------------------------- pesi e motore
def pesi_f5(fb7, U, sig, esp: float = ESP, tetto: float = TETTO) -> np.ndarray:
    ct = np.where(np.isfinite(sig) & U, -fb7, np.nan)
    W = vq.pesi_banda(ct, U, sig)
    return np.sign(W) * np.minimum(np.abs(W) * esp, tetto)


def regola(Z: np.ndarray, v: str) -> np.ndarray:
    s, alto = VARIANTI[v]["soglia"], VARIANTI[v]["verso"] == "alto"
    with np.errstate(invalid="ignore"):
        return np.isfinite(Z) & ((Z > s) if alto else (Z < s))


def pesi_btc_eth(inpos: np.ndarray, jb: int, je: int, S: int) -> np.ndarray:
    W = np.zeros((len(inpos), S))
    W[inpos, jb] = 0.5
    W[inpos, je] = 0.5
    return W


def serie_conto(c: dict, W: np.ndarray) -> pd.DataFrame:
    d = m.conto(W, c["R"], c["F"], c["costo"], c["dec"], c["simboli"])
    d.index = c["dec"]
    return d


def prepara() -> dict:
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    simboli, t0 = pan["simboli"], int(pan["t0"])
    assert int(ps["lunedi"][-1]) == ULTIMO_LUN and ULTIMO_LUN + 6 <= vault.GIORNO_FINE < ULTIMO_LUN + 13, int(ps["lunedi"][-1])
    kF = int(np.searchsorted(ps["lunedi"], se.INIZIO))
    lun = ps["lunedi"][kF:]
    idx = lun - t0
    return {"pan": pan, "ps": ps, "kF": kF, "lun": lun, "idx": idx, "costo": sc.costi_moneta(simboli), "sig": ot.sigma_30(pan, idx),
            "fb7": se.funding_7(pan, idx), "U": ps["U"][kF:], "R": ps["R"][kF:], "F": ps["F"][kF:], "simboli": simboli, "t0": t0}


def contesto(P: dict) -> dict:
    """Le settimane della prova (dal primo lunedi' con 97 giorni di dati), Z, e il conto ristretto a BTC ed ETH (uguale al conto intero: controllato)."""
    Q, a_righe, b_fuori, c_feb = carica_q()
    sg = segnale_z(Q, P["lun"])
    zv = np.isfinite(sg["Z"])
    k0 = int(np.flatnonzero(zv)[0])
    sim = P["simboli"]
    jb, je = sim.index("BTCUSDT"), sim.index("ETHUSDT")
    cc = {"R": P["R"], "F": P["F"], "dec": P["lun"], "costo": P["costo"], "simboli": sim}
    return {"Q": Q, "a": a_righe, "b": b_fuori, "c": c_feb, "sg": sg, "k0": k0, "jb": jb, "je": je, "cc": cc, "Z": sg["Z"]}


def serie_variante(P, X, inpos: np.ndarray) -> pd.DataFrame:
    W = pesi_btc_eth(inpos, X["jb"], X["je"], len(P["simboli"]))
    W[:X["k0"]] = 0
    return serie_conto(X["cc"], W)


def veloce(P, X):
    """Conto ristretto alle due colonne (per i 3.000 giri a caso); identico al conto intero (assert)."""
    j = [X["jb"], X["je"]]
    ck = {"R": P["R"][:, j], "F": P["F"][:, j], "dec": P["lun"], "costo": P["costo"][j], "simboli": [P["simboli"][i] for i in j]}

    def f(inpos):
        W = np.zeros((len(inpos), 2))
        W[inpos] = 0.5
        W[:X["k0"]] = 0
        return serie_conto(ck, W)["netto"].to_numpy()
    return f


# ----------------------------------------------------------------------------- fase 1
def fase1(log=print) -> dict:
    RIS.mkdir(exist_ok=True)
    P = prepara()
    X = contesto(P)
    lun, k0, Z = P["lun"], X["k0"], X["Z"]
    out = {"dati": {}}
    pd.DataFrame(X["a"]).to_csv(RIS / "controllo_a_righe_ore_mancanti.csv", index=False)
    fuori = {k: v for k, v in X["b"].items() if v > 0}
    out["dati"]["b_ore_con_q_fuori_0_1_o_quantita_negative"] = fuori
    c = X["c"]
    out["dati"]["c_q_media_feb2021_24_28"] = c
    out["dati"]["c_passato"] = bool(0.01 <= c["tBTCUSD"] <= 0.20 and 0.01 <= c["tETHUSD"] <= 0.50)
    out["dati"]["primo_lunedi"] = sc.data(int(lun[k0]))
    out["dati"]["ultimo_lunedi"] = sc.data(int(lun[-1]))
    out["dati"]["settimane"] = int(len(lun) - k0)
    zz = Z[k0:]
    out["dati"]["settimane_con_Z_mancante"] = int((~np.isfinite(zz)).sum())
    for cop in COIN:
        cc = X["sg"]["coin"][cop]
        out["dati"][f"{cop}_settimane_senza_z"] = int((~np.isfinite(cc["z"][k0:])).sum())
        out["dati"][f"{cop}_min_giorni_validi_su_90"] = int(np.nanmin(cc["giorni_validi_90"][k0:]))
        out["dati"][f"{cop}_max_ore_mancanti_7g"] = int(np.nanmax(cc["ore_mancanti_7g"][k0:]))
    pd.DataFrame({"lunedi": [sc.data(int(l)) for l in lun], "giorno": lun, "z_BTC": X["sg"]["coin"]["tBTCUSD"]["z"], "z_ETH": X["sg"]["coin"]["tETHUSD"]["z"],
                  "Z": Z, "q7_BTC": X["sg"]["coin"]["tBTCUSD"]["q7"], "q7_ETH": X["sg"]["coin"]["tETHUSD"]["q7"]}).iloc[k0:].to_csv(RIS / "serie_Z_per_settimana.csv", index=False)
    if not (out["dati"]["c_passato"] and not fuori):
        out["fermata"] = "controlli di dati"
        reg("controlli_dati", {}, 0, out["dati"], "FERMATA")
        (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
        return out
    reg("controlli_dati", {"controlli": "a,b,c (Ether 1%-50%)"}, int(len(lun) - k0), out["dati"], "passato")
    # sensibilita' sul segnale (nessun rendimento): giorno valido con almeno 12 ore invece di 1
    Z12 = segnale_z(X["Q"], lun, min_ore_giorno=12)["Z"]
    out["dati"]["sensibilita_min12ore_decisioni_diverse"] = {v: int((regola(Z, v)[k0:] != regola(Z12, v)[k0:]).sum()) for v in VARIANTI}
    # ------------------------------------------------------------------ serie e cancello 0
    pan, sim, t0 = P["pan"], P["simboli"], P["t0"]
    lun_ops = lun[k0:]
    Wf5 = pesi_f5(P["fb7"], P["U"], P["sig"])
    dF5 = serie_conto(X["cc"], Wf5)
    ctl = m.controllo_veloce_spese(X["cc"], Wf5)
    reg("controllo_spese_veloci", {}, len(Wf5), {"differenza_max": ctl}, "passato" if ctl < 1e-9 else "ATTENZIONE")
    giorni = np.arange(int(lun[0]), ULTIMO_LUN + 7, dtype=np.int64)
    ig = giorni - t0
    cg = {"R": sc.rendimenti(pan)[ig], "F": np.nan_to_num(pan["funding"][ig]), "dec": giorni, "costo": P["costo"], "simboli": sim}
    Ug = g1.universo_del_giorno(giorni, P["ps"]["lunedi"], P["ps"]["U"])
    Wg = m.pesi(-se.funding_7(pan, ig), Ug, ot.sigma_30(pan, ig))
    dg = g1.per_settimana(serie_conto(cg, Wg), giorni)
    sf5, sg1 = dF5.loc[lun_ops], dg.reindex(lun_ops).fillna(0.0)
    btc = pd.Series(P["R"][:, X["jb"]], index=lun)
    tenuto = serie_variante(P, X, np.ones(len(lun), bool)).loc[lun_ops]
    for nome, s in (("F5", sf5), ("G1", sg1), ("tenuto_50BTC_50ETH", tenuto)):
        vault.controlla_serie(s, "settimane")
        s.to_csv(RIS / f"settimane_{nome}.csv.gz")
    f5 = 0
    out["riferimenti"] = {"F5": m.misure(sf5, btc), "G1": m.misure(sg1, btc), "tenuto": m.misure(tenuto, btc)}
    reg("F5", {"esposizione": 3.0, "tetto": TETTO}, len(sf5), {k: out["riferimenti"]["F5"][k] for k in ("sharpe", "annuo", "discesa_max")}, "calcolata")
    reg("tenuto_50BTC_50ETH", {}, len(tenuto), {k: out["riferimenti"]["tenuto"][k] for k in ("sharpe", "annuo", "discesa_max")}, "calcolata")
    ser = {}
    veloce_ = veloce(P, X)
    for v in VARIANTI:
        try:
            inpos = regola(Z, v)
            s = serie_variante(P, X, inpos).loc[lun_ops]
            assert np.abs(veloce_(inpos)[k0:] - s["netto"].to_numpy()).max() < 1e-12, "conto ristretto diverso dal conto intero"
            vault.controlla_serie(s, "settimane")
            s.to_csv(RIS / f"settimane_{v}.csv.gz")
            ser[v] = s
            ip = inpos[k0:]
            o = {"settimane": int(len(s)), "in_posizione": int(ip.sum()), "quota_in_posizione": float(ip.mean()),
                 "corr_F5": corr(s["netto"], sf5["netto"]), "corr_G1": corr(s["netto"], sg1["netto"]), "corr_Bitcoin_tenuto": corr(s["netto"], btc.reindex(lun_ops)),
                 "corr_50_50_tenuti": corr(s["netto"], tenuto["netto"])}
            stop = []
            if o["corr_F5"] > 0.30:
                stop.append(f"correlazione con F5 {o['corr_F5']:.2f} sopra 0,30")
            o["si_ferma"], o["motivi"] = bool(stop), stop
            o["e_il_bitcoin_con_contanti"] = bool(o["corr_50_50_tenuti"] > 0.85)
            out[v] = o
            reg(f"{v}_cancello0", {**VARIANTI[v]}, o["settimane"], {k: x for k, x in o.items() if k != "motivi"}, "FERMATA" if stop else "passato", "; ".join(stop))
            if stop:
                reg(v, VARIANTI[v], 0, {}, "non_calcolata", "fermata dal cancello 0 (correlazione con F5)")
        except Exception as e:  # noqa: BLE001
            reg(v, VARIANTI[v], 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
            raise
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    return out


# ----------------------------------------------------------------------------- calcolo
def calcolo(log=print) -> int:
    g = json.loads((RIS / "cancello0.json").read_text())
    if "fermata" in g:
        print("controlli di dati: fermata")
        return 1
    P = prepara()
    X = contesto(P)
    lun, k0, Z = P["lun"], X["k0"], X["Z"]
    lun_ops = lun[k0:]
    btc = pd.Series(P["R"][:, X["jb"]], index=lun)
    rd = lambda n: pd.read_csv(RIS / f"settimane_{n}.csv.gz", index_col=0)  # noqa: E731
    sf5, tenuto = rd("F5"), rd("tenuto_50BTC_50ETH")
    ref = m2.comp_ref(sf5["netto"], btc.reindex(lun_ops))
    mf5, mt = g["riferimenti"]["F5"], g["riferimenti"]["tenuto"]
    veloce_ = veloce(P, X)
    res, ser = {}, {}
    mean_h = float(tenuto["netto"].mean())
    for v in VARIANTI:
        if g[v]["si_ferma"]:
            continue
        s = rd(v)
        ser[v] = s["netto"]
        inpos = regola(Z, v)
        ip = inpos[k0:]
        mi = m.misure(s, btc)
        mi.update({k: g[v][k] for k in ("in_posizione", "quota_in_posizione", "corr_F5", "corr_G1", "corr_Bitcoin_tenuto", "corr_50_50_tenuti")})
        date = pd.to_datetime(s.index.to_numpy() * 86400, unit="s")
        mi["settimane_in_posizione_per_anno"] = {int(a): int(ip[date.year == a].sum()) for a in sorted(set(date.year))}
        mi["costo_medio_per_giro"] = float(s["spese"].sum() / max(1e-12, s["giro"].sum()))
        res[v] = mi
    # --- a caso (Z mescolati fra le settimane, 1.000 volte, semi 401+i)
    for v in res:
        reali = float(ser[v].mean() * 52)
        ann, shs = [], []
        for i in range(GIRI):
            rng = np.random.default_rng(SEME_CASO + i)
            Zp = Z.copy()
            Zp[k0:] = rng.permutation(Z[k0:])
            x = veloce_(regola(Zp, v))[k0:]
            ann.append(x.mean() * 52)
            shs.append(m.sh(x))
        res[v]["caso"] = {"p95_annuo": float(np.percentile(ann, 95)), "mediana_annuo": float(np.median(ann)), "reale_annuo": reali,
                          "percentile_del_reale": float((np.array(ann) < reali).mean() * 100), "p95_sharpe": float(np.percentile(shs, 95))}
        prove.registra(ID, f"{v}_a_caso", {"giri": GIRI, "semi": f"{SEME_CASO}+i", "misura": "netto medio annuo"}, "settimana", GIRI, res[v]["caso"], "controllo", seme=f"{SEME_CASO}+i")
    # --- esame in vigore (famiglia nuova)
    sm, soli = ast.mazzo(None)
    sm = {k: x[x.index <= ULTIMO_LUN] for k, x in sm.items()}
    nuove = {f"235 {v}": ser[v] for v in ser}
    ex = ast.esame(nuove, {k: None for k in nuove}, base=(sm, soli)) if nuove else {"candidate": {}}
    for v in res:
        mi, s = res[v], ser[v]
        e = ex["candidate"][f"235 {v}"]
        mi["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        mi["esame"]["gruppo"] = e["gruppo"]
        mi["esame_non_ufficiale_regola_fino_al_27_novembre"] = e["non_ufficiali"]["regola_fino_al_27_novembre"]
        # 1: ogni anno positivo (almeno 8 settimane in posizione), t robusto 3, Sharpe corretto 0,80
        anni = {a: ("non misurabile" if mi["settimane_in_posizione_per_anno"].get(a, 0) < 8 else float(x)) for a, x in mi["per_anno"].items()}
        for a in (2021, 2022, 2023, 2024):
            anni.setdefault(a, "non misurabile")
        ok_anni = all(isinstance(x, float) and x > 0 for x in anni.values())
        c1 = bool(mi["annuo"] > 0 and ok_anni and mi["esame"]["t"] >= 3 and mi["esame"]["probabilita"] >= 0.80)
        # 2: a mercato fermo
        q = mi["quota_in_posizione"]
        adj = s - q * mean_h
        r = ast.rapporto_robusto(adj, ast.RITARDI)
        sd = float(adj.std(ddof=1))
        t_rob = float(adj.mean() / sd * np.sqrt(len(adj) * r)) if sd > 0 else 0.0
        mi["mercato_fermo"] = {"quota": q, "media_settimanale_tenuto": mean_h, "media_settimanale_residua": float(adj.mean()), "annuo_residuo": float(adj.mean() * 52),
                               "t_semplice": float(adj.mean() / sd * np.sqrt(len(adj))) if sd > 0 else 0.0, "t_robusto": t_rob, "rapporto": r}
        c2 = bool(adj.mean() > 0 and t_rob >= 2)
        # 3
        c3 = bool(0.12 <= q <= 0.80 and mi["in_posizione"] >= 25)
        # 4
        mi["discesa_tenuto"], mi["differenza_discesa_vs_tenuto"] = mt["discesa_max"], mi["discesa_max"] - mt["discesa_max"]
        c4 = bool(mi["discesa_max"] > mt["discesa_max"])
        # 5
        c5 = bool(mi["caso"]["reale_annuo"] > mi["caso"]["p95_annuo"])
        # 6: compagne, quota fissa 20%
        mix = 0.8 * sf5["netto"] + 0.2 * s
        c6d = {"sharpe_mix": m.sh(mix), "sharpe_F5": m.sh(sf5["netto"]), "sharpe_F5_piu_20_Bitcoin": m.sh(ref), "discesa_mix": m.disc(mix),
               "discesa_F5": m.disc(sf5["netto"]), "discesa_F5_piu_20_Bitcoin": m.disc(ref)}
        c6d["batte_F5"], c6d["batte_F5_piu_20_Bitcoin"] = bool(c6d["sharpe_mix"] > c6d["sharpe_F5"]), bool(c6d["sharpe_mix"] > c6d["sharpe_F5_piu_20_Bitcoin"])
        c6d["discesa_non_peggiore_di_5_punti_vs_F5"] = bool(c6d["discesa_mix"] >= c6d["discesa_F5"] - 0.05)
        c6d["discesa_non_peggiore_di_5_punti_vs_F5_piu_20_Bitcoin"] = bool(c6d["discesa_mix"] >= c6d["discesa_F5_piu_20_Bitcoin"] - 0.05)
        mi["compagne"] = c6d
        c6 = bool(c6d["batte_F5"] and c6d["batte_F5_piu_20_Bitcoin"] and c6d["discesa_non_peggiore_di_5_punti_vs_F5"])
        mi["anni_condizione1"] = anni
        mi["punti"] = {"1_netto_anni_t3_sharpe_corretto_080": c1, "2_a_mercato_fermo_t2": c2, "3_posizione_12_80_e_25": c3, "4_discesa_minore_del_tenuto": c4,
                       "5_sopra_p95_mescolato": c5, "6_compagne": c6}
        mi["promettente"] = bool(all(mi["punti"].values()))
        reg(v, {**VARIANTI[v], "pesi": "50% BTC + 50% ETH, leva 1", "esecuzione": "lunedi 00:00 a limite"}, len(s),
            {k: mi[k] for k in ("sharpe", "annuo", "discesa_max", "composto_annuo", "corr_F5", "corr_G1", "spese_annue", "funding_annuo", "giro_medio", "quota_in_posizione")}, "calcolata")
        reg(f"{v}_esame", {}, 0, {"esame": mi["esame"], "punti": mi["punti"], "mercato_fermo": mi["mercato_fermo"]}, "promettente" if mi["promettente"] else "non_promettente")
    (RIS / "risultati.json").write_text(json.dumps({"riferimenti": g["riferimenti"], "varianti": res, "cancello0": {v: g[v] for v in VARIANTI},
                                                      "dati": g["dati"], "settimane": int(len(lun_ops)), "primo_lunedi": sc.data(int(lun_ops[0])),
                                                      "ultimo_lunedi": sc.data(int(lun_ops[-1]))}, indent=1, default=str), encoding="utf-8")
    for v, mi in res.items():
        print(v, f"pos {mi['in_posizione']} ({100*mi['quota_in_posizione']:.0f}%) Sharpe {mi['sharpe']:.2f} annuo {100*mi['annuo']:+.1f}% disc {100*mi['discesa_max']:.1f}% "
              f"anni { {a: round(100*x, 1) for a, x in mi['per_anno'].items()} } t {mi['esame']['t']:.2f} p {mi['esame']['probabilita']:.2f}")
        print("  punti", mi["punti"], "PROMETTENTE" if mi["promettente"] else "non promettente")
    return 0


if __name__ == "__main__":
    try:
        a = sys.argv[1:] or ["fase1"]
        if a[0] == "fase1":
            r = fase1()
            print("FASE 1:", "FERMATA " + str(r.get("fermata", "")) if "fermata" in r else "controlli di dati passati")
            print({k: v for k, v in r["dati"].items()})
            for v in VARIANTI:
                if v in r:
                    print(v, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in r[v].items()})
        else:
            raise SystemExit(calcolo())
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        reg("errore", {}, 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
        raise
