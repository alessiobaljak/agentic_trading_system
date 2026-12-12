"""Prova 207 (DUECENTOSETTESIMA.md, regole 06d5b5b/f4caa14): le monete forti nei mercati in salita, solo acquisto, a settimana; miscela 75/25 con F5.
Periodo di sviluppo soltanto (research/VAULT.md): dati solo da research/src/vault.py. Motore = quello della 174 (conta: spese a limite, funding vero).

Uso (dalla radice del repo):  python3 -m research.programma7.duecentosettesima
Scrive in research/programma7/risultati_duecentosettesima/ e in research/trials/duecentosettesima.csv.
"""
from __future__ import annotations

import json
import math
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantatreesima import nw_t

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettesima"
SEME = 207
ID = "duecentosettesima"
MOMENTO_G, MASSIMO_G, MEDIA_BTC, STORIA_G, TETTO = 28, 90, 100, 90, 0.25
PESI_MISCELA = {"principale": 0.75, "sens_10": 0.90, "sens_40": 0.60}     # peso di F5; MF = il resto


def segnali_mf(pan: dict, lun: np.ndarray) -> tuple:
    """Segnali A (momento 28 giorni) e B (chiusura / massimo 90 giorni) alla chiusura della domenica (riga lun-1), validita' (90 chiusure valide
    negli ultimi 90 giorni fino alla domenica) e interruttore R (chiusura BTC della domenica > media semplice delle ultime 100 chiusure, domenica compresa)."""
    C = pan["close"]
    W, S = len(lun), C.shape[1]
    A = np.full((W, S), np.nan)
    Bv = np.full((W, S), np.nan)
    ok = np.zeros((W, S), bool)
    R = np.zeros(W, bool)
    jb = list(pan["simboli"]).index("BTCUSDT")
    for k, m in enumerate(lun):
        dom = int(m) - 1
        if dom - MEDIA_BTC < 0:          # storia del pannello troppo corta: settimana non ammessa (prima del 2021)
            continue
        fin = np.isfinite(C[dom - MASSIMO_G + 1: dom + 1])
        ok[k] = fin.all(axis=0)
        with np.errstate(invalid="ignore", divide="ignore"):
            A[k] = C[dom] / C[dom - MOMENTO_G] - 1
            Bv[k] = C[dom] / np.nanmax(C[dom - MASSIMO_G + 1: dom + 1], axis=0)
        fb = C[dom - MEDIA_BTC + 1: dom + 1, jb]
        R[k] = bool(np.isfinite(fb).all() and C[dom, jb] > fb.mean())
    return A, Bv, ok, R


def pesi_lungo(sig_seg: np.ndarray, ok: np.ndarray, R: np.ndarray, U: np.ndarray, sig: np.ndarray) -> np.ndarray:
    """Solo acquisto: con R = 1 il 20% piu' alto (entra nel 20%, esce sotto il 40%, come F5), inverso della volatilita' a 30 giorni, somma 100%,
    tetto 25% a moneta (taglio). Con R = 0, o con meno di MIN_MONETE monete, tutto in contanti e la banda riparte da zero."""
    from research.programma6 import terza as te, ventiquattresima as vq
    W, S = sig_seg.shape
    out = np.zeros((W, S))
    lunghi: set = set()
    for k in range(W):
        if not R[k]:
            lunghi = set()
            continue
        idx = np.flatnonzero(U[k] & ok[k] & np.isfinite(sig_seg[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) < te.MIN_MONETE:
            lunghi = set()
            continue
        pr = pd.Series(sig_seg[k, idx]).rank(pct=True).to_numpy()
        rango = dict(zip(idx.tolist(), pr))
        lunghi = {j for j in lunghi if rango.get(j, 0) >= 1 - vq.RESTA} | {j for j, p in rango.items() if p > 1 - vq.ENTRA}
        lato = sorted(lunghi)
        if lato:
            inv = 1.0 / sig[k, lato]
            out[k, lato] = np.minimum(inv / inv.sum(), TETTO)
    return out


def misure(x: pd.Series, anni_tot: float) -> dict:
    from research.programma6 import asticella as ast, terza as te
    v = x.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + v)])
    comp = float(eq[-1] - 1)
    n = te.numeri_settimana(x)
    i = int(np.argmax(v))
    return {"settimane": len(v), "rendimento_composto": comp, "annuo_composto": float((1 + comp) ** (1 / anni_tot) - 1) if comp > -1 else -1.0,
            "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()), "sharpe_52": n["sharpe"], "asimmetria": n["asimmetria"], "curtosi": n["curtosi"],
            "per_anno_composto": ast.per_anno_composto(x), "composto_senza_settimana_migliore": float(np.prod(np.delete(1 + v, i)) - 1)}


def sharpe(v: np.ndarray) -> float:
    return float(v.mean() / v.std(ddof=1) * math.sqrt(52))


def main() -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te, ottava as ot, ventiquattresima as vq
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    ctx = {"pan": pan, "ps": ps, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    lg = ps["lunedi"][righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE, "una settimana esce dal periodo di sviluppo"
    anni_tot = len(righe) * 7 / 365.25
    A, Bv, ok, Rb = segnali_mf(pan, lun)
    seg = {"A": A, "B": Bv}
    Wm = {n: pesi_lungo(s, ok, Rb, ps["U"], sig) for n, s in seg.items()}
    Wf5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)
    log(f"[pronto] {time.time() - t0:.0f}s settimane {len(righe)} {sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} commit {cm}")

    # ---------- cancello 0 (descrittivo, senza rendimenti) ----------
    g0 = {"quota_lunedi_con_R_1": float(Rb[righe].mean()), "lunedi": int(len(righe))}
    for n in ("A", "B"):
        W_ = Wm[n][righe]
        elig = np.array([int((ps["U"][r] & ok[r] & np.isfinite(seg[n][r]) & np.isfinite(sig[r]) & (sig[r] > 0)).sum()) for r in righe])
        sett = np.flatnonzero((W_ > 0).any(axis=1))
        nel_lungo, nel_corto, rho = [], [], []
        for k in sett:
            r = righe[k]
            mf = W_[k] > 0
            nel_lungo.append(float((mf & (Wf5[r] > 0)).sum() / mf.sum()))
            nel_corto.append(float((mf & (Wf5[r] < 0)).sum() / mf.sum()))
        for r in righe[Rb[righe]]:
            idx = np.flatnonzero(ps["U"][r] & ok[r] & np.isfinite(seg[n][r]) & np.isfinite(sig[r]) & (sig[r] > 0) & np.isfinite(S7[r]))
            if len(idx) >= te.MIN_MONETE:
                rho.append(float(pd.Series(seg[n][r, idx]).rank().corr(pd.Series(-S7[r, idx]).rank())))
        g0[n] = {"lunedi_in_mercato": int(len(sett)), "monete_ammesse_con_segnale_media": float(elig[Rb[righe]].mean()),
                 "monete_in_lista_media": float((W_[sett] > 0).sum(axis=1).mean()), "quota_nel_lungo_di_F5": float(np.mean(nel_lungo)),
                 "quota_nel_venduto_di_F5": float(np.mean(nel_corto)), "correlazione_rango_con_F5_media": float(np.mean(rho)),
                 "e_il_contrario_di_F5": bool(np.mean(rho) < -0.3)}
    log(f"[cancello 0] R=1 {g0['quota_lunedi_con_R_1']:.2f} | A: {g0['A']['monete_in_lista_media']:.1f} monete, in lungo F5 {g0['A']['quota_nel_lungo_di_F5']:.2f}, "
        f"in venduto {g0['A']['quota_nel_venduto_di_F5']:.2f}, rho {g0['A']['correlazione_rango_con_F5_media']:+.2f} | B: rho {g0['B']['correlazione_rango_con_F5_media']:+.2f}")

    par_c = {"interruttore": "chiusura BTC domenica > media 100 chiusure", "banda": "entra 20%, esce sotto 40%", "pesi": "inverso volatilita 30 giorni, somma 100%",
             "tetto_moneta": TETTO, "spese": "a limite (0,02%) poi a mercato (0,05%)", "universo": 100, "storia_min_giorni": STORIA_G,
             "periodo": f"2021-01-04..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"A": par_c | {"segnale": "rendimento 28 giorni"}, "B": par_c | {"segnale": "chiusura / massimo 90 giorni"}}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    ser, conti, info = {}, {}, {}
    for n in ("A", "B"):
        tv = time.time()
        try:
            d = b.conta(dict(ctx, W5=Wm[n]), 1.0)
            d = d.loc[d.index >= se.INIZIO].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            x.rename("netto").to_frame().to_csv(RIS / f"settimane_{n}.csv.gz")
            d.to_csv(RIS / f"conto_{n}.csv.gz")
            ser[n], conti[n] = x, d
            m = misure(x, anni_tot)
            inm = d["monete"] > 0
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()), "settimane_in_mercato": int(inm.sum()),
                  "monete_medie_in_mercato": float(d["monete"][inm].mean()), "ordini_limite": d.attrs.get("ordini")}
            info[n] = m
            log(f"[{n}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f} in mercato {m['settimane_in_mercato']}")
        except Exception as e:
            prove.registra(ID, n, par[n], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{n}] FALLITA {e!r}")
            raise

    f5 = pd.read_csv(QUI / "risultati_centottantaseiesima" / "settimane_riferimento.csv.gz", index_col=0)["netto"]
    t184 = pd.read_csv(QUI / "risultati_centottantaquattresima" / "settimane_A.csv.gz", index_col=0)["netto"]
    g1 = pd.read_csv(QUI / "risultati_prima" / "settimane_G1.csv.gz", index_col=0)["netto"]
    f5 = f5[f5.index <= vault.GIORNO_FINE - 6]
    t184 = t184[t184.index <= vault.GIORNO_FINE - 6]
    g1 = g1[g1.index <= vault.GIORNO_FINE - 6]
    for n in ser:
        assert ser[n].index.equals(f5.index), "settimane diverse da F5"
    vault.controlla_serie(f5, "settimane")

    # movimento di Bitcoin della settimana (domenica prima -> domenica dopo)
    jb = list(pan["simboli"]).index("BTCUSDT")
    c = pan["close"][:, jb]
    mov = pd.Series([c[d + 6 - int(pan["t0"])] / c[d - 1 - int(pan["t0"])] - 1 for d in f5.index], index=f5.index)
    gruppi = {"rialzo_oltre_5": mov > 0.05, "ribasso_oltre_5": mov < -0.05, "altre": (mov >= -0.05) & (mov <= 0.05)}

    def tabella(s):
        return {g: {"settimane": int(m.sum()), "guadagno_medio": float(s[m].mean()), "quota_positive": float((s[m] > 0).mean())} for g, m in gruppi.items()}

    res = {"F5": {"misure": misure(f5, anni_tot), "bitcoin": tabella(f5)}}
    mix = {}
    for n in ser:
        res[f"MF_{n}"] = {"misure": info[n], "bitcoin": tabella(ser[n])}
        for sn, w in PESI_MISCELA.items():
            mix[(n, sn)] = w * f5 + (1 - w) * ser[n]
    # cancello 0 (3): correlazioni delle serie nette; se la 184 A sopra 0,85 si ferma
    corr = {}
    for n in ser:
        corr[n] = {"184_A": float(ser[n].corr(t184)), "F5": float(ser[n].corr(f5)), "G1": float(ser[n].corr(g1.reindex(ser[n].index))),
                   "G1_settimane_comuni": int(g1.reindex(ser[n].index).notna().sum()),
                   "beta_su_bitcoin": float(np.polyfit(mov.to_numpy(), ser[n].to_numpy(), 1)[0]), "corr_su_bitcoin": float(np.corrcoef(mov.to_numpy(), ser[n].to_numpy())[0, 1])}
        y, x = ser[n].to_numpy(), f5.to_numpy()
        bb = np.polyfit(x, y, 1)
        resid = y - (bb[0] * x + bb[1])
        corr[n] |= {"beta_su_F5": float(bb[0]), "intercetta_annua": float(bb[1] * 52), "sharpe_dopo_F5": float(bb[1] / resid.std(ddof=2) * math.sqrt(52)),
                    "t_intercetta_F5": float(bb[1] / (resid.std(ddof=2) / math.sqrt(len(y))))}
    g0["corr_184A"] = {n: corr[n]["184_A"] for n in ser}
    g0["ferma_per_sovrapposizione_184A"] = {n: bool(corr[n]["184_A"] > 0.85) for n in ser}
    log(f"[cancello 0 (3)] corr 184 A: A {corr['A']['184_A']:+.2f}, B {corr['B']['184_A']:+.2f}; corr F5: A {corr['A']['F5']:+.2f}, B {corr['B']['F5']:+.2f}")

    # esame in vigore: MF da sola e miscela
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ultimo] for k, s in serie_m.items()}

    def esame(serie: dict) -> dict:
        cand = {k: {**te.numeri_settimana(s), "annuo": misure(s, anni_tot)["annuo_composto"], "per_anno": misure(s, anni_tot)["per_anno_composto"]} for k, s in serie.items()}
        ex = ast.esame(serie, cand, base=(serie_m, soli))
        return ex

    ex_mf = esame({f"207 {n}": ser[n] for n in ser})
    ex_mx = esame({f"207 miscela {n}": mix[(n, "principale")] for n in ser})
    (RIS / "esame.json").write_text(json.dumps({"mf_sola": {k: v for k, v in ex_mf.items() if k != "gruppi"}, "miscela": {k: v for k, v in ex_mx.items() if k != "gruppi"}},
                                               indent=1, default=b.conv))
    pick = lambda ex, k: {q: ex["candidate"][k]["in_vigore"][q] for q in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}

    cond, miscele = {}, {}
    for n in ser:
        mi = {}
        for sn in PESI_MISCELA:
            s = mix[(n, sn)]
            mi[sn] = {"peso_F5": PESI_MISCELA[sn], "misure": misure(s, anni_tot), "bitcoin": tabella(s)}
        miscele[n] = mi
        p = mi["principale"]
        f = res["F5"]
        i = int(np.argmax(ser[n].to_numpy()))
        senza = np.delete(np.arange(len(f5)), i)
        sh_mix_senza = sharpe(p_ := mix[(n, "principale")].to_numpy()[senza])
        sh_f5_senza = sharpe(f5.to_numpy()[senza])
        cond[n] = {"1_sharpe_sopra_di_0_10": bool(p["misure"]["sharpe_52"] - f["misure"]["sharpe_52"] >= 0.10),
                   "2_discesa_non_piu_profonda": bool(p["misure"]["discesa_max"] >= f["misure"]["discesa_max"]),
                   "3_guadagno_rialzo_sale": bool(p["bitcoin"]["rialzo_oltre_5"]["guadagno_medio"] > f["bitcoin"]["rialzo_oltre_5"]["guadagno_medio"]),
                   "4_annuo_almeno_80_per_cento": bool(p["misure"]["annuo_composto"] >= 0.8 * f["misure"]["annuo_composto"]),
                   "5_corr_184A_sotto_0_85_e_corr_F5_sotto_0_3": bool(corr[n]["184_A"] < 0.85 and corr[n]["F5"] < 0.3),
                   "6_sopra_F5_senza_la_migliore_di_MF": bool(sh_mix_senza > sh_f5_senza),
                   "dettaglio": {"sharpe_miscela": p["misure"]["sharpe_52"], "sharpe_F5": f["misure"]["sharpe_52"], "sharpe_miscela_senza_migliore": sh_mix_senza,
                                 "sharpe_F5_senza_stessa_settimana": sh_f5_senza, "corr_F5": corr[n]["F5"], "corr_184A": corr[n]["184_A"]}}
        cond[n]["promettente"] = bool(all(v for k, v in cond[n].items() if k not in ("dettaglio",)))
        cond[n]["esame_MF_sola"] = pick(ex_mf, f"207 {n}")
        cond[n]["esame_miscela"] = pick(ex_mx, f"207 miscela {n}")

    for n in ser:
        r = info[n]
        mr = {k: r[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio",
                                "costo_medio_per_unita_di_giro", "settimane_in_mercato", "composto_senza_settimana_migliore")}
        mr |= {"per_anno_composto": r["per_anno_composto"], "corr_F5": corr[n]["F5"], "corr_184A": corr[n]["184_A"], "esame_MF": {k: cond[n]["esame_MF_sola"][k] for k in ("esito", "probabilita", "t")},
               "miscela_75_25": {"annuo": miscele[n]["principale"]["misure"]["annuo_composto"], "sharpe": miscele[n]["principale"]["misure"]["sharpe_52"],
                                 "discesa": miscele[n]["principale"]["misure"]["discesa_max"], "esame": cond[n]["esame_miscela"]["esito"]}}
        prove.registra(ID, n, par[n], scala, len(righe), mr, "promettente" if cond[n]["promettente"] else "non promettente",
                       note="solo periodo di sviluppo; condizione 6 e cancello 0 nelle note del rapporto", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello_0": g0, "riferimento_F5": res["F5"], "MF": {n: res[f"MF_{n}"] for n in ser}, "correlazioni": corr,
                                                    "miscele": miscele, "condizioni": cond, "gruppi_bitcoin": {g: int(m.sum()) for g, m in gruppi.items()}}, indent=1, default=b.conv))
    f = res["F5"]["misure"]
    log(f"F5   anno {f['annuo_composto']:+.3f} sharpe {f['sharpe_52']:.2f} disc {f['discesa_max']:.3f} anni {({a: round(v, 2) for a, v in f['per_anno_composto'].items()})} "
        f"rialzo {res['F5']['bitcoin']['rialzo_oltre_5']['guadagno_medio']:+.4f} ribasso {res['F5']['bitcoin']['ribasso_oltre_5']['guadagno_medio']:+.4f}")
    for n in ser:
        for nome, m_, bt in (("MF " + n, info[n], res[f"MF_{n}"]["bitcoin"]), ("mix " + n, miscele[n]["principale"]["misure"], miscele[n]["principale"]["bitcoin"])):
            log(f"{nome:5} anno {m_['annuo_composto']:+.3f} sharpe {m_['sharpe_52']:.2f} disc {m_['discesa_max']:.3f} anni {({a: round(v, 2) for a, v in m_['per_anno_composto'].items()})} "
                f"rialzo {bt['rialzo_oltre_5']['guadagno_medio']:+.4f} ribasso {bt['ribasso_oltre_5']['guadagno_medio']:+.4f}")
        log(f"{n}: esame MF {cond[n]['esame_MF_sola']['esito']} p {cond[n]['esame_MF_sola']['probabilita']:.2f} t {cond[n]['esame_MF_sola']['t']:.2f} | miscela {cond[n]['esame_miscela']['esito']} "
            f"| promettente {cond[n]['promettente']} {[k[0] for k, v in cond[n].items() if k[0].isdigit() and not v]}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
