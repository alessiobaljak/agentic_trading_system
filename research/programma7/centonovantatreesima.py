"""Prova 193 (CENTONOVANTATREESIMA.md, regole 0b19e49): il basis momentum fra i perpetui, a settimana come F5.
A = cambio del premio a 7 giorni (dati del premio: mancano in research/data, la variante A si ferma al cancello 0);
B = cambio del funding a 7 giorni. Delta = valore di questa settimana meno la media dei 4 lunedi' prima; long il quinto piu' alto.
Solo periodo di sviluppo (research/VAULT.md).

Uso (dalla radice del repo):
  python3 -m research.programma7.centonovantatreesima cancello
  python3 -m research.programma7.centonovantatreesima prova
Scrive in research/programma7/risultati_centonovantatreesima/ e in research/trials/centonovantatreesima.csv.
"""
from __future__ import annotations

import json
import math
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centottantanovesima as c189      # solo funzioni di calcolo (pesi, quota_comune, composto_senza)

warnings.filterwarnings("ignore", category=RuntimeWarning)

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centonovantatreesima"
ID, SEME = "centonovantatreesima", 193
commit, conv = c189.commit, c189.conv


def contesto():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te
    from research.src import vault
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    righe = np.flatnonzero((ps["lunedi"] >= se.INIZIO) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    return {"pan": pan, "ps": ps, "sig": sig, "righe": righe, "costo": sc.costi_moneta(ps["simboli"])}


def delta_funding(ctx) -> np.ndarray:
    """B: funding_7(lunedi') meno la media di funding_7 dei 4 lunedi' prima; NaN se la moneta non ha 5 settimane di storia (chiusura al giorno -35)."""
    from research.programma6 import sesta as se
    pan, ps = ctx["pan"], ctx["ps"]
    lun = (ps["lunedi"] - pan["t0"]).astype(np.int64)
    f0 = se.funding_7(pan, lun)
    prec = np.mean([se.funding_7(pan, lun - 7 * j) for j in range(1, 5)], axis=0)
    C = pan["close"]
    storia = np.isfinite(C[lun - 35])
    d = np.where(storia & np.isfinite(f0), f0 - prec, np.nan)
    return d


def delta_premio(ctx) -> np.ndarray:
    """A: premio_7(lunedi') meno la media di premio_7 dei 4 lunedi' prima (stesse 168 ore); NaN se manca una delle 5 medie (meno di 120 ore di premio).
    Il premio orario e' quello del pannello di sviluppo: le ore dopo il 31 dicembre 2024 sono fuori per costruzione (premio_orario le scarta)."""
    from research.programma6 import diciannovesima as d19
    pan, ps = ctx["pan"], ctx["ps"]
    if "P" not in ctx:
        ctx["P"] = d19.premio_orario(pan)
        assert ctx["P"].shape[0] == pan["close"].shape[0] * 24
    lun = (ps["lunedi"] - pan["t0"]).astype(np.int64)
    p0 = d19.premio_7(ctx["P"], lun)
    prec = np.mean([d19.premio_7(ctx["P"], lun - 7 * j) for j in range(1, 5)], axis=0)
    return p0 - prec


def premio_disponibile(pan) -> dict:
    """Quanti file del premio ci sono per le monete del pannello (con i caricatori ufficiali: premio_orario legge i file e li taglia a ORA_FINE)."""
    from research.programma6 import diciannovesima as d19, seconda as sc
    n_file = sum(len(list((sc.DATI / s / "premio_mesi").glob("*.zip"))) for s in pan["simboli"] if (sc.DATI / s / "premio_mesi").exists())
    return {"file_zip_del_premio_presenti": int(n_file), "monete_nel_pannello": len(pan["simboli"])}


def cancello() -> dict:
    from research.programma6 import sesta as se
    from research.programma6 import seconda as sc
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe, pan = ctx["ps"], ctx["righe"], ctx["pan"]
    B = delta_funding(ctx)
    S7 = se.funding_7(pan, ps["lunedi"] - pan["t0"])
    n_sig = (np.isfinite(B[righe]) & ps["U"][righe]).sum(1)
    nU = ps["U"][righe].sum(1)
    cor = []
    for k in righe:
        m = ps["U"][k] & np.isfinite(B[k]) & np.isfinite(S7[k])
        cor.append(pd.Series(B[k][m]).corr(pd.Series(-S7[k][m]), method="spearman") if m.sum() >= 10 else np.nan)
    cor = np.array(cor)
    W5, WB = c189.pesi(ctx, -S7), c189.pesi(ctx, B)
    giorni, Wg = c189.pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W5)
    for k in righe:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    qc = {f"B_con_{y}": c189.quota_comune(WB, Wy, righe) for y, Wy in (("F5", W5), ("G1", WG))}
    anni = pd.to_datetime(ps["lunedi"][righe] * 86400, unit="s").year.to_numpy()
    cop = {int(a): {"monete_con_segnale_mediana": float(np.median(n_sig[anni == a])), "universo_mediana": float(np.median(nU[anni == a]))} for a in np.unique(anni)}
    out = {"commit": commit(), "primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe)),
           "A": {"stato": "FERMATA: nessun dato del premio in research/data", **premio_disponibile(pan)},
           "B": {"monete_con_segnale": {"min": int(n_sig.min()), "mediana": float(np.median(n_sig)), "max": int(n_sig.max())},
                 "universo": {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())}, "lunedi_con_meno_di_20_monete": int((n_sig < 20).sum()),
                 "correlazione_rango_con_meno_S7": {"media": float(np.nanmean(cor)), "mediana": float(np.nanmedian(cor)), "min": float(np.nanmin(cor)), "max": float(np.nanmax(cor)),
                                                    "lunedi_con_valore_assoluto_sopra_0_6": int((np.abs(cor) > 0.6).sum())},
                 "quota_in_comune": qc, "copertura_per_anno": cop,
                 "monete_in_lista_mediana": {"B": float(np.median([(WB[k] != 0).sum() for k in righe])), "F5": float(np.median([(W5[k] != 0).sum() for k in righe]))}}}
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=conv))
    b = out["B"]
    print(f"[cancello] {time.time() - t0:.0f}s lunedi {out['lunedi']} {out['primo_lunedi']}..{out['ultimo_lunedi']}; B monete {b['monete_con_segnale']} universo {b['universo']}")
    print(f"[cancello] corr rango B con -S7: media {b['correlazione_rango_con_meno_S7']['media']:+.3f} mediana {b['correlazione_rango_con_meno_S7']['mediana']:+.3f} lunedi |>0,6|: {b['correlazione_rango_con_meno_S7']['lunedi_con_valore_assoluto_sopra_0_6']}/{out['lunedi']}")
    for k, v in qc.items():
        print(f"[cancello] {k}: qualunque lato media {100 * v['qualunque_lato']['media']:.0f}% (lunedi sopra 60%: {v['qualunque_lato']['lunedi_sopra_60']}), stesso lato media {100 * v['stesso_lato']['media']:.0f}%")
    return out


def cancelloA() -> dict:
    from research.programma6 import sesta as se, seconda as sc
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe, pan = ctx["ps"], ctx["righe"], ctx["pan"]
    A = delta_premio(ctx)
    S7 = se.funding_7(pan, ps["lunedi"] - pan["t0"])
    n_sig = (np.isfinite(A[righe]) & ps["U"][righe]).sum(1)
    nU = ps["U"][righe].sum(1)
    cor = []
    for k in righe:
        m = ps["U"][k] & np.isfinite(A[k]) & np.isfinite(S7[k])
        cor.append(pd.Series(A[k][m]).corr(pd.Series(-S7[k][m]), method="spearman") if m.sum() >= 10 else np.nan)
    cor = np.array(cor)
    W5, WA = c189.pesi(ctx, -S7), c189.pesi(ctx, A)
    giorni, Wg = c189.pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W5)
    for k in righe:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    qc = {f"A_con_{y}": c189.quota_comune(WA, Wy, righe) for y, Wy in (("F5", W5), ("G1", WG))}
    anni = pd.to_datetime(ps["lunedi"][righe] * 86400, unit="s").year.to_numpy()
    cop = {int(a): {"monete_con_segnale_mediana": float(np.median(n_sig[anni == a])), "universo_mediana": float(np.median(nU[anni == a])), "lunedi_con_meno_di_20_monete": int((n_sig[anni == a] < 20).sum())} for a in np.unique(anni)}
    # copertura del premio per moneta (solo monete dell'universo almeno un lunedi'): quota di lunedi' in universo con segnale A valido
    inU = ps["U"][righe]
    cop_m = np.where(inU.sum(0) > 0, (np.isfinite(A[righe]) & inU).sum(0) / np.maximum(inU.sum(0), 1), np.nan)
    qa = qc["A_con_F5"]["qualunque_lato"]
    out = {"commit": commit(), "primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe)),
           "A": {"monete_con_segnale": {"min": int(n_sig.min()), "mediana": float(np.median(n_sig)), "max": int(n_sig.max())},
                 "universo": {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())}, "lunedi_con_meno_di_20_monete": int((n_sig < 20).sum()),
                 "correlazione_rango_con_meno_S7": {"media": float(np.nanmean(cor)), "mediana": float(np.nanmedian(cor)), "min": float(np.nanmin(cor)), "max": float(np.nanmax(cor)),
                                                    "lunedi_con_valore_assoluto_sopra_0_6": int((np.abs(cor) > 0.6).sum())},
                 "quota_in_comune": qc, "copertura_per_anno": cop,
                 "copertura_per_moneta": {"monete_in_universo": int(np.isfinite(cop_m).sum()), "con_copertura_sotto_50pc": int((cop_m < 0.5).sum()), "senza_nessun_segnale": int((cop_m == 0).sum())},
                 "monete_in_lista_mediana": {"A": float(np.median([(WA[k] != 0).sum() for k in righe])), "F5": float(np.median([(W5[k] != 0).sum() for k in righe]))}}}
    a = out["A"]
    out["A"]["esito_cancello"] = "FERMATA" if (qa["media"] > 0.6 or abs(a["correlazione_rango_con_meno_S7"]["media"]) > 0.6) else "PASSA"
    (RIS / "cancello0_A.json").write_text(json.dumps(out, indent=1, default=conv))
    print(f"[cancelloA] {time.time() - t0:.0f}s lunedi {out['lunedi']}; monete con segnale {a['monete_con_segnale']} universo {a['universo']}; copertura moneta {out['A']['copertura_per_moneta']}")
    print(f"[cancelloA] corr rango A con -S7: media {a['correlazione_rango_con_meno_S7']['media']:+.3f} lunedi |>0,6|: {a['correlazione_rango_con_meno_S7']['lunedi_con_valore_assoluto_sopra_0_6']}/{out['lunedi']}")
    for k, v in qc.items():
        print(f"[cancelloA] {k}: qualunque lato media {100 * v['qualunque_lato']['media']:.0f}% (lunedi sopra 60%: {v['qualunque_lato']['lunedi_sopra_60']}), stesso lato media {100 * v['stesso_lato']['media']:.0f}%")
    print(f"[cancelloA] esito: {out['A']['esito_cancello']}")
    return out


def prova(nomi=("B",)) -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, terza as te
    from research.src import prove, vault
    t0, cm = time.time(), commit()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    lg = ps["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    par_comune = {"delta": "valore della settimana meno media dei 4 lunedi' prima", "quinti": "entrata 20%, uscita sotto 40% (come F5), long il piu' alto", "pesi": "inverso della volatilita' a 30 giorni, lato 100%",
                  "esposizione": 2.0, "spese": "a limite (0,02%) con candele a 1 ora, altrimenti a mercato 0,05% + scarto", "stop": "nessuno", "periodo": f"{sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"A": par_comune | {"variante": "A cambio del premio a 7 giorni"}, "B": par_comune | {"variante": "B cambio del funding a 7 giorni"}}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"]).loc[lg]
    rif = {k: pd.read_csv(QUI / f, index_col=0)["netto"] for k, f in (("F5", "risultati_ventiquattresima/settimane_F5.csv.gz"), ("G1", "risultati_prima/settimane_G1.csv.gz"))}
    rif = {k: x[(x.index >= lg[0]) & (x.index + 6 <= vault.GIORNO_FINE)] for k, x in rif.items()}
    sett, dett, ris = {}, {}, {}
    for nome in nomi:
        try:
            W = c189.pesi(ctx, delta_premio(ctx) if nome == "A" else delta_funding(ctx))[righe[0]:righe[-1] + 1]
            R, F = ps["R"][righe[0]:righe[-1] + 1], ps["F"][righe[0]:righe[-1] + 1]
            c = te.conto(W, R, F, ctx["costo"])
            c.index = lg
            sp, n_tot, n_lim, n_senza = cs.spese_a_limite(W, R, lg, ps["simboli"], ctx["costo"], ore_di=ore)
            c["spese_mercato"] = c["spese"]
            c["spese"] = sp
            c["netto"] = c["lordo"] - c["spese"] - c["funding"]
            vault.controlla_serie(c["netto"], "settimane")
            x = c["netto"].to_numpy()
            sd = x.std(ddof=1)
            eq = np.cumprod(1 + x)
            anni_tot = len(x) * 7 / 365.25
            comp = ast.per_anno_composto(c["netto"])
            i_max = int(np.argmax(x))
            b_ = np.polyfit(btc.to_numpy(), x, 1)
            m = {"settimane": int(len(x)), "rendimento_composto_totale": float(eq[-1] - 1), "rendimento_composto_annuo": float(eq[-1] ** (1 / anni_tot) - 1),
                 "sharpe_52": float(x.mean() / sd * math.sqrt(52)) if sd > 0 else 0.0, "discesa_max_fine_settimana": float((eq / np.maximum.accumulate(eq) - 1).min()),
                 "per_anno_composto": comp, "per_anno_somma": ast.per_anno(c["netto"]), "anni_positivi": f"{sum(v > 0 for v in comp.values())}/{len(comp)}",
                 "spese_annue_punti": float(c["spese"].mean() * 52), "spese_mercato_annue_punti": float(c["spese_mercato"].mean() * 52),
                 "funding_annuo_punti": float(c["funding"].mean() * 52), "lordo_annuo_punti": float(c["lordo"].mean() * 52),
                 "giro_medio_settimana": float(c["giro"].mean()), "costo_medio_per_unita_di_giro": float(c["spese"].sum() / c["giro"].sum()),
                 "monete_medie_aperte": float(c["monete"][c["monete"] > 0].mean()), "settimane_senza_posizioni": int((c["monete"] == 0).sum()),
                 "composto_senza_settimana_migliore": c189.composto_senza(x, i_max), "settimana_migliore": sc.data(int(lg[i_max])), "rendimento_settimana_migliore": float(x[i_max]),
                 "beta_btc": float(b_[0]), "extra_btc_annuo": float(b_[1] * 52),
                 "ordini": {"variazioni": n_tot, "eseguite_con_il_limite": n_lim, "senza_candele_a_1_ora": n_senza}}
            for k in ("F5", "G1"):
                j = c["netto"].index.intersection(rif[k].index)
                y, z = c.loc[j, "netto"].to_numpy(), rif[k].loc[j].to_numpy()
                bb = np.polyfit(z, y, 1)
                res = y - (bb[0] * z + bb[1])
                m[f"corr_{k}"] = float(np.corrcoef(y, z)[0, 1])
                m[f"corr_{k}_settimane"] = int(len(j))
                m[f"sharpe_dopo_{k}"] = float(bb[1] / res.std(ddof=2) * math.sqrt(52))
                m[f"t_intercetta_{k}"] = float(bb[1] / (res.std(ddof=2) / math.sqrt(len(j))))
                m[f"beta_su_{k}"] = float(bb[0])
                if k == "F5":
                    d = pd.Series(y - z, index=j)
                    m["differenza_con_F5_annua_somma"] = float(d.mean() * 52)
                    m["differenza_con_F5_composta_senza_settimana_migliore"] = c189.composto_senza(d.to_numpy(), int(np.argmax(d.to_numpy())))
            sett[nome], dett[nome], ris[nome] = c["netto"], c, m
            print(f"[{nome}] {time.time() - t0:.0f}s sharpe {m['sharpe_52']:.2f} annuo {100 * m['rendimento_composto_annuo']:+.1f}% disc {100 * m['discesa_max_fine_settimana']:.1f}% corr F5 {m['corr_F5']:+.2f} G1 {m['corr_G1']:+.2f}", flush=True)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, nome, par[nome], scala, 0, {"errore": repr(e)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e!r}", flush=True)
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}
    nuove = {f"193 {k}": v for k, v in sett.items()}
    mis = {f"193 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / f"esame_{''.join(nomi)}.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
    for nome in sett:
        iv = ex["candidate"][f"193 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"193 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"193 {nome}"]["gruppo"]
        regge = m["composto_senza_settimana_migliore"] > 0
        prom = iv["esito"] == "PROMETTENTE" and abs(m["corr_F5"]) < 0.3 and regge
        m["promettente"] = bool(prom)
        m["condizioni"] = {"esame_in_vigore_promettente": iv["esito"] == "PROMETTENTE", "corr_F5_sotto_0_3": bool(abs(m["corr_F5"]) < 0.3),
                           "sharpe_dopo_F5": m["sharpe_dopo_F5"], "regge_senza_settimana_migliore": bool(regge)}
        sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
        dett[nome].to_csv(RIS / f"conto_{nome}.csv.gz")
        prove.registra(ID, nome, par[nome], scala, m["settimane"],
                       {"sharpe_52": m["sharpe_52"], "annuo": m["rendimento_composto_annuo"], "discesa_max": m["discesa_max_fine_settimana"], "t": iv["t"], "p": iv["probabilita"],
                        "per_anno": m["per_anno_composto"], "corr_F5": m["corr_F5"], "corr_G1": m["corr_G1"], "sharpe_dopo_F5": m["sharpe_dopo_F5"],
                        "spese_annue": m["spese_annue_punti"], "funding_annuo": m["funding_annuo_punti"], "senza_settimana_migliore": m["composto_senza_settimana_migliore"]},
                       iv["esito"] + ("; promettente" if prom else "; non promettente"), note="regole 0b19e49; costi del motore ufficiale", seme=SEME, commit=cm)
    (RIS / f"risultati_{''.join(nomi)}.json").write_text(json.dumps({"commit": cm, "varianti": ris}, indent=1, default=conv))
    for nome in sett:
        m = ris[nome]
        print(f"{nome}: {m['esame']['esito']} t {m['esame']['t']:.2f} p {m['esame']['probabilita']:.2f} | senza migliore {100 * m['composto_senza_settimana_migliore']:+.0f}% | promettente {m['promettente']}")
    print(f"[fatto] {time.time() - t0:.0f}s")
    return 0


def fermata() -> int:
    """Registra le due varianti ferme al cancello 0 (A: dato mancante; B: quota in comune con F5 sopra 60% nella lettura «qualunque lato»)."""
    from research.src import prove
    cg = json.loads((RIS / "cancello0.json").read_text())
    scala = "settimanale (lunedi' a lunedi'), cancello 0 descrittivo, sviluppo fino al 31 dicembre 2024"
    b = cg["B"]
    prove.registra(ID, "A", {"variante": "A cambio del premio a 7 giorni"}, scala, 0, {"file_premio_presenti": cg["A"]["file_zip_del_premio_presenti"]},
                   "FERMATA_DATO_MANCANTE", note="regole 0b19e49: nessun file in research/data/p6g/*/premio_mesi; la A si ferma al cancello 0", seme=SEME, commit=cg["commit"])
    prove.registra(ID, "B", {"variante": "B cambio del funding a 7 giorni"}, scala, cg["lunedi"],
                   {"quota_comune_F5_qualunque_lato": b["quota_in_comune"]["B_con_F5"]["qualunque_lato"]["media"], "quota_comune_F5_stesso_lato": b["quota_in_comune"]["B_con_F5"]["stesso_lato"]["media"],
                    "corr_rango_con_meno_S7": b["correlazione_rango_con_meno_S7"]["media"]},
                   "FERMATA_CANCELLO_0", note="quota in comune con F5 (qualunque lato) sopra 60%: regola «F5 o il suo contrario»; nessun rendimento calcolato", seme=SEME, commit=cg["commit"])
    return 0


def fermataA() -> int:
    from research.src import prove
    cg = json.loads((RIS / "cancello0_A.json").read_text())
    a = cg["A"]
    prove.registra(ID, "A", {"variante": "A cambio del premio a 7 giorni"}, "settimanale (lunedi' a lunedi'), cancello 0 descrittivo, sviluppo fino al 31 dicembre 2024", cg["lunedi"],
                   {"quota_comune_F5_qualunque_lato": a["quota_in_comune"]["A_con_F5"]["qualunque_lato"]["media"], "quota_comune_F5_stesso_lato": a["quota_in_comune"]["A_con_F5"]["stesso_lato"]["media"],
                    "corr_rango_con_meno_S7": a["correlazione_rango_con_meno_S7"]["media"]},
                   "FERMATA_CANCELLO_0", note="quota in comune con F5 sopra 60% o correlazione per rango sopra 0,6; nessun rendimento calcolato", seme=SEME, commit=cg["commit"])
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "cancello":
        cancello()
        raise SystemExit(0)
    if modo == "fermata":
        raise SystemExit(fermata())
    if modo == "cancelloA":
        cancelloA()
        raise SystemExit(0)
    if modo == "fermataA":
        raise SystemExit(fermataA())
    if modo == "provaA":
        raise SystemExit(prova(("A",)))
    if modo == "prova":
        raise SystemExit(prova())
    print(__doc__)
    raise SystemExit(2)
