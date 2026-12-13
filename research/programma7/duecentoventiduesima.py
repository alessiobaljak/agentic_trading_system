"""Prova 222 (DUECENTOVENTIDUESIMA.md, regole 116bf4e): l'illusione del prezzo basso, il prezzo per unita' fra le monete, a settimana.
Segnale = ln(P), P = chiusura della domenica / moltiplicatore del nome (1000, 10000, 1000000, 1M); long il piu' alto, short il piu' basso.
Solo sviluppo (research/VAULT.md). Motore come la 218 (214). Uso: python3 -m research.programma7.duecentoventiduesima [cancello|prova]
"""
from __future__ import annotations

import json
import re
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantaseiesima import composto_senza_migliore, misure
from research.programma7.centottantatreesima import nw_t
from research.programma7.duecentoquattordicesima import prepara, anni_di

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoventiduesima"
SEME = 222
ID = "duecentoventiduesima"
N_GIRI = 200
MIN_MON = 40
ENTRA, RESTA = 0.20, 0.40
INIZIO_GIORNI = int((np.datetime64("2022-01-03") - np.datetime64("1970-01-01")).astype(int))


def moltiplicatore(nome: str) -> float:
    """Moltiplicatore all'inizio del nome del contratto: 1000000, 10000, 1000 o 1M; altrimenti 1 (1INCH resta 1)."""
    for pref, m in (("1000000", 1e6), ("10000", 1e4), ("1000", 1e3), ("1M", 1e6)):
        if nome.startswith(pref):
            return m
    return 1.0


def segnale_prezzo(pan, simboli, lun):
    """ln(P) della domenica m-1 per ogni lunedi' (K x S); NaN se P non e' positivo o se P e' cambiato di piu' di 10 volte nel giorno m-1 rispetto a m-2."""
    mult = np.array([moltiplicatore(s) for s in simboli])
    C = pan["close"]
    with np.errstate(all="ignore"):
        P = C / mult[None, :]
        rap = P[1:] / P[:-1]
    K, S = len(lun), C.shape[1]
    out = np.full((K, S), np.nan)
    salti = 0
    for k, m in enumerate(lun):
        m = int(m)
        if m - 2 < 0:
            continue
        p = P[m - 1].copy()
        p[~np.isfinite(p) | (p <= 0)] = np.nan
        r = rap[m - 2]
        salto = np.isfinite(r) & ((r > 10) | (r < 0.1))
        salti += int(salto.sum())
        p[salto] = np.nan
        with np.errstate(all="ignore"):
            out[k] = np.log(p)
    return out, mult, salti


def pesi_banda_terzi(ct, vol, U, sig):
    """Come pesi_banda (20/40, inverso di sigma, ogni lato somma 1) ma i ranghi dentro i terzi per volume in dollari a 30 giorni.
    Lettura: terzi = array_split dell'ordine di volume (stabile); il rango percentuale e' dentro il terzo; la memoria della banda e' per moneta.
    I pesi inverso di sigma si normalizzano su tutto il lato (non per terzo)."""
    from research.programma6 import terza as te
    W, S = ct.shape
    out = np.zeros((W, S))
    lunghi, corti = set(), set()
    for k in range(W):
        idx = np.flatnonzero(U[k] & np.isfinite(ct[k]) & np.isfinite(sig[k]) & (sig[k] > 0) & np.isfinite(vol[k]))
        if len(idx) < max(te.MIN_MONETE, MIN_MON):
            lunghi, corti = set(), set()
            continue
        ordine = idx[np.argsort(vol[k, idx], kind="stable")]
        rango = {}
        for parte in np.array_split(ordine, 3):
            pr = pd.Series(ct[k, parte]).rank(pct=True).to_numpy()
            rango.update(dict(zip(parte.tolist(), pr)))
        lunghi = {j for j in lunghi if rango.get(j, 0) >= 1 - RESTA} | {j for j, p in rango.items() if p > 1 - ENTRA}
        corti = {j for j in corti if rango.get(j, 1) <= RESTA} | {j for j, p in rango.items() if p <= ENTRA}
        for lato, segno in ((sorted(lunghi), 1.0), (sorted(corti), -1.0)):
            if lato:
                inv = 1.0 / sig[k, lato]
                out[k, lato] = segno * inv / inv.sum()
    return out


def main(modo: str) -> int:
    from research.programma6 import asticella as ast, ventiquattresima as vq
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, sig, S7, lun, se, sc, te = prepara()
    lun_all = ps["lunedi"]
    K, S = len(lun_all), len(ps["simboli"])
    LP, mult, salti = segnale_prezzo(pan, ps["simboli"], lun)
    C = pan["close"]
    # volume in dollari a 30 giorni (come fattori_lunedi: media di quote_volume dei 30 giorni m-30..m-1, almeno 24 giorni)
    V = pan["quote_volume"]
    VOL = np.full((K, S), np.nan)
    MAXG = np.full((K, S), np.nan)
    R28 = np.full((K, S), np.nan)
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for k, m in enumerate(lun):
            m = int(m)
            if m - 30 < 0:
                continue
            v30 = V[m - 30:m]
            kk = np.isfinite(v30).sum(axis=0)
            vm = np.nanmean(v30, axis=0)
            VOL[k] = np.where((kk >= 24) & (vm > 0), np.log(vm), np.nan)
            rd = C[m - 7:m] / C[m - 8:m - 1] - 1          # 7 rendimenti giornalieri fino alla domenica
            MAXG[k] = np.nanmax(np.where(np.isfinite(rd), rd, -np.inf), axis=0)
            MAXG[k][~np.isfinite(MAXG[k])] = np.nan
            R28[k] = C[m - 1] / C[m - 29] - 1
    base = ps["U"] & np.isfinite(sig) & (sig > 0) & np.isfinite(LP)
    nb = base.sum(axis=1)
    inper = (lun_all >= INIZIO_GIORNI) & (lun_all + 6 <= vault.GIORNO_FINE)
    valido = nb >= MIN_MON
    righe = np.flatnonzero(inper & valido)
    saltati = [int(lun_all[k]) for k in np.flatnonzero(inper & ~valido)]
    assert int(lun_all[righe[-1]]) + 6 <= vault.GIORNO_FINE
    lg = lun_all[righe]
    anni_tot = len(righe) * 7 / 365.25
    rok = np.zeros(K, bool)
    rok[righe] = True
    LPr = np.where(rok[:, None] & base, LP, np.nan)
    W5 = np.where(rok[:, None], ctx["W5"], 0.0)
    WA = vq.pesi_banda(LPr, ps["U"], sig)
    VOLr = np.where(rok[:, None], VOL, np.nan)
    WB = pesi_banda_terzi(LPr, VOLr, ps["U"], sig)
    # C: ribilanciata ogni 4 settimane giudicate; la memoria della banda passa solo da un ribilanciamento al successivo
    reb = righe[::4]
    LPc = np.full_like(LPr, np.nan)
    LPc[reb] = LPr[reb]
    sub = vq.pesi_banda(LPr[reb], ps["U"][reb], sig[reb])
    WC = np.zeros_like(WA)
    WC[reb] = sub
    ultimo = None
    for k in righe:
        if k in set(reb.tolist()):
            ultimo = WC[k].copy()
        WC[k] = ultimo
    Wop = vq.pesi_banda(-LPr, ps["U"], sig)
    W = {"F5": W5, "A": WA, "B": WB, "C": WC}
    # ---------- cancello 0 ----------
    giro = lambda M: np.abs(np.diff(np.vstack([np.zeros((1, M.shape[1])), M[righe]]), axis=0)).sum(axis=1)
    canc = {"settimane_giudicate": len(righe), "primo_lunedi_giorni": int(lg[0]), "ultimo_lunedi_giorni": int(lg[-1]), "lunedi_saltati_meno_di_40_monete": saltati,
            "salti_di_prezzo_oltre_10_volte_monete_giorno_nel_pannello_totale": salti,
            "monete_con_P_min_med_max": [int(nb[righe].min()), float(nb[righe].mean()), int(nb[righe].max())],
            "monete_con_moltiplicatore": {s: float(m) for s, m in zip(ps["simboli"], mult) if m != 1.0},
            "F5": {"giro_medio_peso": float(giro(W5).mean()), "monete_lungo": float((W5[righe] > 0).sum(axis=1).mean()), "monete_corto": float((W5[righe] < 0).sum(axis=1).mean())}}
    for n in ("A", "B", "C"):
        Wn = W[n]
        stesso, rho, rvol, rmax, rmom = [], [], [], [], []
        for k in righe:
            v = Wn[k] != 0
            f = W5[k] != 0
            if v.any():
                stesso.append(float((np.sign(Wn[k, v]) == np.sign(W5[k, v]))[f[v]].sum() / v.sum()))
            gg = LPr[k]
            u = np.flatnonzero(base[k] & np.isfinite(S7[k]))
            rho.append(float(pd.Series(gg[u]).corr(pd.Series(-S7[k, u]), method="spearman")))
            for lista, X in ((rvol, VOL), (rmax, MAXG), (rmom, R28)):
                u2 = np.flatnonzero(base[k] & np.isfinite(X[k]))
                lista.append(float(pd.Series(gg[u2]).corr(pd.Series(X[k, u2]), method="spearman")))
        c = {"quota_stesso_lato_di_F5": float(np.mean(stesso)), "corr_rango_segnale_con_F5_(-S7)": float(np.nanmean(rho)),
             "corr_rango_segnale_con_ln_volume_30g": float(np.nanmean(rvol)), "corr_rango_segnale_con_MAX_7g": float(np.nanmean(rmax)),
             "corr_rango_segnale_con_rendimento_28g": float(np.nanmean(rmom)),
             "monete_lungo": float((Wn[righe] > 0).sum(axis=1).mean()), "monete_corto": float((Wn[righe] < 0).sum(axis=1).mean()),
             "giro_medio_peso": float(giro(Wn).mean()), "giro_F5": canc["F5"]["giro_medio_peso"]}
        ferma, nota = [], []
        if c["quota_stesso_lato_di_F5"] > 0.35:
            ferma.append("stesso lato sopra 35%")
        if c["corr_rango_segnale_con_F5_(-S7)"] < -0.3 or c["corr_rango_segnale_con_F5_(-S7)"] > 0.5:
            ferma.append("correlazione con F5 fuori da -0,3..+0,5")
        if abs(c["corr_rango_segnale_con_ln_volume_30g"]) > 0.6 and n != "B":
            ferma.append("correlazione con ln(volume) sopra 0,6 in valore assoluto: e' la dimensione, vale solo B")
        if abs(c["corr_rango_segnale_con_MAX_7g"]) > 0.6:
            ferma.append("correlazione con MAX sopra 0,6 in valore assoluto")
        if abs(c["corr_rango_segnale_con_rendimento_28g"]) > 0.6:
            ferma.append("correlazione con il rendimento a 28 giorni sopra 0,6 in valore assoluto (gia' provato)")
        # lettura firmata (solo positiva) accanto, per dire se la scelta del valore assoluto cambia l'esito
        c["motivi_di_stop"], c["passa"] = ferma, not ferma
        canc[n] = c
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    log("[cancello 0] " + json.dumps({n: {k_: (round(v_, 3) if isinstance(v_, float) else v_) for k_, v_ in canc[n].items()} for n in ("A", "B", "C")}, default=b.conv)[:1800])
    log(f"settimane {len(righe)}, saltati {saltati}, salti_di_prezzo {salti}, monete P min/med/max {canc['monete_con_P_min_med_max']}")
    if modo == "cancello":
        return 0
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    pc = {"esposizione": "200% (ogni lato 100%)", "banda": "entra 20%, esce sotto 40%", "spese": "a limite (0,02%) poi a mercato (0,05%)", "periodo": f"giudicato dal giorno {int(lg[0])} (sviluppo)",
          "dato": "ln(chiusura domenica / moltiplicatore del nome), long il piu' alto"}
    par = {"F5": pc | {"pesi": "F5 inverso volatilita 30 giorni"}, "A": pc | {"segnale": "ln P, 20% per lato"},
           "B": pc | {"segnale": "ln P dentro i terzi per volume dollari 30g"}, "C": pc | {"segnale": "ln P, ribilanciata ogni 4 settimane"},
           "opposto_di_A": pc | {"segnale": "-ln P (riferimento non giudicato)"}}
    Wtutti = dict(W, opposto_di_A=Wop)
    ser, info = {}, {}
    for nome, Wm in Wtutti.items():
        tv = time.time()
        try:
            d = b.conta(dict(ctx, W5=Wm), 1.0)
            d = d.loc[d.index.isin(lg)].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{'riferimento' if nome == 'F5' else nome}.csv.gz")
            ser[nome] = x
            m = misure(x, anni_tot)
            a_ = anni_di(d.index)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()), "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "spese_per_anno": {int(a): float(d["spese"][a_ == a].mean() * 52) for a in np.unique(a_)},
                  "funding_per_anno": {int(a): float(d["funding"][a_ == a].mean() * 52) for a in np.unique(a_)}}
            info[nome] = m
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    # ---------- controlli contro il caso: ranghi mescolati dentro lo stesso lunedi' ----------
    sh = {"A": [], "B": [], "C": []}
    tv = time.time()
    for i in range(N_GIRI):
        rng = np.random.default_rng(SEME + i)
        M = np.full_like(LPr, np.nan)
        for k in righe:
            idx = np.flatnonzero(np.isfinite(LPr[k]))
            M[k, idx] = LPr[k, rng.permutation(idx)]
        WAr = vq.pesi_banda(M, ps["U"], sig)
        WBr = pesi_banda_terzi(M, VOLr, ps["U"], sig)
        WCr = np.zeros_like(WAr)
        sr = vq.pesi_banda(M[reb], ps["U"][reb], sig[reb])
        WCr[reb] = sr
        ult = None
        rebs = set(reb.tolist())
        for k in righe:
            if k in rebs:
                ult = WCr[k].copy()
            WCr[k] = ult
        for n, Wm in (("A", WAr), ("B", WBr), ("C", WCr)):
            d = b.conta(dict(ctx, W5=Wm), 1.0)
            sh[n].append(float(te.numeri_settimana(d.loc[d.index.isin(lg)]["netto"])["sharpe"]))
        if i % 20 == 19:
            log(f"[controlli] {i + 1}/{N_GIRI} {time.time() - tv:.0f}s")
    mesc = {}
    for n in ("A", "B", "C"):
        a = np.array(sh[n])
        s = info[n]["sharpe_52"]
        mesc[n] = {"media": float(a.mean()), "p50": float(np.percentile(a, 50)), "p95": float(np.percentile(a, 95)), "massimo": float(a.max()),
                   "percentile_della_variante": float((a < s).mean() * 100), "sharpe_variante": s, "sharpe_controlli": a.tolist()}
    (RIS / "controlli.json").write_text(json.dumps(mesc, indent=1))
    # ---------- esame in vigore ----------
    ultimo_l = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_l] for n, s in serie_m.items()}
    mis = lambda nome: {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}
    nomi_es = ("A", "B", "C", "F5")
    ex = ast.esame({f"222 {n}": ser[n] for n in nomi_es}, {f"222 {n}": mis(n) for n in nomi_es}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=b.conv))
    iv = {n: ex["candidate"][f"222 {n}"]["in_vigore"] for n in nomi_es}
    # ---------- confronti ----------
    rif = ser["F5"]
    conf, esiti = {}, {}
    for nome in ("A", "B", "C"):
        v = ser[nome]
        mm = misure(0.75 * rif + 0.25 * v, anni_tot)
        corr_f5 = float(np.corrcoef(v.to_numpy(), rif.to_numpy())[0, 1])
        mi, mr = info[nome], info["F5"]
        ivn = iv[nome]
        sh_ok = bool(mi["sharpe_52"] >= 0.80)
        t_ok = bool(float(ivn["t"]) >= 3)
        anni_ok = bool(ivn["ogni_anno_positivo"])
        esame_ok = bool(str(ivn["esito"]).upper().startswith("PROMETTENTE"))
        cond = {"1_sharpe_0,80_t_3_ogni_anno_positivo": sh_ok and t_ok and anni_ok, "1b_esame_in_vigore_promettente": esame_ok,
                "2_miscela_75_25": bool(mm["sharpe_52"] >= mr["sharpe_52"] + 0.10 and mm["discesa_max"] >= mr["discesa_max"] - 0.03),
                "3_correlazione_con_F5_max_0,3": bool(corr_f5 <= 0.3),
                "4_sopra_p95_controlli": bool(mesc[nome]["sharpe_variante"] > mesc[nome]["p95"]), "5_cancello0": bool(canc[nome]["passa"])}
        conf[nome] = {"condizioni": cond, "tutte": bool(all(cond.values())),
                      "esame_in_vigore": {k: ivn[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")},
                      "miscela_75_25": {k: mm[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")},
                      "correlazione_con_F5": corr_f5, "percentile_controlli": mesc[nome]["percentile_della_variante"]}
    # promettente = A o B soddisfa tutte le condizioni; C e' solo informativa (condizione 1 e' scritta per A o B)
    prom = bool(conf["A"]["tutte"] or conf["B"]["tutte"])
    esiti = {n: ("promettente" if (conf[n]["tutte"] and n in ("A", "B")) else "non promettente") for n in ("A", "B", "C")}
    conf["F5"] = {"esame_in_vigore": {k: iv["F5"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}}
    conf["opposto_di_A"] = {"correlazione_con_F5": float(np.corrcoef(ser["opposto_di_A"], rif)[0, 1])}
    for nome in Wtutti:
        rr = info[nome]
        mreg = {k: rr[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio", "composto_senza_settimana_migliore")}
        mreg["per_anno_composto"] = rr["per_anno_composto"]
        if nome in ("A", "B", "C"):
            mreg |= {"esame_in_vigore": {k: iv[nome][k] for k in ("esito", "probabilita", "t")}, "condizioni": conf[nome]["condizioni"], "percentile_controlli": mesc[nome]["percentile_della_variante"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo sviluppo; ln(P) prezzo per unita'; settimane uguali per tutte", seme=SEME, commit=cm)
    prove.registra(ID, "controlli_rango_mescolato", {"giri": N_GIRI, "semi": f"{SEME}+i"}, scala, len(righe),
                   {n: {k: v for k, v in mesc[n].items() if k != "sharpe_controlli"} for n in mesc}, "riferimento", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "misure": info, "confronto": conf, "esiti": esiti, "promettente_A_o_B": prom,
                                                     "controlli": {n: {k: v for k, v in mesc[n].items() if k != "sharpe_controlli"} for n in mesc}}, indent=1, default=b.conv))
    for nome in ("A", "B", "C"):
        c = conf[nome]
        log(f"{nome} {esiti[nome]} {c['condizioni']} perc {c['percentile_controlli']:.0f} corrF5 {c['correlazione_con_F5']:.2f} t {c['esame_in_vigore']['t']:.2f}")
    log(f"PROMETTENTE (A o B, tutte le condizioni): {prom}; FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
