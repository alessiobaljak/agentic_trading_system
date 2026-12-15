"""Prova 223 (DUECENTOVENTITREESIMA.md, regole d50497b): F5 neutra al mercato (N3 = pesi della prova 86 x 1,5, esposizione lorda 300%)
contro F5 al 300% della prova 174 (R), con lo stop del conto vero, motore orario della 174. Solo sviluppo (research/VAULT.md).
Uso: python3 -m research.programma7.duecentoventitreesima [parita|prova]
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7.duecentoquattordicesima import prepara, anni_di
from research.programma7 import ventiquattresima as v86

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoventitreesima"
ID = "duecentoventitreesima"
SEME = 223
M = 1.5
TOL = 5e-7
LUN_ORIG = b.lun_ok
EPISODI = ("2021-02-08", "2023-12-18")


def lun_12dic(x):
    """La regola del 12 dicembre: primo lunedi' con data dopo il giorno dello stop D. Il motore chiede lun_ok(D+3): qui lun_ok(D+1)."""
    return LUN_ORIG(x - 2)


class regola:
    def __init__(self, nome):
        self.nome = nome

    def __enter__(self):
        b.lun_ok = lun_12dic if self.nome == "12dic" else LUN_ORIG

    def __exit__(self, *a):
        b.lun_ok = LUN_ORIG


def leggi_settimane(f: Path, ultimo_lunedi: int) -> pd.DataFrame:
    z = pd.read_csv(f, index_col=0)
    return z[z.index <= ultimo_lunedi]            # solo righe del periodo di sviluppo (le righe dopo non si guardano)


def ap_di(ctx, righe, lg, m, cs):
    cache = {}

    def f(k):
        if k not in cache:
            W2 = np.vstack([np.zeros(ctx["W5"].shape[1]), ctx["W5"][righe[k]] * m])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), ctx["simboli"], ctx["costo"], ore_di=ctx["ore"])
            cache[k] = float(s[1])
        return cache[k]
    return f


def catena(s, drop):
    """Serie senza le settimane `drop` (indici): equity a fine settimana e caso peggiore dentro la settimana, concatenati."""
    n = len(s["rit"])
    keep = [k for k in range(n) if k not in drop]
    eq, ch, pe, cp = 1.0, [], [], [1.0]
    for k in keep:
        base = s["X"][k, 0]
        ch.append(eq * s["X"][k] / base)
        pe.append(eq * s["Y"][k] / base)
        eq *= 1 + s["rit"][k]
        cp.append(eq)
    cp = np.array(cp)
    dd_fs = float((cp / np.maximum.accumulate(cp) - 1).min())
    dd_ch = b._dd(np.concatenate(ch))[0]
    dd_pe = b._dd(np.concatenate(pe))[0]
    return dd_fs, dd_ch, dd_pe, eq, keep


def main(modo: str) -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, sesta as se, terza as te
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, sig, S7, lun, se, sc, te = prepara()
    lun_all = ps["lunedi"]
    righe = np.flatnonzero((lun_all >= se.INIZIO) & (lun_all + 6 <= vault.GIORNO_FINE))
    assert len(righe) == 208 and righe[0] + 207 == righe[-1], len(righe)
    lg = lun_all[righe]
    ultimo = int(lg[-1])
    anno = anni_di(lg)
    nrow = int(righe[-1]) + 1
    anni_tot = len(righe) * 7 / 365.25
    # ---- N3: pesi della 86 (x1) e x1,5
    beta = v86.beta_delle_monete(pan, ps["U"], lun)
    WN, a_, b_, bl_, bs_ = v86.scala_neutra(ctx["W5"], beta)
    ctxN = dict(ctx, W5=WN)
    # ---- parita 1: N3 x1 contro la serie della 86 (netto a mercato), e F5 contro la F5 della 86
    d1 = b.conta(ctxN, 1.0, nrow)
    d1F = b.conta(ctx, 1.0, nrow)
    P86 = QUI / "risultati_ventiquattresima"
    par = {"settimane": len(righe), "periodo": [sc.data(int(lg[0])), sc.data(int(lg[-1]))], "commit": cm}
    for nome, d, f in (("N3_x1_contro_86_F5N", d1, "settimane_F5N.csv.gz"), ("F5_x1_contro_86_F5", d1F, "settimane_F5.csv.gz")):
        rif = leggi_settimane(P86 / f, ultimo)
        c = [i for i in lg if i in rif.index]
        dif = (rif.loc[c, "netto"] - d.loc[c, "netto_mercato"]).abs()
        par[nome] = {"lunedi_confrontati": len(c), "differenza_massima_netto": float(dif.max()), "settimane_oltre_5e-7": int((dif > TOL).sum()),
                     "prime_diverse": [(sc.data(int(i)), float(v)) for i, v in dif[dif > TOL].head(5).items()],
                     "differenza_massima_per_colonna": {col: float((rif.loc[c, col] - d.loc[c, col if col != "spese" else "spese_mercato"]).abs().max())
                                                        for col in ("lordo", "funding", "giro", "monete", "spese") if col in rif.columns}}
    # ---- parita 2: R (174, regola 174) contro la 174 (serie senza stop a limite e serie con stop)
    P174 = QUI / "risultati_centosettantaquattresima"
    dR = b.conta(ctx, M, nrow).loc[lg]
    dR.attrs["ordini"] = [0, 0, 0]
    rif = leggi_settimane(P174 / "settimane_A_senza_stop.csv.gz", ultimo)
    difR = (rif.loc[lg, "netto"] - dR["netto"]).abs()
    G_R, st_R = b.rapporti_orari(ctx, righe, lg, anno)
    ap_R = ap_di(ctx, righe, lg, M, cs)
    with regola("174"):
        s174 = b.simula(ctx, righe, lg, G_R, dR, M, True, "lunedi", ap_R)
    z = pd.read_csv(P174 / "ore_A_con_stop.csv.gz")
    z = z[z["lunedi"] <= ultimo].set_index("lunedi")
    difS = (z.loc[lg, "rendimento"].to_numpy() - s174["rit"])
    comp_mio = float(np.prod(1 + s174["rit"]) - 1)
    comp_174 = float(np.prod(1 + z.loc[lg, "rendimento"].to_numpy()) - 1)
    par["R_contro_174"] = {"differenza_massima_netto_senza_stop": float(difR.max()), "differenza_massima_rendimento_con_stop": float(np.abs(difS).max()),
                           "settimane_con_stop_oltre_5e-7": int((np.abs(difS) > TOL).sum()), "composto_mio_sviluppo_regola_174": comp_mio,
                           "composto_174_stesse_208_settimane": comp_174, "stop_miei": [(e["data"], e["ora"], e["riparte"]) for e in s174["eventi"]],
                           "nota": "il +6.298% della 174 e' sul 2021-2026: qui solo le 208 settimane di sviluppo, righe della 174 prese fino al 30 dic 2024"}
    par["R_contro_174"]["differenza_relativa_composto"] = float((1 + comp_mio) / (1 + comp_174) - 1)
    par["valida"] = bool(abs(par["R_contro_174"]["differenza_relativa_composto"]) < 0.01)   # scelta (a) del 15 dicembre: tabelle vecchie con tolleranza dichiarata (1% sul composto)

    (RIS / "parita.json").write_text(json.dumps(par, indent=1, default=b.conv))
    prove.registra(ID, "parita", {"N3_x1_contro": "86 settimane_F5N netto a mercato <=5e-7", "R_contro": "174 ore_A_con_stop e settimane_A_senza_stop, sviluppo"},
                   "settimanale", len(righe), {k: par[k] for k in ("N3_x1_contro_86_F5N", "F5_x1_contro_86_F5", "R_contro_174", "valida")},
                   "parita superata" if par["valida"] else "PARITA NON REGGE", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[parita] {time.time() - t0:.0f}s N3x1-86 max {par['N3_x1_contro_86_F5N']['differenza_massima_netto']:.2e} (oltre 5e-7: "
        f"{par['N3_x1_contro_86_F5N']['settimane_oltre_5e-7']}) | F5x1-86 {par['F5_x1_contro_86_F5']['differenza_massima_netto']:.2e} | "
        f"R-174 senza stop {par['R_contro_174']['differenza_massima_netto_senza_stop']:.2e}, con stop {par['R_contro_174']['differenza_massima_rendimento_con_stop']:.2e} | valida {par['valida']}")
    if not par["valida"]:
        log("PARITA NON REGGE: mi fermo")
        return 1
    if modo == "parita":
        return 0

    # ---- conti, motore orario
    dN = b.conta(ctxN, M, nrow).loc[lg]
    dN.attrs["ordini"] = [0, 0, 0]
    G_N, st_N = b.rapporti_orari(ctxN, righe, lg, anno)
    ap_N = ap_di(ctxN, righe, lg, M, cs)
    conti = {"R": (ctx, dR, G_R, ap_R), "N3": (ctxN, dN, G_N, ap_N)}
    res, sim, ser, ser_sens = {}, {}, {}, {}
    scala = "settimanale con candele a 1 ora, stop del conto vero"
    for regola_n, tag in (("12dic", "12dic"), ("174", "174")):
        for nome, (cx, d, G, ap) in conti.items():
            tv = time.time()
            idv = f"{nome}_{tag}"
            par_v = {"variante": nome, "m": M, "esposizione_lorda": 3.0, "stop": 0.35, "pavimento": 0.65, "ripartenza": regola_n, "margine": b.MARGINE,
                     "spese": "a limite con i pesi di " + ("N3" if nome == "N3" else "F5"), "periodo": f"{lg[0]}..{lg[-1]} giorni dall'epoca (sviluppo)"}
            try:
                with regola(regola_n):
                    s = b.simula(cx, righe, lg, G, d, M, True, "lunedi", ap)
                mt, ws = b.metriche(s, lg, anno, d["netto"].to_numpy())
                vault.controlla_serie(ws, "settimane")
                mt["spese_annue_senza_stop"] = float(d["spese"].mean() * 52)
                mt["costo_medio_per_unita_di_giro"] = float(d["spese"].sum() / d["giro"].sum())
                mt["a_mercato_senza_stop_composto"] = float(np.prod(1 + d["netto_mercato"].to_numpy()) - 1)
                mt["a_limite_senza_stop_composto"] = float(np.prod(1 + d["netto"].to_numpy()) - 1)
                mt["peso_massimo_moneta_lunedi"] = float(np.abs(cx["W5"][righe]).max() * M)
                mt["lunedi_peso_moneta_oltre_60"] = int((np.abs(cx["W5"][righe]) * M > 0.60 + 1e-9).any(axis=1).sum())
                res[idv], sim[idv] = mt, s
                (ser if regola_n == "12dic" else ser_sens)[nome] = ws
                ws.rename("netto").to_csv(RIS / ({"R": "settimane_riferimento", "N3": "settimane_A"}[nome] + ("" if regola_n == "12dic" else "_regola174") + ".csv.gz"))
                log(f"[{idv}] {time.time() - tv:.0f}s comp {mt['rendimento_composto']:+.2f} disc {mt['discesa_fine_settimana']:.3f}/{mt['discesa_dentro_caso_peggiore']:.3f} stop {mt['stop_scatti']} liq {mt['liquidazioni_1pc']}")
            except Exception as e:
                prove.registra(ID, idv, par_v, scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
                log(f"[{idv}] FALLITA {e!r}")
                raise
    # ---- esame in vigore (mazzo di oggi, solo sviluppo)
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: x[x.index <= vault.GIORNO_FINE - 6] for n, x in serie_m.items()}

    def mis(idv, nome):
        return {**te.numeri_settimana(ser[nome]), "annuo": res[idv]["annuo_composto"], "per_anno": res[idv]["per_anno_composto"]}
    ex = ast.esame({"223 N3": ser["N3"], "223 R": ser["R"]}, {"223 N3": mis("N3_12dic", "N3"), "223 R": mis("R_12dic", "R")}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=b.conv))
    iv = {n: ex["candidate"][f"223 {n}"]["in_vigore"] for n in ("N3", "R")}
    for n in ("N3", "R"):
        z_ = ex["candidate"][f"223 {n}"]
        res[f"{n}_12dic"]["esame"] = {k: iv[n][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo")}
        res[f"{n}_12dic"]["esame"]["regola_di_prima_non_ufficiale"] = {k: v for k, v in z_.items() if k != "in_vigore"} if isinstance(z_, dict) else None

    # ---- condizioni
    N, R = res["N3_12dic"], res["R_12dic"]
    cond = {}
    cond["1_meno_stop_di_R_e_al_massimo_1"] = bool(N["stop_scatti"] < R["stop_scatti"] and N["stop_scatti"] <= 1)
    cond["2_discesa_piu_piccola_di_R"] = bool(abs(N["discesa_fine_settimana"]) < abs(R["discesa_fine_settimana"]) and
                                              abs(N["discesa_dentro_caso_peggiore"]) < abs(R["discesa_dentro_caso_peggiore"]) and
                                              abs(N["discesa_dentro_chiusure_orarie"]) < abs(R["discesa_dentro_chiusure_orarie"]))
    cond["3_annuo_almeno_90pc_di_R"] = bool(N["annuo_composto"] >= 0.9 * R["annuo_composto"])
    cond["4_ogni_anno_positivo"] = bool(all(v > 0 for v in N["per_anno_composto"].values()))
    cond["5_nessuna_liquidazione_e_peso_moneta_max_60"] = bool(N["liquidazioni_1pc"] == 0 and N["liquidazioni_2_5pc"] == 0 and N["lunedi_peso_moneta_oltre_60"] == 0)
    cond["6_esame_in_vigore_p080_t3"] = bool(N["esame"]["probabilita"] >= 0.80 and N["esame"]["t"] >= 3)
    # 7: senza i maggiori episodi (settimane tolte dalle serie con stop e dalle ore, catene ricomposte)
    idx_ep = {d_: int(np.flatnonzero(lg == (np.datetime64(d_) - np.datetime64("1970-01-01")).astype(int))[0]) for d_ in EPISODI}
    c7 = {}
    for etichetta, drop in (("senza_2021-02-08", {idx_ep[EPISODI[0]]}), ("senza_2021-02-08_e_2023-12-18", set(idx_ep.values())), ("senza_2023-12-18", {idx_ep[EPISODI[1]]})):
        rr = {}
        for nome, idv in (("N3", "N3_12dic"), ("R", "R_12dic")):
            s = sim[idv]
            dfs, dch, dpe, eq, keep = catena(s, drop)
            nst = sum(1 for e in s["eventi"] if int(np.flatnonzero(lg == (np.datetime64(e["data"]) - np.datetime64("1970-01-01")).astype(int))[0]) not in drop)
            an = len(keep) * 7 / 365.25
            rr[nome] = {"stop": nst, "discesa_fine_settimana": dfs, "discesa_chiusure_orarie": dch, "discesa_caso_peggiore": dpe, "annuo": float(eq ** (1 / an) - 1)}
        rr["a_favore_di_N3"] = bool(rr["N3"]["stop"] < rr["R"]["stop"] and rr["N3"]["stop"] <= 1 and
                                    abs(rr["N3"]["discesa_fine_settimana"]) < abs(rr["R"]["discesa_fine_settimana"]) and
                                    abs(rr["N3"]["discesa_caso_peggiore"]) < abs(rr["R"]["discesa_caso_peggiore"]) and
                                    abs(rr["N3"]["discesa_chiusure_orarie"]) < abs(rr["R"]["discesa_chiusure_orarie"]) and rr["N3"]["annuo"] >= 0.9 * rr["R"]["annuo"])
        c7[etichetta] = rr
    cond["7_senza_i_maggiori_episodi_a_favore_di_N3"] = bool(c7["senza_2021-02-08"]["a_favore_di_N3"] and c7["senza_2021-02-08_e_2023-12-18"]["a_favore_di_N3"])
    esito = "promettente" if all(cond.values()) else "no: " + ", ".join(k for k, v in cond.items() if not v)
    # ---- settimane degli episodi, una per una
    ep = {}
    for d_ in ("2021-02-08", "2023-12-18", "2024-01-08"):
        k = int(np.flatnonzero(lg == (np.datetime64(d_) - np.datetime64("1970-01-01")).astype(int))[0])
        ep[d_] = {n: {"rendimento_settimana": float(sim[f"{n}_12dic"]["rit"][k]), "capitale_inizio": float(sim[f"{n}_12dic"]["capitale"][k]),
                      "minimo_caso_peggiore_su_capitale_inizio": float(np.nanmin(sim[f"{n}_12dic"]["Y"][k]) / sim[f"{n}_12dic"]["capitale"][k]),
                      "netto_senza_stop_a_limite": float((dN if n == "N3" else dR)["netto"].iloc[k])} for n in ("N3", "R")}
    beta_med = {"beta_long_medio": float(np.nanmean(bl_[righe])), "beta_short_medio": float(np.nanmean(bs_[righe])), "a_medio": float(a_[righe].mean()),
                "b_medio": float(b_[righe].mean()), "settimane_a_o_b_al_limite": int(((a_[righe] <= 0.5) | (a_[righe] >= 1.5) | (b_[righe] <= 0.5) | (b_[righe] >= 1.5)).sum())}
    corr = float(np.corrcoef(ser["N3"].to_numpy(), ser["R"].to_numpy())[0, 1])
    sens = {n: {k: res[f"{n}_174"][k] for k in ("rendimento_composto", "annuo_composto", "discesa_fine_settimana", "discesa_dentro_caso_peggiore", "stop_scatti",
                                                "liquidazioni_1pc", "settimane_fuori", "per_anno_composto")} for n in ("N3", "R")}
    out = {"commit": cm, "parita": par, "risultati": res, "condizioni": cond, "esito": esito, "controllo_episodi": c7, "episodi_uno_per_uno": ep,
           "beta_e_scalatura": beta_med, "correlazione_N3_R": corr, "sensibilita_ripartenza_174": sens,
           "candele_a_1_ora": {"R": st_R, "N3": st_N}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=b.conv))
    for nome in ("N3", "R"):
        for tag in ("12dic", "174"):
            r = res[f"{nome}_{tag}"]
            misure = {k: r[k] for k in ("rendimento_composto", "annuo_composto", "per_anno_composto", "discesa_fine_settimana", "discesa_dentro_chiusure_orarie",
                                        "discesa_dentro_caso_peggiore", "stop_scatti", "liquidazioni_1pc", "liquidazioni_2_5pc", "settimane_fuori", "spese_annue_senza_stop",
                                        "funding_annuo_punti", "costo_medio_per_unita_di_giro", "lunedi_peso_moneta_oltre_60", "peso_massimo_moneta_lunedi")}
            misure["sharpe_52"] = r["settimanale_da_equity"]["sharpe"]
            if tag == "12dic":
                misure["esame"] = r["esame"]
                if nome == "N3":
                    misure["condizioni"] = cond
            prove.registra(ID, f"{nome}_{tag}", {"variante": nome, "m": M, "ripartenza": tag, "stop": 0.35, "pavimento": 0.65, "esposizione_lorda": 3.0}, scala, len(righe), misure,
                           (esito if nome == "N3" and tag == "12dic" else "riferimento" if nome == "R" else "sensibilita descrittiva"),
                           note="solo sviluppo, fino al 31 dic 2024", seme=SEME, commit=cm)
    log("CONDIZIONI " + json.dumps(cond))
    log(f"ESITO {esito}")
    for nome in ("N3", "R"):
        r = res[f"{nome}_12dic"]
        log(f"{nome} comp {r['rendimento_composto']:+.2f} annuo {r['annuo_composto']:+.3f} disc {r['discesa_fine_settimana']:.3f}/{r['discesa_dentro_chiusure_orarie']:.3f}/{r['discesa_dentro_caso_peggiore']:.3f} "
            f"sharpe {r['settimanale_da_equity']['sharpe']:.2f} stop {r['stop_scatti']} liq {r['liquidazioni_1pc']}/{r['liquidazioni_2_5pc']} p {r['esame']['probabilita']:.2f} t {r['esame']['t']:.2f}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
