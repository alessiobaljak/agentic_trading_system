"""Prova 189 (CENTOTTANTANOVESIMA.md, regole 5f84aa1): il rischio al ribasso fra le monete, a settimana come F5.
A = beta dei giorni di mercato in calo meno beta pieno (Ang-Chen-Xing); B = co-asimmetria (Harvey-Siddique).
Solo periodo di sviluppo (research/VAULT.md): dati con research/src/vault.py, nessuna serie oltre il 31 dicembre 2024.

Uso (dalla radice del repo):
  python3 -m research.programma7.centottantanovesima cancello   # cancello 0 + sensibilita' delle letture (liste, mai rendimenti)
  python3 -m research.programma7.centottantanovesima prova      # le due varianti A e B, l'esame e i criteri
Scrive in research/programma7/risultati_centottantanovesima/ e in research/trials/centottantanovesima.csv.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
import traceback
from pathlib import Path

import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=RuntimeWarning)

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centottantanovesima"
ID, SEME = "centottantanovesima", 189
FINESTRA, MIN_VALIDI = 180, 150
INIZIO_LUNEDI = 18813            # 2021-07-05: primo lunedi' con 180 giorni di storia dal 4 gennaio 2021 (lettura 1 in RISULTATI)


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def contesto():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te
    from research.src import vault
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    C = pan["close"]
    with np.errstate(all="ignore"):
        r = C[1:] / C[:-1] - 1                                       # chiusura su chiusura, NaN dove manca (riga d = rendimento del giorno d)
    r = np.vstack([np.full((1, C.shape[1]), np.nan), r])
    r[~np.isfinite(r)] = np.nan
    righe = np.flatnonzero((ps["lunedi"] >= INIZIO_LUNEDI) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    return {"pan": pan, "ps": ps, "sig": sig, "r": r, "righe": righe, "costo": sc.costi_moneta(ps["simboli"])}


def segnali(ctx, lettura_universo="giorno", lettura_cov="sottoinsieme", lettura_media_cs="valide") -> tuple:
    """(A, B, n_validi): matrici [lunedi' x monete] per le righe di ps; NaN dove il segnale non c'e'.
    lettura_universo: 'giorno' = m con l'universo della settimana di ogni giorno (regola, lettura 2); 'lunedi' = universo del lunedi' di decisione.
    lettura_cov: 'sottoinsieme' = cov e var con le medie dei soli giorni in calo (lettura 3); 'totale' = scarti dalla media dei giorni validi.
    lettura_media_cs: 'valide' = scarti dalla media dei giorni validi della moneta (lettura 4); 'finestra' = mu dalla media di m su tutta la finestra."""
    from research.programma7 import prima as pr
    pan, ps, r = ctx["pan"], ctx["ps"], ctx["r"]
    t0 = int(pan["t0"])
    nl, S = len(ps["lunedi"]), r.shape[1]
    A = np.full((nl, S), np.nan)
    B = np.full((nl, S), np.nan)
    NV = np.zeros((nl, S), dtype=int)
    for k in ctx["righe"]:
        L = int(ps["lunedi"][k])
        i = L - t0
        w = r[i - FINESTRA:i]                                         # solo righe fino alla domenica prima
        giorni = np.arange(L - FINESTRA, L)
        Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"]) if lettura_universo == "giorno" else np.tile(ps["U"][k], (FINESTRA, 1))
        with np.errstate(all="ignore"):
            m = np.nanmean(np.where(Ud & np.isfinite(w), w, np.nan), axis=1)
        mbar = np.nanmean(m)
        giu = m < mbar
        ok = np.isfinite(w) & np.isfinite(m)[:, None]
        n = ok.sum(0)
        mm = np.where(ok, m[:, None], np.nan)
        rr = np.where(ok, w, np.nan)
        with np.errstate(all="ignore"):
            mr, mmed = np.nanmean(rr, 0), np.nanmean(mm, 0)
            cov = np.nansum((rr - mr) * (mm - mmed), 0)
            var = np.nansum((mm - mmed) ** 2, 0)
            beta = np.where(var > 0, cov / var, np.nan)
            okd = ok & giu[:, None]
            nd = okd.sum(0)
            rd, md = np.where(okd, w, np.nan), np.where(okd, m[:, None], np.nan)
            if lettura_cov == "sottoinsieme":
                mrd, mmd = np.nanmean(rd, 0), np.nanmean(md, 0)
            else:
                mrd, mmd = mr, mmed
            covd = np.nansum((rd - mrd) * (md - mmd), 0)
            vard = np.nansum((md - mmd) ** 2, 0)
            betam = np.where((vard > 0) & (nd >= 2), covd / vard, np.nan)
            eps = rr - mr
            mu = (mm - mmed) if lettura_media_cs == "valide" else (mm - mbar)
            den = np.sqrt(np.nanmean(eps ** 2, 0)) * np.nanmean(mu ** 2, 0)
            cosk = np.where(den > 0, np.nanmean(eps * mu ** 2, 0) / den, np.nan)
        buono = n >= MIN_VALIDI
        A[k] = np.where(buono, betam - beta, np.nan)
        B[k] = np.where(buono, cosk, np.nan)
        NV[k] = n
    return A, B, NV


def pesi(ctx, punteggio: np.ndarray) -> np.ndarray:
    """Come F5: pesi_banda su ps['U'] e sigma a 30 giorni, solo le righe della prova (le altre a zero)."""
    from research.programma6 import ventiquattresima as vq
    ps, sig = ctx["ps"], ctx["sig"]
    W = vq.pesi_banda(np.where(np.isfinite(sig), punteggio, np.nan), ps["U"], sig)
    return W


def pesi_g1(ctx) -> tuple:
    """I pesi giornalieri di G1 (come prima.py, solo i pesi) nei lunedi' della prova: per il cancello 0."""
    from research.programma6 import ottava as ot, sesta as se, ventiquattresima as vq
    from research.programma7 import prima as pr
    from research.src import vault
    pan, ps = ctx["pan"], ctx["ps"]
    giorni = np.arange(se.INIZIO, int(ps["lunedi"][-1]) + 7, dtype=np.int64)      # fino alla domenica dell'ultima settimana intera
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    W = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    return giorni, W


def quota_comune(Wx: np.ndarray, Wy: np.ndarray, righe) -> dict:
    """Per ogni lunedi': dei nomi della lista di X (lunghi + corti), quanti stanno anche nella lista di Y (qualunque lato; stesso lato)."""
    qa, qs = [], []
    for k in righe:
        x, y = Wx[k], Wy[k]
        nx = (x != 0).sum()
        if nx == 0 or (y != 0).sum() == 0:
            continue
        qa.append(((x != 0) & (y != 0)).sum() / nx)
        qs.append(((np.sign(x) == np.sign(y)) & (x != 0)).sum() / nx)
    qa, qs = np.array(qa), np.array(qs)
    return {"lunedi": int(len(qa)), "qualunque_lato": {"media": float(qa.mean()), "mediana": float(np.median(qa)), "max": float(qa.max()), "lunedi_sopra_60": int((qa > 0.6).sum())},
            "stesso_lato": {"media": float(qs.mean()), "mediana": float(np.median(qs)), "max": float(qs.max()), "lunedi_sopra_60": int((qs > 0.6).sum())}}


def cancello() -> dict:
    from research.programma6 import seconda as sc
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    A, B, NV = segnali(ctx)
    n_sig = (np.isfinite(A[righe]) & ps["U"][righe]).sum(1)          # solo le monete dell'universo del lunedi'
    nB = (np.isfinite(B[righe]) & ps["U"][righe]).sum(1)
    nU = ps["U"][righe].sum(1)
    out = {"commit": commit(), "primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe)),
           "monete_con_segnale_A": {"min": int(n_sig.min()), "mediana": float(np.median(n_sig)), "max": int(n_sig.max())},
           "monete_con_segnale_B": {"min": int(nB.min()), "mediana": float(np.median(nB)), "max": int(nB.max())},
           "universo": {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())},
           "lunedi_con_meno_di_20_monete_A": int((n_sig < 20).sum()), "lunedi_con_meno_di_20_monete_B": int((nB < 20).sum()),
           "coppie_lunedi_moneta_universo_senza_segnale_A": int(((ps["U"][righe]) & ~np.isfinite(A[righe])).sum())}
    # liste: F5, G1 e A, B
    from research.programma6 import sesta as se
    S7 = se.funding_7(ctx["pan"], ps["lunedi"] - ctx["pan"]["t0"])
    W5 = pesi(ctx, -S7)
    WA, WB = pesi(ctx, A), pesi(ctx, -B)
    giorni, Wg = pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W5)
    for k in righe:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    out["monete_in_lista"] = {"A": float(np.median([(WA[k] != 0).sum() for k in righe])), "B": float(np.median([(WB[k] != 0).sum() for k in righe])),
                              "F5": float(np.median([(W5[k] != 0).sum() for k in righe])), "G1": float(np.median([(WG[k] != 0).sum() for k in righe]))}
    out["quota_in_comune"] = {f"{x}_con_{y}": quota_comune(Wx, Wy, righe) for x, Wx in (("A", WA), ("B", WB)) for y, Wy in (("F5", W5), ("G1", WG))}
    out["quota_in_comune"]["A_con_B"] = quota_comune(WA, WB, righe)
    # sensibilita' alle letture: solo l'accordo fra le liste (mai i rendimenti)
    base_lista = {"A": WA, "B": WB}
    sens = {}
    for nome, kw in {"universo_del_lunedi": {"lettura_universo": "lunedi"}, "covarianza_dalle_medie_totali": {"lettura_cov": "totale"},
                     "mu_dalla_media_della_finestra": {"lettura_media_cs": "finestra"}}.items():
        A2, B2, _ = segnali(ctx, **kw)
        WA2, WB2 = pesi(ctx, A2), pesi(ctx, -B2)
        sens[nome] = {"A": {"lista_in_comune_con_la_base": quota_comune(WA, WA2, righe)["stesso_lato"]["media"],
                            "correlazione_rango_media": float(np.nanmean([pd.Series(A[k]).corr(pd.Series(A2[k]), method="spearman") for k in righe]))},
                      "B": {"lista_in_comune_con_la_base": quota_comune(WB, WB2, righe)["stesso_lato"]["media"],
                            "correlazione_rango_media": float(np.nanmean([pd.Series(B[k]).corr(pd.Series(B2[k]), method="spearman") for k in righe]))}}
    out["sensibilita_letture"] = sens
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=conv))
    print(f"[cancello] {time.time() - t0:.0f}s lunedi {out['lunedi']} {out['primo_lunedi']}..{out['ultimo_lunedi']}; monete con segnale A {out['monete_con_segnale_A']} B {out['monete_con_segnale_B']}")
    for k, v in out["quota_in_comune"].items():
        print(f"[cancello] {k}: qualunque lato media {100 * v['qualunque_lato']['media']:.0f}% (max {100 * v['qualunque_lato']['max']:.0f}%, lunedi sopra 60%: {v['qualunque_lato']['lunedi_sopra_60']}/{v['lunedi']}), stesso lato media {100 * v['stesso_lato']['media']:.0f}% (max {100 * v['stesso_lato']['max']:.0f}%)")
    for k, v in sens.items():
        print(f"[letture] {k}: A liste in comune {100 * v['A']['lista_in_comune_con_la_base']:.0f}% rango {v['A']['correlazione_rango_media']:.3f}; B {100 * v['B']['lista_in_comune_con_la_base']:.0f}% rango {v['B']['correlazione_rango_media']:.3f}")
    return out


# ------------------------------------------------------------------------------------------------ la prova
def composto_senza(x: np.ndarray, i) -> float:
    return float(np.prod(np.delete(1 + x, i)) - 1)


def prova() -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, terza as te
    from research.src import prove, vault
    t0, cm = time.time(), commit()
    RIS.mkdir(parents=True, exist_ok=True)
    cg = json.loads((RIS / "cancello0.json").read_text())
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    lg = ps["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    A, B, _ = segnali(ctx)
    punteggi = {"A": A, "B": -B}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    par_comune = {"finestra": FINESTRA, "min_validi": MIN_VALIDI, "quinti": "entrata 20%, uscita sotto 40% (come F5)", "pesi": "inverso della volatilita' a 30 giorni, lato 100%",
                  "esposizione": 2.0, "spese": "a limite (0,02%) con candele a 1 ora, altrimenti a mercato 0,05% + scarto", "stop": "nessuno",
                  "periodo": f"{sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"A": par_comune | {"variante": "A beta dei giorni in calo meno beta pieno; long il quinto piu' alto"},
           "B": par_comune | {"variante": "B co-asimmetria; long il quinto piu' basso"}}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"]).loc[lg]
    rif = {k: pd.read_csv(QUI / f, index_col=0)["netto"] for k, f in (("F5", "risultati_ventiquattresima/settimane_F5.csv.gz"), ("G1", "risultati_prima/settimane_G1.csv.gz"))}
    rif = {k: x[(x.index >= lg[0]) & (x.index + 6 <= vault.GIORNO_FINE)] for k, x in rif.items()}        # tagliate subito: nessun dato del periodo chiuso
    sett, dett, ris = {}, {}, {}
    for nome in ("A", "B"):
        try:
            W = pesi(ctx, punteggi[nome])[righe[0]:righe[-1] + 1]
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
            senza21 = x[anno != 2021]
            b_ = np.polyfit(btc.to_numpy(), x, 1)
            m = {"settimane": int(len(x)), "rendimento_composto_totale": float(eq[-1] - 1), "rendimento_composto_annuo": float(eq[-1] ** (1 / anni_tot) - 1),
                 "sharpe_52": float(x.mean() / sd * math.sqrt(52)) if sd > 0 else 0.0, "discesa_max_fine_settimana": float((eq / np.maximum.accumulate(eq) - 1).min()),
                 "per_anno_composto": comp, "per_anno_somma": ast.per_anno(c["netto"]), "anni_positivi": f"{sum(v > 0 for v in comp.values())}/{len(comp)}",
                 "spese_annue_punti": float(c["spese"].mean() * 52), "spese_mercato_annue_punti": float(c["spese_mercato"].mean() * 52),
                 "funding_annuo_punti": float(c["funding"].mean() * 52), "lordo_annuo_punti": float(c["lordo"].mean() * 52),
                 "giro_medio_settimana": float(c["giro"].mean()), "costo_medio_per_unita_di_giro": float(c["spese"].sum() / c["giro"].sum()),
                 "monete_medie_aperte": float(c["monete"][c["monete"] > 0].mean()), "settimane_senza_posizioni": int((c["monete"] == 0).sum()),
                 "composto_senza_settimana_migliore": composto_senza(x, i_max), "settimana_migliore": sc.data(int(lg[i_max])), "rendimento_settimana_migliore": float(x[i_max]),
                 "composto_senza_2021": float(np.prod(1 + senza21) - 1), "composto_senza_settimana_migliore_e_senza_2021": float(np.prod(1 + np.delete(x, i_max)[np.delete(anno, i_max) != 2021]) - 1),
                 "beta_btc": float(b_[0]), "extra_btc_annuo": float(b_[1] * 52),
                 "ordini": {"variazioni": n_tot, "eseguite_con_il_limite": n_lim, "senza_candele_a_1_ora": n_senza}}
            for k in ("F5", "G1"):
                j = c["netto"].index.intersection(rif[k].index)
                y, z = c.loc[j, "netto"].to_numpy(), rif[k].loc[j].to_numpy()
                bb = np.polyfit(z, y, 1)
                res = y - (bb[0] * z + bb[1])
                se_ = res.std(ddof=2) / math.sqrt(len(j))
                m[f"corr_{k}"] = float(np.corrcoef(y, z)[0, 1])
                m[f"corr_{k}_settimane"] = int(len(j))
                m[f"sharpe_dopo_{k}"] = float(bb[1] / res.std(ddof=2) * math.sqrt(52))
                m[f"t_intercetta_{k}"] = float(bb[1] / se_)
                m[f"beta_su_{k}"] = float(bb[0])
            sett[nome], dett[nome], ris[nome] = c["netto"], c, m
            print(f"[{nome}] {time.time() - t0:.0f}s sharpe {m['sharpe_52']:.2f} annuo {100 * m['rendimento_composto_annuo']:+.1f}% disc {100 * m['discesa_max_fine_settimana']:.1f}% corr F5 {m['corr_F5']:+.2f} G1 {m['corr_G1']:+.2f}", flush=True)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, nome, par[nome], scala, 0, {"errore": repr(e)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e!r}", flush=True)
    # ---------- esame in vigore, mazzo tagliato al periodo di sviluppo (come le prove 184-187) ----------
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}
    nuove = {f"189 {k}": v for k, v in sett.items()}
    mis = {f"189 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
    for nome in sett:
        iv = ex["candidate"][f"189 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"189 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"189 {nome}"]["gruppo"]
        regge = m["composto_senza_settimana_migliore"] > 0
        prom = iv["esito"] == "PROMETTENTE" and abs(m["corr_F5"]) < 0.3 and regge
        m["promettente"] = bool(prom)
        m["condizioni"] = {"esame_in_vigore_promettente": iv["esito"] == "PROMETTENTE", "corr_F5_sotto_0_3": bool(abs(m["corr_F5"]) < 0.3), "regge_senza_settimana_migliore": bool(regge)}
        sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
        dett[nome].to_csv(RIS / f"conto_{nome}.csv.gz")
        prove.registra(ID, nome, par[nome], scala, m["settimane"],
                       {"sharpe_52": m["sharpe_52"], "annuo": m["rendimento_composto_annuo"], "discesa_max": m["discesa_max_fine_settimana"], "t": iv["t"], "p": iv["probabilita"],
                        "per_anno": m["per_anno_composto"], "corr_F5": m["corr_F5"], "corr_G1": m["corr_G1"], "sharpe_dopo_F5": m["sharpe_dopo_F5"],
                        "spese_annue": m["spese_annue_punti"], "funding_annuo": m["funding_annuo_punti"], "senza_settimana_migliore": m["composto_senza_settimana_migliore"]},
                       iv["esito"] + ("; promettente" if prom else "; non promettente"), note="regole 5f84aa1; costi del motore ufficiale", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello": {k: cg[k] for k in ("lunedi", "primo_lunedi", "ultimo_lunedi")}, "varianti": ris}, indent=1, default=conv))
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
