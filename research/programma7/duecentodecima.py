"""Prova 210 (DUECENTODECIMA.md, regole 18102d2): le monete forti senza la folla del funding, solo acquisto, a settimana; miscela 75/25 con F5.
Periodo di sviluppo soltanto (research/VAULT.md). Come la 207 (motore della 174); letture scelte in risultati_duecentodecima/VERIFICA.md.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentodecima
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
from research.programma7.duecentosettesima import segnali_mf, misure, sharpe

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentodecima"
SEME = 210
ID = "duecentodecima"
TETTO, MIN_LISTA, QUOTA_FORTI = 0.25, 8, 0.40
PESI_MISCELA = {"principale": 0.75, "sens_10": 0.90, "sens_40": 0.60}     # peso di F5; TS = il resto


def pesi_ts(forza: np.ndarray, S7: np.ndarray, ok: np.ndarray, R: np.ndarray, U: np.ndarray, sig: np.ndarray, usa_R: bool) -> np.ndarray:
    """Ogni lunedi': forti = 40% con la forza piu' alta; lista = quelli con funding a 7 giorni <= mediana dei forti; meno di 8 = contanti;
    inverso della volatilita' a 30 giorni, somma 100%, tetto 25%."""
    W, S = forza.shape
    out = np.zeros((W, S))
    for k in range(W):
        if usa_R and not R[k]:
            continue
        idx = np.flatnonzero(U[k] & ok[k] & np.isfinite(forza[k]) & np.isfinite(sig[k]) & (sig[k] > 0) & np.isfinite(S7[k]))
        if len(idx) < MIN_LISTA:
            continue
        pr = pd.Series(forza[k, idx]).rank(pct=True).to_numpy()
        forti = idx[pr > 1 - QUOTA_FORTI]
        if len(forti) == 0:
            continue
        lista = forti[S7[k, forti] <= np.median(S7[k, forti])]
        if len(lista) < MIN_LISTA:
            continue
        inv = 1.0 / sig[k, lista]
        out[k, lista] = np.minimum(inv / inv.sum(), TETTO)
    return out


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
    A, _Bv, ok, Rb = segnali_mf(pan, lun)
    Wm = {"A": pesi_ts(A, S7, ok, Rb, ps["U"], sig, True), "B": pesi_ts(A, S7, ok, Rb, ps["U"], sig, False)}
    Wf5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)
    log(f"[pronto] {time.time() - t0:.0f}s settimane {len(righe)} {sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} commit {cm}")

    # ---------- cancello 0 (descrittivo, senza rendimenti) ----------
    g0 = {"quota_lunedi_con_R_1": float(Rb[righe].mean()), "lunedi": int(len(righe))}
    for n in ("A", "B"):
        W_ = Wm[n][righe]
        sett = np.flatnonzero((W_ > 0).any(axis=1))
        nl = [int((W_[k] > 0).sum()) for k in sett]
        nel_lungo, nel_corto = [], []
        for k in sett:
            mf = W_[k] > 0
            nel_lungo.append(float((mf & (Wf5[righe[k]] > 0)).sum() / mf.sum()))
            nel_corto.append(float((mf & (Wf5[righe[k]] < 0)).sum() / mf.sum()))
        rho = []
        for k in sett:
            r = righe[k]
            idx = np.flatnonzero(ps["U"][r] & ok[r] & np.isfinite(A[r]) & np.isfinite(sig[r]) & (sig[r] > 0) & np.isfinite(S7[r]))
            if len(idx) >= MIN_LISTA:
                seg = pd.Series(A[r, idx]).rank(pct=True) - pd.Series(S7[r, idx]).rank(pct=True)
                rho.append(float(seg.rank().corr(pd.Series(-S7[r, idx]).rank())))
        g0[n] = {"lunedi_in_mercato": int(len(sett)), "monete_in_lista_mediana": float(np.median(nl)), "monete_in_lista_minimo": int(min(nl)),
                 "quota_nel_lungo_di_F5": float(np.mean(nel_lungo)), "quota_nel_venduto_di_F5": float(np.mean(nel_corto)),
                 "correlazione_rango_con_F5_media": float(np.mean(rho)),
                 "e_il_lato_lungo_di_F5": bool(np.mean(nel_lungo) > 0.5 or np.mean(rho) > 0.7)}
    log(f"[cancello 0] R=1 {g0['quota_lunedi_con_R_1']:.2f} | A: lista mediana {g0['A']['monete_in_lista_mediana']:.0f} min {g0['A']['monete_in_lista_minimo']}, "
        f"in lungo F5 {g0['A']['quota_nel_lungo_di_F5']:.2f}, in venduto {g0['A']['quota_nel_venduto_di_F5']:.2f}, rho {g0['A']['correlazione_rango_con_F5_media']:+.2f}, "
        f"lato lungo F5 {g0['A']['e_il_lato_lungo_di_F5']}")

    par_c = {"forti": "40% con rendimento 28 giorni piu' alto", "lista": "funding 7 giorni <= mediana dei forti", "lista_minima": MIN_LISTA,
             "pesi": "inverso volatilita 30 giorni, somma 100%", "tetto_moneta": TETTO, "spese": "a limite (0,02%) poi a mercato (0,05%)", "universo": 100,
             "periodo": f"2021-01-04..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"A": par_c | {"interruttore": "BTC domenica > media 100 chiusure"}, "B": par_c | {"interruttore": "nessuno"}}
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
    c207 = pd.read_csv(QUI / "risultati_duecentosettesima" / "conto_A.csv.gz", index_col=0)
    ultimo = vault.GIORNO_FINE - 6
    f5, t184, g1, c207 = (s[s.index <= ultimo] for s in (f5, t184, g1, c207))
    for n in ser:
        assert ser[n].index.equals(f5.index), "settimane diverse da F5"
    assert c207.index.equals(f5.index)
    vault.controlla_serie(f5, "settimane")
    s207 = c207["netto"]

    jb = list(pan["simboli"]).index("BTCUSDT")
    c = pan["close"][:, jb]
    mov = pd.Series([c[d + 6 - int(pan["t0"])] / c[d - 1 - int(pan["t0"])] - 1 for d in f5.index], index=f5.index)
    gruppi = {"rialzo_oltre_5": mov > 0.05, "ribasso_oltre_5": mov < -0.05, "altre": (mov >= -0.05) & (mov <= 0.05)}

    def tabella(s):
        return {g: {"settimane": int(m.sum()), "guadagno_medio": float(s[m].mean()), "quota_positive": float((s[m] > 0).mean())} for g, m in gruppi.items()}

    # mercato fermo: m = media (rendimento - funding) di BTC sulle settimane dello sviluppo (matrici R e F del motore)
    jbs = ps["simboli"].index("BTCUSDT")
    rbtc = pd.Series(np.nan_to_num(ps["R"][righe, jbs]) - np.nan_to_num(ps["F"][righe, jbs]), index=lg)
    m_btc = float(rbtc.mean())
    res = {"F5": {"misure": misure(f5, anni_tot), "bitcoin": tabella(f5)}}
    mix, corr, fermo = {}, {}, {}
    for n in ser:
        res[f"TS_{n}"] = {"misure": info[n], "bitcoin": tabella(ser[n])}
        for sn, w in PESI_MISCELA.items():
            mix[(n, sn)] = w * f5 + (1 - w) * ser[n]
        corr[n] = {"184_A": float(ser[n].corr(t184)), "207_A": float(ser[n].corr(s207)), "F5": float(ser[n].corr(f5)),
                   "G1": float(ser[n].corr(g1.reindex(ser[n].index))), "G1_settimane_comuni": int(g1.reindex(ser[n].index).notna().sum()),
                   "beta_su_bitcoin": float(np.polyfit(mov.to_numpy(), ser[n].to_numpy(), 1)[0])}
        y, x = ser[n].to_numpy(), f5.to_numpy()
        bb = np.polyfit(x, y, 1)
        resid = y - (bb[0] * x + bb[1])
        corr[n] |= {"beta_su_F5": float(bb[0]), "intercetta_annua": float(bb[1] * 52), "sharpe_dopo_F5": float(bb[1] / resid.std(ddof=2) * math.sqrt(52)),
                    "t_intercetta_F5": float(bb[1] / (resid.std(ddof=2) / math.sqrt(len(y))))}
        pos = pd.Series(Wm[n][righe].sum(axis=1), index=lg)
        z = ser[n] - pos * m_btc
        sh = float(z.mean() / z.std(ddof=1) * math.sqrt(52))
        rb = ast._robusto(z, len(z), sh, ast.RITARDI)
        fermo[n] = {"m_btc_settimanale": m_btc, "pos_media": float(pos.mean()), "media": float(z.mean()), "media_annua": float(z.mean() * 52), "t_robusto": float(rb["t"]),
                    "settimane_efficaci": int(rb["settimane_efficaci"]), "t_semplice": float(z.mean() / z.std(ddof=1) * math.sqrt(len(z)))}
        sotto = z[~pd.Series(Rb[righe], index=lg)]
        fermo[n]["descrittivo_btc_sotto_media_100"] = {"settimane": int(len(sotto)), "media": float(sotto.mean()) if len(sotto) else None,
                                                       "t_semplice": float(sotto.mean() / sotto.std(ddof=1) * math.sqrt(len(sotto))) if len(sotto) > 2 else None}
        fermo[n]["condizione_6"] = bool(z.mean() > 0 and rb["t"] >= 2)
        # condizione 8: senza il funding della moneta (lordo - spese), sulle stesse settimane, contro la 207 A
        cn = conti[n]
        sf = cn["netto"] + cn["funding"]
        s7f = c207["netto"] + c207["funding"]
        corr[n] |= {"sharpe_senza_funding_TS": sharpe(sf.to_numpy()), "sharpe_senza_funding_207A": sharpe(s7f.to_numpy()),
                    "sharpe_con_funding_TS": sharpe(ser[n].to_numpy()), "sharpe_con_funding_207A": sharpe(s207.to_numpy())}
    g0["corr_184A"] = {n: corr[n]["184_A"] for n in ser}
    g0["corr_207A"] = {n: corr[n]["207_A"] for n in ser}
    g0["sovrapposta_184A_o_207A_sopra_0_85"] = {n: bool(corr[n]["184_A"] > 0.85 or corr[n]["207_A"] > 0.85) for n in ser}
    log(f"[cancello 0 (3,4)] corr 207 A: A {corr['A']['207_A']:+.2f}, B {corr['B']['207_A']:+.2f}; 184 A: A {corr['A']['184_A']:+.2f}, B {corr['B']['184_A']:+.2f}; F5: A {corr['A']['F5']:+.2f}, B {corr['B']['F5']:+.2f}")

    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ultimo] for k, s in serie_m.items()}

    def esame(serie: dict) -> dict:
        cand = {k: {**te.numeri_settimana(s), "annuo": misure(s, anni_tot)["annuo_composto"], "per_anno": misure(s, anni_tot)["per_anno_composto"]} for k, s in serie.items()}
        return ast.esame(serie, cand, base=(serie_m, soli))

    ex_ts = esame({f"210 {n}": ser[n] for n in ser})
    ex_mx = esame({f"210 miscela {n}": mix[(n, "principale")] for n in ser})
    (RIS / "esame.json").write_text(json.dumps({"ts_sola": {k: v for k, v in ex_ts.items() if k != "gruppi"}, "miscela": {k: v for k, v in ex_mx.items() if k != "gruppi"}},
                                               indent=1, default=b.conv))
    pick = lambda ex, k: {q: ex["candidate"][k]["in_vigore"][q] for q in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}

    cond, miscele = {}, {}
    f = res["F5"]
    for n in ser:
        mi = {sn: {"peso_F5": PESI_MISCELA[sn], "misure": misure(mix[(n, sn)], anni_tot), "bitcoin": tabella(mix[(n, sn)])} for sn in PESI_MISCELA}
        miscele[n] = mi
        p = mi["principale"]
        i = int(np.argmax(ser[n].to_numpy()))
        senza = np.delete(np.arange(len(f5)), i)
        sh_mix_senza, sh_f5_senza = sharpe(mix[(n, "principale")].to_numpy()[senza]), sharpe(f5.to_numpy()[senza])
        cond[n] = {"1_sharpe_sopra_di_0_10": bool(p["misure"]["sharpe_52"] - f["misure"]["sharpe_52"] >= 0.10),
                   "2_discesa_non_piu_profonda": bool(p["misure"]["discesa_max"] >= f["misure"]["discesa_max"]),
                   "3_guadagno_rialzo_sale": bool(p["bitcoin"]["rialzo_oltre_5"]["guadagno_medio"] > f["bitcoin"]["rialzo_oltre_5"]["guadagno_medio"]),
                   "4_annuo_almeno_80_per_cento": bool(p["misure"]["annuo_composto"] >= 0.8 * f["misure"]["annuo_composto"]),
                   "5_corr_F5_sotto_0_3": bool(corr[n]["F5"] < 0.3),
                   "6_mercato_fermo_media_positiva_e_t_robusto_2": fermo[n]["condizione_6"],
                   "7_sopra_F5_senza_la_migliore_di_TS": bool(sh_mix_senza > sh_f5_senza),
                   "8_non_sotto_207A_senza_funding": bool(corr[n]["sharpe_senza_funding_TS"] >= corr[n]["sharpe_senza_funding_207A"]),
                   "dettaglio": {"sharpe_miscela": p["misure"]["sharpe_52"], "sharpe_F5": f["misure"]["sharpe_52"], "sharpe_miscela_senza_migliore": sh_mix_senza,
                                 "sharpe_F5_senza_stessa_settimana": sh_f5_senza, "corr_F5": corr[n]["F5"]}}
        cond[n]["promettente"] = bool(all(v for k, v in cond[n].items() if k != "dettaglio"))
        cond[n]["esame_TS_sola"] = pick(ex_ts, f"210 {n}")
        cond[n]["esame_miscela"] = pick(ex_mx, f"210 miscela {n}")

    for n in ser:
        r = info[n]
        mr = {k: r[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio",
                                "costo_medio_per_unita_di_giro", "settimane_in_mercato", "composto_senza_settimana_migliore")}
        mr |= {"per_anno_composto": r["per_anno_composto"], "corr_F5": corr[n]["F5"], "corr_207A": corr[n]["207_A"], "corr_184A": corr[n]["184_A"],
               "mercato_fermo": {k: fermo[n][k] for k in ("media_annua", "t_robusto", "settimane_efficaci")},
               "esame_TS": {k: cond[n]["esame_TS_sola"][k] for k in ("esito", "probabilita", "t")},
               "miscela_75_25": {"annuo": miscele[n]["principale"]["misure"]["annuo_composto"], "sharpe": miscele[n]["principale"]["misure"]["sharpe_52"],
                                 "discesa": miscele[n]["principale"]["misure"]["discesa_max"], "esame": cond[n]["esame_miscela"]["esito"]}}
        prove.registra(ID, n, par[n], scala, len(righe), mr, "promettente" if cond[n]["promettente"] else "non promettente",
                       note="solo periodo di sviluppo; cancello 0 e condizioni nel rapporto", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello_0": g0, "riferimento_F5": res["F5"], "TS": {n: res[f"TS_{n}"] for n in ser}, "correlazioni": corr,
                                                    "mercato_fermo": fermo, "miscele": miscele, "condizioni": cond, "gruppi_bitcoin": {g: int(m.sum()) for g, m in gruppi.items()}},
                                                   indent=1, default=b.conv))
    fm = res["F5"]["misure"]
    log(f"F5   anno {fm['annuo_composto']:+.3f} sharpe {fm['sharpe_52']:.2f} disc {fm['discesa_max']:.3f} rialzo {f['bitcoin']['rialzo_oltre_5']['guadagno_medio']:+.4f}")
    for n in ser:
        for nome, m_, bt in (("TS " + n, info[n], res[f"TS_{n}"]["bitcoin"]), ("mix " + n, miscele[n]["principale"]["misure"], miscele[n]["principale"]["bitcoin"])):
            log(f"{nome:5} anno {m_['annuo_composto']:+.3f} sharpe {m_['sharpe_52']:.2f} disc {m_['discesa_max']:.3f} rialzo {bt['rialzo_oltre_5']['guadagno_medio']:+.4f}")
        log(f"{n}: fermo media annua {fermo[n]['media_annua']:+.3f} t {fermo[n]['t_robusto']:.2f} | esame TS {cond[n]['esame_TS_sola']['esito'][:12]} | miscela {cond[n]['esame_miscela']['esito'][:12]} | "
            f"promettente {cond[n]['promettente']} falliscono {[k[0] for k, v in cond[n].items() if k[0].isdigit() and not v]}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
