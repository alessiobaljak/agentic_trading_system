"""Prova 195 (CENTONOVANTACINQUESIMA.md, regole d374ad7): il ritardo di prezzo fra le monete (Hou e Moskowitz 2005), a settimana come F5.
A = D1 (1 - R2 ristretta / R2 piena), B = D3 (pesi 1..4 sui |t| dei ritardi del mercato); finestra 180 giorni chiusi, long il quinto piu' in ritardo.
Solo periodo di sviluppo (research/VAULT.md). Pesi e motore come la 189 (nessuna regola di ripartenza).

Uso (dalla radice del repo, con PYTHONPATH=.):
  python3 -m research.programma7.centonovantacinquesima cancello
  python3 -m research.programma7.centonovantacinquesima prova
Scrive in research/programma7/risultati_centonovantacinquesima/ e in research/trials/centonovantacinquesima.csv.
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
RIS = QUI / "risultati_centonovantacinquesima"
ID, SEME = "centonovantacinquesima", 195
FIN, MIN_VALIDI, RITARDI = 180, 150, 4
INIZIO_LUNEDI = c189.INIZIO_LUNEDI            # 2021-07-05, come la 189
commit, conv = c189.commit, c189.conv


def contesto():
    from research.programma6 import ottava as ot, seconda as sc, terza as te
    from research.programma7 import prima as pr
    from research.src import vault
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    C = pan["close"]
    with np.errstate(all="ignore"):
        r = C[1:] / C[:-1] - 1                                       # chiusura su chiusura (riga d = rendimento del giorno d)
    r = np.vstack([np.full((1, C.shape[1]), np.nan), r])
    r[~np.isfinite(r)] = np.nan
    righe = np.flatnonzero((ps["lunedi"] >= INIZIO_LUNEDI) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    # mercato m(t): media semplice dei rendimenti delle monete dell'universo della settimana di quel giorno (anche la moneta stessa)
    T, t0 = r.shape[0], int(pan["t0"])
    giorni = np.arange(int(ps["lunedi"][0]), min(t0 + T, int(ps["lunedi"][-1]) + 7), dtype=np.int64)   # fino alla fine dell'ultima settimana con universo
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    rr = r[giorni - t0]
    with np.errstate(all="ignore"):
        mk = np.nanmean(np.where(Ud & np.isfinite(rr), rr, np.nan), axis=1)
    m = np.full(T, np.nan)
    m[giorni - t0] = mk
    return {"pan": pan, "ps": ps, "sig": sig, "r": r, "m": m, "righe": righe, "lun": lun, "costo": sc.costi_moneta(ps["simboli"])}


def _ols(X, y):
    """Minimi quadrati (costante gia' in X): (coefficienti, somma dei quadrati dei residui, (X'X)^-1) oppure None."""
    try:
        inv = np.linalg.inv(X.T @ X)
    except np.linalg.LinAlgError:
        return None
    b = inv @ (X.T @ y)
    e = y - X @ b
    return b, float(e @ e), inv


def segnali(ctx) -> tuple:
    """(D1, D3) per lunedi' x moneta (solo monete dell'universo del lunedi'); NaN dove manca. Finestra: righe L-180..L-1 (giorni chiusi)."""
    pan, ps, r, m = ctx["pan"], ctx["ps"], ctx["r"], ctx["m"]
    t0 = int(pan["t0"])
    nl, S = len(ps["lunedi"]), r.shape[1]
    D1, D3 = (np.full((nl, S), np.nan) for _ in range(2))
    for k in ctx["righe"]:
        i = int(ps["lunedi"][k]) - t0
        idx = np.arange(i - FIN, i)
        Xm = np.column_stack([m[idx - n] for n in range(RITARDI + 1)])        # m(t), m(t-1) .. m(t-4)
        okm = np.isfinite(Xm).all(1)
        for j in np.flatnonzero(ps["U"][k]):
            y = r[idx, j]
            ok = okm & np.isfinite(y)
            n = int(ok.sum())
            if n < MIN_VALIDI:
                continue
            yy = y[ok]
            sst = float(((yy - yy.mean()) ** 2).sum())
            if sst <= 0:
                continue
            Xp = np.hstack([np.ones((n, 1)), Xm[ok]])
            fr, fp = _ols(Xp[:, :2], yy), _ols(Xp, yy)
            if fr is None or fp is None:
                continue
            r2r, r2p = 1 - fr[1] / sst, 1 - fp[1] / sst
            if r2p > 0:
                D1[k, j] = 1 - r2r / r2p
            s2 = fp[1] / (n - Xp.shape[1])
            if s2 > 0:
                t = np.abs(fp[0] / np.sqrt(s2 * np.diag(fp[2])))             # t[0]=costante, t[1]=b0, t[2..5]=b1..b4
                num = float((np.arange(1, RITARDI + 1) * t[2:]).sum())
                den = float(t[1]) + num
                if den > 0:
                    D3[k, j] = num / den
    return D1, D3


def liquidita(ctx) -> tuple:
    """Per il cancello: (Amihud a 30 giorni, log del volume mediano a 30 giorni), definizione come nella 194 (calcolata qui, non letta da li')."""
    pan, ps, r = ctx["pan"], ctx["ps"], ctx["r"]
    V, t0 = pan["quote_volume"], int(pan["t0"])
    nl, S = len(ps["lunedi"]), r.shape[1]
    AM, LV = np.full((nl, S), np.nan), np.full((nl, S), np.nan)
    with np.errstate(all="ignore"):
        ill = np.where((V > 0) & np.isfinite(r), np.abs(r) / V, np.nan)
        for k in ctx["righe"]:
            i = int(ps["lunedi"][k]) - t0
            w = ill[i - 30:i]
            AM[k] = np.where(np.isfinite(w).sum(0) >= 25, np.nanmean(w, axis=0), np.nan)
            v = np.where(V[i - 30:i] > 0, V[i - 30:i], np.nan)
            LV[k] = np.log(np.nanmedian(v, axis=0))
    return AM, LV


def cancello() -> dict:
    from research.programma6 import seconda as sc, sesta as se
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    D1, D3 = segnali(ctx)
    AM, LV = liquidita(ctx)
    S7 = se.funding_7(ctx["pan"], ctx["lun"])
    W5 = c189.pesi(ctx, -S7)
    giorni, Wg = c189.pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    r21 = np.array([k for k in righe if ps["lunedi"][k] >= se.INIZIO])
    WG = np.zeros_like(W5)
    for k in r21:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    nU = ps["U"][righe].sum(1)
    idx_btc, idx_eth = ps["simboli"].index("BTCUSDT"), ps["simboli"].index("ETHUSDT")
    out = {"commit": commit(), "primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe)),
           "lunedi_F5_G1": int(len(r21)), "universo": {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())}}
    for nome, X in (("A", D1), ("B", D3)):
        n_sig = (np.isfinite(X[righe]) & ps["U"][righe]).sum(1)
        cor = {}
        for etich, Y in (("amihud_30", AM), ("log_volume_mediano_30", LV)):
            c = []
            for k in righe:
                m = ps["U"][k] & np.isfinite(X[k]) & np.isfinite(Y[k])
                c.append(pd.Series(X[k][m]).corr(pd.Series(Y[k][m]), method="spearman") if m.sum() >= 10 else np.nan)
            c = np.array(c)
            cor[etich] = {"media": float(np.nanmean(c)), "mediana": float(np.nanmedian(c)), "min": float(np.nanmin(c)), "max": float(np.nanmax(c))}
        WX = c189.pesi(ctx, X)
        qc = {f"{nome}_con_{y}": c189.quota_comune(WX, Wy, r21) for y, Wy in (("F5", W5), ("G1", WG))}
        att = [k for k in righe if (WX[k] != 0).any()]
        sh = [(WX[k][idx_btc] < 0, WX[k][idx_eth] < 0, (WX[k] < 0).sum()) for k in att]
        anni = pd.to_datetime(ps["lunedi"][righe] * 86400, unit="s").year.to_numpy()
        qa = max(v["qualunque_lato"]["media"] for v in qc.values())
        stop_quota = bool(qa > 0.6)
        xs = np.concatenate([X[k][ps["U"][k] & np.isfinite(X[k])] for k in righe])
        quota_sotto = [float((X[k][ps["U"][k] & np.isfinite(X[k])] < 0.02).mean()) for k in righe if (ps["U"][k] & np.isfinite(X[k])).any()]
        out[nome] = {"monete_con_segnale": {"min": int(n_sig.min()), "mediana": float(np.median(n_sig)), "max": int(n_sig.max())},
                     "lunedi_con_meno_di_20_monete_con_segnale": int((n_sig < 20).sum()), "lunedi_con_posizioni": int(len(att)), "lunedi_senza_posizioni": int(len(righe) - len(att)),
                     "primo_lunedi_con_posizioni": sc.data(int(ps["lunedi"][att[0]])) if att else None,
                     "correlazione_rango": cor, "quota_in_comune": qc,
                     "slot_corti": {"lunedi_con_posizioni": len(att), "corti_medi": float(np.mean([x[2] for x in sh])) if sh else 0.0,
                                    "lunedi_con_BTC_corto": int(sum(x[0] for x in sh)), "lunedi_con_ETH_corto": int(sum(x[1] for x in sh))},
                     "segnali_per_anno": {int(a): float(np.median(n_sig[anni == a])) for a in np.unique(anni)},
                     "distribuzione_segnale": {"quantili_5_25_50_75_95": [float(q) for q in np.quantile(xs, [0.05, 0.25, 0.5, 0.75, 0.95])], "media": float(xs.mean()),
                                               "quota_sotto_0_02_media_dei_lunedi": float(np.mean(quota_sotto)), "lunedi_con_maggioranza_sotto_0_02": int(sum(q > 0.5 for q in quota_sotto)),
                                               "lunedi_totali": len(quota_sotto)},
                     "stop_quota_sopra_60_qualunque_lato": stop_quota, "esito_cancello": "FERMATA" if stop_quota else "PASSA"}
        a = out[nome]
        print(f"[cancello {nome}] segnali {a['monete_con_segnale']} posizioni da {a['primo_lunedi_con_posizioni']} (senza: {a['lunedi_senza_posizioni']}) | corr rango Amihud {cor['amihud_30']['media']:+.3f} volume {cor['log_volume_mediano_30']['media']:+.3f} | "
              f"quota F5 {100 * qc[f'{nome}_con_F5']['qualunque_lato']['media']:.0f}%/{100 * qc[f'{nome}_con_F5']['stesso_lato']['media']:.0f}% G1 {100 * qc[f'{nome}_con_G1']['qualunque_lato']['media']:.0f}%/{100 * qc[f'{nome}_con_G1']['stesso_lato']['media']:.0f}% | "
              f"segnale mediana {a['distribuzione_segnale']['quantili_5_25_50_75_95'][2]:.3f} sotto0,02 {100 * a['distribuzione_segnale']['quota_sotto_0_02_media_dei_lunedi']:.0f}% | {a['esito_cancello']}")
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

    D1, D3 = segnali(ctx)
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    par_comune = {"finestra": "180 giorni chiusi, almeno 150 validi", "mercato": "media semplice dei rendimenti delle monete dell'universo della settimana di ogni giorno", "ritardi": 4,
                  "quinti": "entrata 20%, uscita sotto 40% (come F5), long il piu' in ritardo", "pesi": "inverso della volatilita' a 30 giorni, lato 100%",
                  "esposizione": 2.0, "spese": "a limite (0,02%) con candele a 1 ora, altrimenti a mercato 0,05% + scarto", "stop": "nessuno", "periodo": f"{sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"A": par_comune | {"variante": "A D1"}, "B": par_comune | {"variante": "B D3"}}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"]).loc[lg]
    rif = {k: pd.read_csv(QUI / f, index_col=0)["netto"] for k, f in (("F5", "risultati_ventiquattresima/settimane_F5.csv.gz"), ("G1", "risultati_prima/settimane_G1.csv.gz"))}
    rif = {k: x[(x.index >= lg[0]) & (x.index + 6 <= vault.GIORNO_FINE)] for k, x in rif.items()}
    sett, dett, ris = {}, {}, {}
    for nome in ("A", "B"):
        if cg[nome]["esito_cancello"] == "FERMATA":
            prove.registra(ID, nome, par[nome], scala, cg["lunedi"], {"quota_F5_qualunque": cg[nome]["quota_in_comune"][f"{nome}_con_F5"]["qualunque_lato"]["media"],
                           "quota_G1_qualunque": cg[nome]["quota_in_comune"][f"{nome}_con_G1"]["qualunque_lato"]["media"]},
                           "FERMATA_CANCELLO_0", note="cancello 0; nessun rendimento calcolato", seme=SEME, commit=cm)
            print(f"[{nome}] FERMATA al cancello 0")
            continue
        try:
            W = c189.pesi(ctx, D1 if nome == "A" else D3)[righe[0]:righe[-1] + 1]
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
            m["composto_senza_2021"] = float(np.prod(1 + x[lg >= int(sc.giorno(2022, 1, 1))]) - 1)
            m["nota_senza_2021"] = "composto dal 2022-01-03 in poi (la prova parte il 2021-07-05)"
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
    nuove = {f"195 {k}": v for k, v in sett.items()}
    mis = {f"195 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
    for nome in sett:
        iv = ex["candidate"][f"195 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"195 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"195 {nome}"]["gruppo"]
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
