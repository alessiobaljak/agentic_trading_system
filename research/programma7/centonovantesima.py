"""Prova 190 (CENTONOVANTESIMA.md, regole 0b19e49): il momento residuo a settimana (Blitz-Huij-Martens).
A = somma dei residui rispetto al mercato da t-90 a t-8 diviso la deviazione standard dei residui della finestra; B = da t-30 a t-8.
Solo periodo di sviluppo (research/VAULT.md). Riusa contesto, pesi, pesi_g1 e quota_comune della 189 (non modificata).

Uso (dalla radice del repo):
  python3 -m research.programma7.centonovantesima cancello
  python3 -m research.programma7.centonovantesima prova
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

from research.programma7 import centottantanovesima as c189
from research.programma7.centottantanovesima import FINESTRA, MIN_VALIDI, SEME as _S, commit, conv, contesto, pesi, pesi_g1, quota_comune, composto_senza

warnings.filterwarnings("ignore", category=RuntimeWarning)

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centonovantesima"
ID, SEME = "centonovantesima", 190


def segnali(ctx, lettura_universo="giorno", dev="valide", grezzo=False) -> tuple:
    """(A, B, n_validi): matrici [lunedi' x monete]. residuo e_d = r_d - beta*m_d (intercetta non tolta).
    grezzo=True: al posto del residuo il rendimento grezzo (solo per il cancello 0: momento grezzo a 90 giorni, stessa finestra)."""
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
        w = r[i - FINESTRA:i]                                         # giorni L-180..L-1 (riga j = giorno L-180+j)
        giorni = np.arange(L - FINESTRA, L)
        Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"]) if lettura_universo == "giorno" else np.tile(ps["U"][k], (FINESTRA, 1))
        with np.errstate(all="ignore"):
            m = np.nanmean(np.where(Ud & np.isfinite(w), w, np.nan), axis=1)
        ok = np.isfinite(w) & np.isfinite(m)[:, None]
        n = ok.sum(0)
        mm = np.where(ok, m[:, None], np.nan)
        rr = np.where(ok, w, np.nan)
        with np.errstate(all="ignore"):
            mr, mmed = np.nanmean(rr, 0), np.nanmean(mm, 0)
            cov = np.nansum((rr - mr) * (mm - mmed), 0)
            var = np.nansum((mm - mmed) ** 2, 0)
            beta = np.where(var > 0, cov / var, np.nan)
            e = rr if grezzo else rr - beta * mm
            sd = np.nanstd(e, axis=0, ddof=1)
            # giorno t-d sta alla riga FINESTRA-d: t-90..t-8 -> righe 90..172 (da FINESTRA-90 a FINESTRA-8 compreso)
            sA = np.nansum(e[FINESTRA - 90:FINESTRA - 7], 0)
            sB = np.nansum(e[FINESTRA - 30:FINESTRA - 7], 0)
            buono = (n >= MIN_VALIDI) & (sd > 0)
            A[k] = np.where(buono, sA / sd, np.nan)
            B[k] = np.where(buono, sB / sd, np.nan)
        NV[k] = n
    return A, B, NV


def cancello() -> dict:
    from research.programma6 import seconda as sc, sesta as se
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    A, B, _ = segnali(ctx)
    Ag, Bg, _ = segnali(ctx, grezzo=True)
    nA = (np.isfinite(A[righe]) & ps["U"][righe]).sum(1)
    nB = (np.isfinite(B[righe]) & ps["U"][righe]).sum(1)
    nU = ps["U"][righe].sum(1)
    out = {"commit": commit(), "primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe)),
           "monete_con_segnale_A": {"min": int(nA.min()), "mediana": float(np.median(nA)), "max": int(nA.max())},
           "monete_con_segnale_B": {"min": int(nB.min()), "mediana": float(np.median(nB)), "max": int(nB.max())},
           "universo": {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())},
           "lunedi_con_meno_di_20_monete_A": int((nA < 20).sum())}
    S7 = se.funding_7(ctx["pan"], ps["lunedi"] - ctx["pan"]["t0"])
    W5 = pesi(ctx, -S7)
    WA, WB, WAg, WBg = pesi(ctx, A), pesi(ctx, B), pesi(ctx, Ag), pesi(ctx, Bg)
    giorni, Wg = pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W5)
    for k in righe:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    # momento grezzo a 90 giorni (A) e a 30 giorni (B), stessa finestra, diviso la deviazione standard del grezzo
    # (lettura 2 in RISULTATI: la regola dice 'momento grezzo a 90 giorni (stessa finestra)')
    out["quota_in_comune"] = {f"{x}_con_{y}": quota_comune(Wx, Wy, righe) for x, Wx, y, Wy in
                              (("A", WA, "grezzo90", WAg), ("B", WB, "grezzo30", WBg), ("A", WA, "F5", W5), ("A", WA, "G1", WG), ("B", WB, "F5", W5), ("B", WB, "G1", WG), ("A", WA, "B", WB))}
    # lettura alternativa del grezzo: somma non divisa (cambia solo la lista se le volatilita' sono diverse)
    from research.programma7 import prima as pr
    t0_ = int(ctx["pan"]["t0"])
    sommaA = np.full_like(A, np.nan)
    for k in righe:
        L = int(ps["lunedi"][k]); i = L - t0_
        w = ctx["r"][i - FINESTRA:i]
        s = np.nansum(w[FINESTRA - 90:FINESTRA - 7], 0)
        sommaA[k] = np.where(np.isfinite(Ag[k]), s, np.nan)
    out["quota_in_comune"]["A_con_grezzo90_non_diviso"] = quota_comune(WA, pesi(ctx, sommaA), righe)
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=conv))
    print(f"[cancello] {time.time() - t0:.0f}s lunedi {out['lunedi']} {out['primo_lunedi']}..{out['ultimo_lunedi']}; monete A {out['monete_con_segnale_A']} B {out['monete_con_segnale_B']}")
    for k, v in out["quota_in_comune"].items():
        print(f"[cancello] {k}: qualunque lato media {100 * v['qualunque_lato']['media']:.0f}% (max {100 * v['qualunque_lato']['max']:.0f}%, lunedi>60%: {v['qualunque_lato']['lunedi_sopra_60']}/{v['lunedi']}), stesso lato {100 * v['stesso_lato']['media']:.0f}% (lunedi>60%: {v['stesso_lato']['lunedi_sopra_60']})")
    return out


# ---------------------------------------------------------------- la prova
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
    punteggi = {"A": A, "B": B}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    par_comune = {"finestra": FINESTRA, "min_validi": MIN_VALIDI, "quinti": "entrata 20%, uscita sotto 40% (come F5)", "pesi": "inverso della volatilita' a 30 giorni, lato 100%",
                  "esposizione": 2.0, "spese": "a limite (0,02%) con candele a 1 ora, altrimenti a mercato 0,05% + scarto", "stop": "nessuno",
                  "periodo": f"{sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"A": par_comune | {"variante": "A residuo 90-8 giorni / dev. standard; long il quinto piu' alto"},
           "B": par_comune | {"variante": "B residuo 30-8 giorni / dev. standard; long il quinto piu' alto"}}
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
    nuove = {f"190 {k}": v for k, v in sett.items()}
    mis = {f"190 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
    for nome in sett:
        iv = ex["candidate"][f"190 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"190 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"190 {nome}"]["gruppo"]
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
                       iv["esito"] + ("; promettente" if prom else "; non promettente"), note="regole 0b19e49; costi del motore ufficiale", seme=SEME, commit=cm)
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
