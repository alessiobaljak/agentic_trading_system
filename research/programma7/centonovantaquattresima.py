"""Prova 194 (CENTONOVANTAQUATTRESIMA.md, regole d374ad7): l'illiquidita' fra le monete, a settimana come F5.
A = Amihud (media di |rendimento del giorno| / dollari scambiati), B = forbice di Corwin-Schultz; finestra 30 giorni chiusi, long il quinto piu' illiquido.
Solo periodo di sviluppo (research/VAULT.md). Pesi e motore come la 189 e la 193.

Uso (dalla radice del repo, con PYTHONPATH=.):
  python3 -m research.programma7.centonovantaquattresima cancello
  python3 -m research.programma7.centonovantaquattresima prova
Scrive in research/programma7/risultati_centonovantaquattresima/ e in research/trials/centonovantaquattresima.csv.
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

from research.programma7 import centottantanovesima as c189      # solo funzioni di calcolo (pesi, pesi_g1, quota_comune, composto_senza)

warnings.filterwarnings("ignore", category=RuntimeWarning)

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centonovantaquattresima"
ID, SEME = "centonovantaquattresima", 194
FIN, MIN_VALIDI_A, MIN_COPPIE_B = 30, 25, 20
K = 3 - 2 * math.sqrt(2)
commit, conv = c189.commit, c189.conv


def contesto():
    from research.programma6 import ottava as ot, seconda as sc, terza as te
    from research.src import vault
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    # primo lunedi' con 30 giorni di storia del pannello (regola, sezione «Periodo di sviluppo»): giorno 30 >= 30 giorni chiusi prima
    righe = np.flatnonzero((lun >= FIN) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    return {"pan": pan, "ps": ps, "sig": sig, "righe": righe, "lun": lun, "costo": sc.costi_moneta(ps["simboli"])}


def segnali(ctx) -> tuple:
    """(A, B, logvol) per lunedi' x moneta; NaN dove mancano i giorni validi. Finestra: i 30 giorni chiusi prima del lunedi' (righe m-30..m-1)."""
    pan, lun = ctx["pan"], ctx["lun"]
    C, H, L, V = pan["close"], pan["high"], pan["low"], pan["quote_volume"]
    W, S = len(lun), C.shape[1]
    A, B, LV = (np.full((W, S), np.nan) for _ in range(3))
    with np.errstate(all="ignore"):
        r = np.vstack([np.full((1, S), np.nan), C[1:] / C[:-1] - 1])
        r[~np.isfinite(r)] = np.nan
        ill = np.where((V > 0) & np.isfinite(r), np.abs(r) / V, np.nan)       # impatto del giorno
        okHL = np.isfinite(H) & np.isfinite(L) & (H > 0) & (L > 0) & (H >= L)
        Hc, Lc = np.where(okHL, H, np.nan), np.where(okHL, L, np.nan)
        b1 = np.log(Hc / Lc) ** 2                                            # (ln(H/L))^2 del giorno
        beta = b1[1:] + b1[:-1]                                              # coppia (d-1, d), indice d-1
        gam = np.log(np.fmax(Hc[1:], Hc[:-1]) / np.fmin(Lc[1:], Lc[:-1])) ** 2
        alfa = (np.sqrt(2 * beta) - np.sqrt(beta)) / K - np.sqrt(gam / K)
        s = 2 * (np.exp(alfa) - 1) / (1 + np.exp(alfa))
        s = np.where(np.isfinite(s), np.maximum(s, 0.0), np.nan)             # S = 0 se negativa
    for k, m in enumerate(lun):
        m = int(m)
        if m < FIN:
            continue
        w = ill[m - FIN:m]
        nv = np.isfinite(w).sum(0)
        A[k] = np.where(nv >= MIN_VALIDI_A, np.nanmean(w, axis=0), np.nan)
        sp = s[m - FIN:m - 1]                                                # coppie fra i 30 giorni: 29
        npair = np.isfinite(sp).sum(0)
        B[k] = np.where(npair >= MIN_COPPIE_B, np.nanmean(sp, axis=0), np.nan)
        v = np.where(V[m - FIN:m] > 0, V[m - FIN:m], np.nan)
        LV[k] = np.log(np.nanmedian(v, axis=0))
    return A, B, LV


def cancello() -> dict:
    from research.programma6 import seconda as sc, sesta as se
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe, pan = ctx["ps"], ctx["righe"], ctx["pan"]
    A, B, LV = segnali(ctx)
    S7 = se.funding_7(pan, ctx["lun"])
    W5 = c189.pesi(ctx, -S7)
    giorni, Wg = c189.pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    r21 = np.array([k for k in righe if ps["lunedi"][k] >= se.INIZIO])           # F5 e G1 esistono dal 4 gennaio 2021
    WG = np.zeros_like(W5)
    for k in r21:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    nU = ps["U"][righe].sum(1)
    idx_btc, idx_eth = ps["simboli"].index("BTCUSDT"), ps["simboli"].index("ETHUSDT")
    out = {"commit": commit(), "primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe)),
           "lunedi_F5_G1": int(len(r21)), "universo": {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())}}
    for nome, X in (("A", A), ("B", B)):
        n_sig = (np.isfinite(X[righe]) & ps["U"][righe]).sum(1)
        cor = []
        for k in righe:
            m = ps["U"][k] & np.isfinite(X[k]) & np.isfinite(LV[k])
            cor.append(pd.Series(X[k][m]).corr(pd.Series(LV[k][m]), method="spearman") if m.sum() >= 10 else np.nan)
        cor = np.array(cor)
        WX = c189.pesi(ctx, X)
        qc = {f"{nome}_con_{y}": c189.quota_comune(WX, Wy, r21) for y, Wy in (("F5", W5), ("G1", WG))}
        att = [k for k in righe if (WX[k] != 0).any()]
        sh = [(WX[k][idx_btc] < 0, WX[k][idx_eth] < 0, (WX[k] < 0).sum()) for k in att]
        anni = pd.to_datetime(ps["lunedi"][righe] * 86400, unit="s").year.to_numpy()
        stop_dim = bool(abs(np.nanmean(cor)) > 0.8)
        qa = max(v["qualunque_lato"]["media"] for v in qc.values())
        qs = max(v["stesso_lato"]["media"] for v in qc.values())
        stop_quota_qualunque, stop_quota_stesso = bool(qa > 0.6), bool(qs > 0.6)
        out[nome] = {"monete_con_segnale": {"min": int(n_sig.min()), "mediana": float(np.median(n_sig)), "max": int(n_sig.max())},
                     "lunedi_con_meno_di_20_monete_con_segnale": int((n_sig < 20).sum()), "lunedi_con_posizioni": int(len(att)), "lunedi_senza_posizioni": int(len(righe) - len(att)),
                     "primo_lunedi_con_posizioni": sc.data(int(ps["lunedi"][att[0]])) if att else None,
                     "correlazione_rango_con_log_volume_mediano": {"media": float(np.nanmean(cor)), "mediana": float(np.nanmedian(cor)), "min": float(np.nanmin(cor)), "max": float(np.nanmax(cor))},
                     "quota_in_comune": qc, "slot_corti": {"lunedi_con_posizioni": len(att), "corti_medi": float(np.mean([x[2] for x in sh])) if sh else 0.0,
                                                          "lunedi_con_BTC_corto": int(sum(x[0] for x in sh)), "lunedi_con_ETH_corto": int(sum(x[1] for x in sh))},
                     "segnali_per_anno": {int(a): float(np.median(n_sig[anni == a])) for a in np.unique(anni)},
                     "stop_dimensione_sopra_0_8": stop_dim, "stop_quota_sopra_60_qualunque_lato": stop_quota_qualunque, "stop_quota_sopra_60_stesso_lato": stop_quota_stesso,
                     "esito_cancello": "FERMATA" if (stop_dim or stop_quota_qualunque) else "PASSA"}
        a = out[nome]
        print(f"[cancello {nome}] segnali {a['monete_con_segnale']} posizioni da {a['primo_lunedi_con_posizioni']} (senza: {a['lunedi_senza_posizioni']}) | corr dimensione media {a['correlazione_rango_con_log_volume_mediano']['media']:+.3f} | "
              f"quota F5 {100 * qc[f'{nome}_con_F5']['qualunque_lato']['media']:.0f}%/{100 * qc[f'{nome}_con_F5']['stesso_lato']['media']:.0f}% G1 {100 * qc[f'{nome}_con_G1']['qualunque_lato']['media']:.0f}%/{100 * qc[f'{nome}_con_G1']['stesso_lato']['media']:.0f}% | "
              f"BTC corto {a['slot_corti']['lunedi_con_BTC_corto']} ETH corto {a['slot_corti']['lunedi_con_ETH_corto']} su {len(att)} | {a['esito_cancello']}")
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=conv))
    print(f"[cancello] {time.time() - t0:.0f}s lunedi {out['lunedi']} {out['primo_lunedi']}..{out['ultimo_lunedi']}")
    return out


def prova() -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, terza as te
    from research.src import prove, vault
    t0, cm = time.time(), commit()
    RIS.mkdir(parents=True, exist_ok=True)
    cg = json.loads((RIS / "cancello0.json").read_text())
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    lg = ps["lunedi"][righe]
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    A, B, _ = segnali(ctx)
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    par_comune = {"finestra": "30 giorni chiusi", "quinti": "entrata 20%, uscita sotto 40% (come F5), long il piu' illiquido", "pesi": "inverso della volatilita' a 30 giorni, lato 100%",
                  "esposizione": 2.0, "spese": "a limite (0,02%) con candele a 1 ora, altrimenti a mercato 0,05% + scarto", "stop": "nessuno", "periodo": f"{sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"A": par_comune | {"variante": "A Amihud", "minimo_giorni_validi": MIN_VALIDI_A}, "B": par_comune | {"variante": "B Corwin-Schultz", "minimo_coppie_valide": MIN_COPPIE_B}}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"]).loc[lg]
    rif = {k: pd.read_csv(QUI / f, index_col=0)["netto"] for k, f in (("F5", "risultati_ventiquattresima/settimane_F5.csv.gz"), ("G1", "risultati_prima/settimane_G1.csv.gz"))}
    rif = {k: x[(x.index >= lg[0]) & (x.index + 6 <= vault.GIORNO_FINE)] for k, x in rif.items()}
    sett, dett, ris = {}, {}, {}
    for nome in ("A", "B"):
        if cg[nome]["esito_cancello"] == "FERMATA":
            prove.registra(ID, nome, par[nome], scala, cg["lunedi"], {"corr_dimensione": cg[nome]["correlazione_rango_con_log_volume_mediano"]["media"],
                           "quota_F5_qualunque": cg[nome]["quota_in_comune"][f"{nome}_con_F5"]["qualunque_lato"]["media"], "quota_G1_qualunque": cg[nome]["quota_in_comune"][f"{nome}_con_G1"]["qualunque_lato"]["media"]},
                           "FERMATA_CANCELLO_0", note="cancello 0; nessun rendimento calcolato", seme=SEME, commit=cm)
            print(f"[{nome}] FERMATA al cancello 0")
            continue
        try:
            W = c189.pesi(ctx, A if nome == "A" else B)[righe[0]:righe[-1] + 1]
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
            sel2021 = lg >= int(sc.giorno(2021, 1, 4))
            x21 = x[sel2021]
            m["composto_senza_2021"] = float(np.prod(1 + x[lg >= int(sc.giorno(2022, 1, 1))]) - 1)
            m["nota_senza_2021"] = "composto dal 2022-01-03 in poi (senza il 2020 e il 2021)"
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
            sett[nome], dett[nome], ris[nome] = c["netto"], c, m
            print(f"[{nome}] {time.time() - t0:.0f}s sharpe {m['sharpe_52']:.2f} annuo {100 * m['rendimento_composto_annuo']:+.1f}% disc {100 * m['discesa_max_fine_settimana']:.1f}% corr F5 {m['corr_F5']:+.2f} G1 {m['corr_G1']:+.2f}", flush=True)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, nome, par[nome], scala, 0, {"errore": repr(e)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e!r}", flush=True)
    if not sett:
        return 0
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}
    nuove = {f"194 {k}": v for k, v in sett.items()}
    mis = {f"194 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
    for nome in sett:
        iv = ex["candidate"][f"194 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"194 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"194 {nome}"]["gruppo"]
        regge = m["composto_senza_settimana_migliore"] > 0
        corr_ok = abs(m["corr_F5"]) < 0.3 or m["sharpe_dopo_F5"] >= 0.8
        prom = iv["esito"] == "PROMETTENTE" and corr_ok and regge
        m["promettente"] = bool(prom)
        m["condizioni"] = {"esame_in_vigore_promettente": iv["esito"] == "PROMETTENTE", "corr_F5_sotto_0_3": bool(abs(m["corr_F5"]) < 0.3),
                           "sharpe_dopo_F5": m["sharpe_dopo_F5"], "regge_senza_settimana_migliore": bool(regge)}
        sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
        dett[nome].to_csv(RIS / f"conto_{nome}.csv.gz")
        prove.registra(ID, nome, par[nome], scala, m["settimane"],
                       {"sharpe_52": m["sharpe_52"], "annuo": m["rendimento_composto_annuo"], "discesa_max": m["discesa_max_fine_settimana"], "t": iv["t"], "p": iv["probabilita"],
                        "per_anno": m["per_anno_composto"], "corr_F5": m["corr_F5"], "corr_G1": m["corr_G1"], "sharpe_dopo_F5": m["sharpe_dopo_F5"],
                        "spese_annue": m["spese_annue_punti"], "funding_annuo": m["funding_annuo_punti"], "senza_settimana_migliore": m["composto_senza_settimana_migliore"]},
                       iv["esito"] + ("; promettente" if prom else "; non promettente"), note="regole d374ad7; costi del motore ufficiale", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "varianti": ris}, indent=1, default=conv))
    for nome in sett:
        m = ris[nome]
        print(f"{nome}: {m['esame']['esito']} t {m['esame']['t']:.2f} p {m['esame']['probabilita']:.2f} | senza migliore {100 * m['composto_senza_settimana_migliore']:+.0f}% | promettente {m['promettente']}")
    print(f"[fatto] {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "cancello":
        cancello()
        raise SystemExit(0)
    if modo == "prova":
        raise SystemExit(prova())
    print(__doc__)
    raise SystemExit(2)
