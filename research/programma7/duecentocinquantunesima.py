"""Prova 251 (DUECENTOCINQUANTUNESIMA.md, regole e913c2a): la persistenza propria di ogni moneta (rapporto di varianza di Lo e MacKinlay)
decide se seguire o contrariare l'ultima settimana, a settimana come F5. ct = (VR - 1) * z7; long il quinto piu' alto, short il piu' basso.
A: N = 180, q = 7; B: N = 270, q = 14. Solo periodo di sviluppo (research/VAULT.md). Motore, pesi, spese: prove 189 e 231, non modificati.
Uso (dalla radice del repo): python3 -m research.programma7.duecentocinquantunesima cancello | prova
"""
from __future__ import annotations

import json, math, sys, time, traceback, warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7.centottantanovesima import commit, conv, composto_senza, pesi, pesi_g1, quota_comune
from research.programma7 import centottantanovesima as p189
from research.programma7 import duecentotrentunesima as p231

warnings.filterwarnings("ignore", category=RuntimeWarning)
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentocinquantunesima"
ID, SEME = "duecentocinquantunesima", 251
PRIMO_LUNEDI = 18631            # 2021-01-04
GIRI = 100
VAR = {"A": (180, 7), "B": (270, 14)}            # (N, q)
MINIMO_VALIDI = 0.85


def contesto():
    from research.src import vault
    ctx = p189.contesto()
    ps = ctx["ps"]
    ctx["righe"] = np.flatnonzero((ps["lunedi"] >= PRIMO_LUNEDI) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    assert ctx["righe"][0] + len(ctx["righe"]) - 1 == ctx["righe"][-1]
    assert int(ps["lunedi"][ctx["righe"][-1]]) == 20080
    with np.errstate(all="ignore"):
        lc = np.log(ctx["pan"]["close"].astype(float))
    lr = np.vstack([np.full((1, lc.shape[1]), np.nan), lc[1:] - lc[:-1]])
    lr[~np.isfinite(lr)] = np.nan
    ctx["lr"] = lr                                  # lr[t] = ln(chiusura(t) / chiusura(t-1)), riga t = giorno t - t0
    return ctx


def vr_z(lr: np.ndarray, e: int, N: int, q: int) -> tuple:
    """Rapporto di varianza (forma non distorta di Lo e MacKinlay) e z della settimana appena finita, con i giorni e-N .. e-1 (riga e = il lunedi')."""
    r = lr[e - N:e]
    v = np.isfinite(r)
    n = v.sum(0).astype(float)
    r0 = np.where(v, r, 0.0)
    with np.errstate(all="ignore"):
        mu = r0.sum(0) / n
        s1 = (np.where(v, r - mu, 0.0) ** 2).sum(0) / (n - 1)
        cs = np.vstack([np.zeros((1, r.shape[1])), np.cumsum(r0, axis=0)])
        cv = np.vstack([np.zeros((1, r.shape[1])), np.cumsum(v, axis=0)])
        Rq = cs[q:] - cs[:-q]                                   # N - q + 1 finestre sovrapposte
        ok = (cv[q:] - cv[:-q]) == q
        sq = (np.where(ok, Rq - q * mu, 0.0) ** 2).sum(0) / (q * (n - q + 1) * (1 - q / n))
        vr = sq / s1
        z = np.where(ok[-1], Rq[-1], np.nan) / (math.sqrt(q) * np.sqrt(s1))
    bad = (n < MINIMO_VALIDI * N) | ~(s1 > 0) | ~np.isfinite(vr)
    return np.where(bad, np.nan, vr), np.where(bad, np.nan, z)


def segnali(ctx, N: int, q: int, spostamento: int = 0):
    """(VR, z, ct): matrici [lunedi' x monete]; la finestra finisce `spostamento` giorni prima del lunedi' (per la stabilita')."""
    ps, t0, lr = ctx["ps"], int(ctx["pan"]["t0"]), ctx["lr"]
    nl, S = len(ps["lunedi"]), lr.shape[1]
    VR, Z = np.full((nl, S), np.nan), np.full((nl, S), np.nan)
    for k in ctx["righe"]:
        e = int(ps["lunedi"][k]) - t0 - spostamento
        if e - N - 1 >= 0:
            VR[k], Z[k] = vr_z(lr, e, N, q)
    return VR, Z, (VR - 1) * Z


def cancello() -> dict:
    from research.programma6 import seconda as sc, sesta as se
    from research.src import prove
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    cm = commit()
    ctx = contesto()
    ps, righe, pan = ctx["ps"], ctx["righe"], ctx["pan"]
    U, sig, idx = ps["U"], ctx["sig"], ps["lunedi"] - int(pan["t0"])
    close, qv = pan["close"], pan["quote_volume"]
    S7 = se.funding_7(pan, idx)
    with np.errstate(all="ignore"):
        r30 = np.full(U.shape, np.nan)
        lvol = np.full(U.shape, np.nan)
        r7 = np.full(U.shape, np.nan)
        for k in righe:
            i = idx[k]
            r30[k] = close[i - 1] / close[i - 31] - 1
            r7[k] = close[i - 1] / close[i - 8] - 1
            lvol[k] = np.log(np.nanmean(qv[i - 30:i], axis=0))
    W5 = pesi(ctx, -S7)
    giorni, Wg = pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W5)
    for k in righe:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    out = {"commit": cm, "primo_lunedi_calendario": sc.data(PRIMO_LUNEDI), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi_calendario": int(len(righe)), "varianti": {}}
    for nome, (N, q) in VAR.items():
        VR, Z, CT = segnali(ctx, N, q)
        W = pesi(ctx, CT)
        n_sig = np.array([int((np.isfinite(CT[k]) & U[k] & np.isfinite(sig[k]) & (sig[k] > 0)).sum()) for k in righe])
        attive = np.abs(W[righe]).sum(1) > 0
        primo = int(righe[np.flatnonzero(attive)[0]]) if attive.any() else None
        o = {"N": N, "q": q, "monete_con_segnale_nell_universo": {"min": int(n_sig.min()), "mediana": float(np.median(n_sig)), "max": int(n_sig.max())},
             "lunedi_con_posizioni": int(attive.sum()), "lunedi_saltati": [(sc.data(int(ps["lunedi"][k])), int(n)) for k, n, a in zip(righe, n_sig, attive) if not a],
             "primo_lunedi_buono": sc.data(int(ps["lunedi"][primo])) if primo is not None else None}
        ra = righe[attive]
        o["monete_per_lato_mediana"] = {"long": float(np.median((W[ra] > 0).sum(1))), "short": float(np.median((W[ra] < 0).sum(1)))}
        o["quota_stesso_lato"] = {}
        for rn, Wr in (("F5", W5), ("G1", WG)):
            o["quota_stesso_lato"][rn] = p231.quota_lato(W[ra], Wr[ra])
        o["quota_in_comune_189"] = {rn: quota_comune(W, Wr, ra) for rn, Wr in (("F5", W5), ("G1", WG))}
        Ur = U & np.isfinite(CT)
        cr = {}
        cr["punteggio_F5_e_G1"] = p231.corr_rango(CT[ra], -S7[ra], Ur[ra])          # il punteggio di G1 il lunedi' e' lo stesso di F5 (-funding a 7 giorni)
        cr["z_da_solo"] = p231.corr_rango(CT[ra], Z[ra], Ur[ra])
        cr["rendimento_7"] = p231.corr_rango(CT[ra], r7[ra], Ur[ra])
        cr["rendimento_30"] = p231.corr_rango(CT[ra], r30[ra], Ur[ra])
        cr["ln_volume_30"] = p231.corr_rango(CT[ra], lvol[ra], Ur[ra])
        cr["volatilita_30"] = p231.corr_rango(CT[ra], sig[ra], Ur[ra])
        o["correlazione_rango"] = cr
        # contenuto della misura
        VRs, _, _ = segnali(ctx, N, q, 7)                                   # VR del lunedi' precedente (finestra spostata di 7 giorni)
        VRp, _, _ = segnali(ctx, N, q, N)                                   # VR dei N giorni precedenti
        Uv = U & np.isfinite(VR)
        o["stabilita_VR_lunedi_consecutivi"] = p231.corr_rango(VR[ra], VRs[ra], Uv[ra])
        o["VR_contro_VR_dei_N_giorni_prima"] = p231.corr_rango(VR[ra], VRp[ra], Uv[ra])
        if nome == "B":                                                      # lettura letterale della regola (180 giorni, q = 7), per sensibilita'
            VRl, _, _ = segnali(ctx, 180, 7)
            VRlp, _, _ = segnali(ctx, 180, 7, 180)
            o["VR_contro_VR_dei_180_giorni_prima_lettura_letterale_con_VR_180_q7"] = p231.corr_rango(VRl[ra], VRlp[ra], (U & np.isfinite(VRl))[ra])
        anni = pd.to_datetime(ps["lunedi"][ra] * 86400, unit="s").year
        o["VR_medio_per_anno"] = {int(a): float(np.nanmean(np.where(Uv[ra][anni == a], VR[ra][anni == a], np.nan))) for a in sorted(set(anni))}
        o["quota_VR_sopra_1_per_anno"] = {int(a): float(np.nansum(np.where(Uv[ra][anni == a], VR[ra][anni == a] > 1, np.nan)) / Uv[ra][anni == a].sum()) for a in sorted(set(anni))}
        stop = []
        for rn in ("F5", "G1"):
            for lato in ("long", "short"):
                if o["quota_stesso_lato"][rn][lato] > 0.35:
                    stop.append(f"quota stesso lato {rn} {lato} {100 * o['quota_stesso_lato'][rn][lato]:.0f}% sopra 35%")
        c = cr["punteggio_F5_e_G1"]
        if abs(c) > 0.30:
            stop.append(f"correlazione per rango con il punteggio di F5 e G1 {c:+.2f}")
        if cr["z_da_solo"] > 0.60:
            stop.append(f"e' il momento a una settimana ({cr['z_da_solo']:+.2f})")
        elif cr["z_da_solo"] < -0.60:
            stop.append(f"e' l'inversione a una settimana ({cr['z_da_solo']:+.2f})")
        for k in ("rendimento_30", "ln_volume_30", "volatilita_30"):
            if abs(cr[k]) > 0.60:
                stop.append(f"{k} {cr[k]:+.2f} sopra 0,60 in valore assoluto")
        if not o["stabilita_VR_lunedi_consecutivi"] > 0.50:
            stop.append(f"VR non stabile fra lunedi' consecutivi ({o['stabilita_VR_lunedi_consecutivi']:+.2f}, serve sopra 0,50)")
        if not o["VR_contro_VR_dei_N_giorni_prima"] > 0.15:
            stop.append(f"VR contro VR dei {N} giorni prima {o['VR_contro_VR_dei_N_giorni_prima']:+.2f} (serve sopra 0,15)")
        o["si_ferma"], o["motivi"] = bool(stop), stop
        out["varianti"][nome] = o
        prove.registra(ID, f"{nome}_cancello0", {"N": N, "q": q, "regola": "cancello 0 contro F5 e G1, prima di ogni rendimento"}, "settimanale", int(attive.sum()),
                       {k: o[k] for k in ("monete_con_segnale_nell_universo", "quota_stesso_lato", "correlazione_rango", "stabilita_VR_lunedi_consecutivi", "VR_contro_VR_dei_N_giorni_prima",
                                          "primo_lunedi_buono", "VR_medio_per_anno", "quota_VR_sopra_1_per_anno")},
                       "FERMATA" if stop else "passato", note="; ".join(stop), seme=SEME, commit=cm)
        print(f"[cancello {nome}] {time.time() - t0:.0f}s monete con segnale {o['monete_con_segnale_nell_universo']} lunedi attivi {o['lunedi_con_posizioni']}/{len(righe)} primo {o['primo_lunedi_buono']} per lato {o['monete_per_lato_mediana']}")
        print(f"   quota stesso lato F5 {o['quota_stesso_lato']['F5']} G1 {o['quota_stesso_lato']['G1']}")
        print("   rango", {k: round(v, 3) for k, v in cr.items()}, "| stab", round(o["stabilita_VR_lunedi_consecutivi"], 3), "VR vs VR prima", round(o["VR_contro_VR_dei_N_giorni_prima"], 3))
        print("   VR medio per anno", {a: round(v, 3) for a, v in o["VR_medio_per_anno"].items()}, "quota >1", {a: round(v, 2) for a, v in o["quota_VR_sopra_1_per_anno"].items()})
        print("   SI FERMA:" if stop else "   passato", stop)
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=conv, ensure_ascii=False))
    return out


def nw_t(d: np.ndarray) -> tuple:
    """Media e t robusto di Newey e West (Bartlett, ritardo = int(4 (n/100)^(2/9)))."""
    n = len(d)
    L = int(4 * (n / 100) ** (2 / 9))
    x = d - d.mean()
    g0 = (x @ x) / n
    s = g0 + 2 * sum((1 - j / (L + 1)) * (x[j:] @ x[:-j]) / n for j in range(1, L + 1))
    return float(d.mean()), float(d.mean() / math.sqrt(max(s, 1e-18) / n))


def prova() -> int:
    from research.programma6 import asticella as ast, sesta as se, terza as te
    from research.programma7.duecentocinquesima import quota
    from research.programma7.duecentoventiquattresima import sharpe as sh, disc, comp, anni_neg, riferimento_g1
    from research.src import prove, vault
    t0, cm = time.time(), commit()
    cg = json.loads((RIS / "cancello0.json").read_text())
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    lg = ps["lunedi"][righe]
    ult = vault.GIORNO_FINE - 6
    R, F = ps["R"][righe[0]:righe[-1] + 1], ps["F"][righe[0]:righe[-1] + 1]
    simboli, costo = ps["simboli"], ctx["costo"]
    anno_all = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()

    def conto(W):
        d = p231.conto(W, R, F, costo, lg, simboli)
        d.index = lg
        return d

    def leggi(f):
        x = pd.read_csv(QUI.parent / f, index_col=0)["netto"]
        return x[(x.index >= lg[0]) & (x.index <= ult)]
    f5_file, g1_file = leggi("programma6/risultati_controllo_parita/settimane_F5.csv.gz"), leggi("programma7/risultati_prima/settimane_G1.csv.gz")
    for x in (f5_file, g1_file):
        vault.controlla_serie(x, "settimane")
        assert all(d in x.index for d in lg)
    # F5 ricalcolata dal suo motore, controllo di parita'
    S7 = se.funding_7(ctx["pan"], ps["lunedi"] - int(ctx["pan"]["t0"]))
    W5 = pesi(ctx, -S7)[righe[0]:righe[-1] + 1]
    c5 = conto(W5)
    parita = float(np.abs(c5["netto"].to_numpy() - f5_file.loc[lg].to_numpy()).max())
    print(f"[F5] parita' con il file di controllo: differenza massima {parita:.2e} (ricalcolata {sh(c5['netto']):.2f}, file {sh(f5_file.loc[lg]):.2f})", flush=True)
    f5_all = f5_file.loc[lg].astype(float)
    btc = pd.Series(ps["R"][righe[0]:righe[-1] + 1, simboli.index("BTCUSDT")], index=lg)
    qd = quota(vault.pannello_sviluppo(), pd.Index(lg), False)
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    sett, dett, ris, Wv, CTv, VRv, Zv, base = {}, {}, {}, {}, {}, {}, {}, {}
    for nome, (N, q) in VAR.items():
        par = {"N": N, "q": q, "segnale": "(VR-1)*z, long il quinto alto, short il basso", "quinti": "entrata 20%, uscita oltre 40% (come F5)", "pesi": "inverso della volatilita' a 30 giorni, lato 100%",
               "spese": "a limite 0,02% con candele a 1 ora, altrimenti mercato 0,05% + scarto", "giri_caso": GIRI}
        if cg["varianti"][nome]["si_ferma"]:
            prove.registra(ID, nome, par, scala, 0, {"cancello": cg["varianti"][nome]["motivi"]}, "FERMATA al cancello 0", note="; ".join(cg["varianti"][nome]["motivi"]), seme=SEME, commit=cm)
            print(f"[{nome}] fermata dal cancello 0", flush=True)
            continue
        try:
            VR, Z, CT = segnali(ctx, N, q)
            W = pesi(ctx, CT)[righe[0]:righe[-1] + 1]
            att = np.abs(W).sum(1) > 0
            first = int(np.flatnonzero(att)[0])
            c = conto(W)
            vault.controlla_serie(c["netto"], "settimane")
            sl = slice(first, None)                                    # stesse settimane per variante e F5: dal primo lunedi' buono della variante
            x = c["netto"].to_numpy()[sl]
            lgv = lg[sl]
            fx = f5_all.to_numpy()[sl]
            anno = anno_all[sl]
            nx = pd.Series(x, index=lgv)
            nfx = pd.Series(fx, index=lgv)
            sd = x.std(ddof=1)
            eq = np.cumprod(1 + x)
            anni_tot = len(x) * 7 / 365.25
            cmp_ = ast.per_anno_composto(nx)
            i_max = int(np.argmax(x))
            d_m, d_t = nw_t(x - fx)
            m = {"settimane": int(len(x)), "primo_lunedi": __import__("research.programma6.seconda", fromlist=["x"]).data(int(lgv[0])), "settimane_senza_posizioni": int((~att[sl]).sum()),
                 "rendimento_composto_totale": float(eq[-1] - 1), "rendimento_composto_annuo": float(eq[-1] ** (1 / anni_tot) - 1),
                 "sharpe_52": float(x.mean() / sd * math.sqrt(52)) if sd > 0 else 0.0, "volatilita_annua": float(sd * math.sqrt(52)), "discesa_max": disc(x), "per_anno_composto": cmp_,
                 "anni_positivi": f"{sum(v > 0 for v in cmp_.values())}/{len(cmp_)}", "spese_annue_punti": float(c['spese'].to_numpy()[sl].mean() * 52), "funding_annuo_punti": float(c['funding'].to_numpy()[sl].mean() * 52),
                 "lordo_annuo_punti": float(c['lordo'].to_numpy()[sl].mean() * 52), "giro_medio_settimana": float(c['giro'].to_numpy()[sl].mean()),
                 "costo_medio_per_unita_di_giro": float(c['spese'].to_numpy()[sl].sum() / c['giro'].to_numpy()[sl].sum()),
                 "long_annuo": float(c['long'].to_numpy()[sl].mean() * 52), "short_annuo": float(c['short'].to_numpy()[sl].mean() * 52),
                 "composto_senza_settimana_migliore": composto_senza(x, i_max), "settimana_migliore": __import__("research.programma6.seconda", fromlist=["x"]).data(int(lgv[i_max])),
                 "F5_stesse_settimane": {"composto_annuo": float(np.prod(1 + fx) ** (1 / anni_tot) - 1), "composto_totale": float(np.prod(1 + fx) - 1), "sharpe_52": sh(fx), "discesa": disc(fx),
                                         "volatilita_annua": float(fx.std(ddof=1) * math.sqrt(52)), "per_anno": ast.per_anno_composto(nfx)},
                 "differenza_con_F5_media_settimanale": d_m, "differenza_con_F5_t_newey_west": d_t,
                 "corr_F5": float(np.corrcoef(x, fx)[0, 1]), "corr_G1": float(np.corrcoef(x, g1_file.loc[lgv].to_numpy(float))[0, 1]), "corr_BTC": float(np.corrcoef(x, btc.loc[lgv].to_numpy())[0, 1]),
                 "quota_guadagno_long": float(c['long'].to_numpy()[sl].sum() / max(1e-12, (c['long'].to_numpy()[sl] + c['short'].to_numpy()[sl]).sum())),
                 "ordini_a_limite_controllo_spese": None}
            m["controllo_spese_veloci_contro_cs"] = p231.controllo_veloce_spese({"R": R, "dec": lg, "simboli": simboli, "costo": costo}, W) if nome == "A" else None
            # senza le 5 monete che pesano di piu'
            top = np.argsort(-np.abs(W).mean(0))[:5]
            W5m = W.copy()
            W5m[:, top] = 0.0
            m["senza_le_5_monete_piu_pesanti"] = {"monete": [simboli[j] for j in top], "composto_annuo": float(np.prod(1 + conto(W5m)["netto"].to_numpy()[sl]) ** (1 / anni_tot) - 1),
                                                  "sharpe_52": sh(conto(W5m)["netto"].to_numpy()[sl]), "nota": "pesi delle 5 monete azzerati, senza rinormalizzare"}
            # verso inverso (descrittivo)
            Wi = pesi(ctx, -CT)[righe[0]:righe[-1] + 1]
            ci = conto(Wi)["netto"].to_numpy()[sl]
            m["verso_inverso"] = {"sharpe_52": sh(ci), "composto_annuo": float(np.prod(1 + ci) ** (1 / anni_tot) - 1), "non_migliore": bool(sh(ci) <= float(m["sharpe_52"]))}
            # compagne 90/10, 80/20, 70/30 contro F5 e F5 + 20% Bitcoin
            rb = riferimento_g1(nfx, qd.loc[lgv] if hasattr(qd, "loc") else qd)
            mb, tutte = {}, True
            for qv in (0.1, 0.2, 0.3):
                mix = (1 - qv) * nfx + qv * nx
                r = {"composto": comp(mix), "sharpe": sh(mix), "discesa": disc(mix), "F5_sharpe": sh(nfx), "F5_discesa": disc(nfx), "rif_btc_sharpe": sh(rb), "rif_btc_discesa": disc(rb)}
                r["batte_in_sharpe"] = bool(r["sharpe"] > max(r["F5_sharpe"], r["rif_btc_sharpe"]))
                r["discesa_entro_5_punti"] = bool(r["discesa"] >= max(r["F5_discesa"], r["rif_btc_discesa"]) - 0.05)
                r["compagna"] = r["batte_in_sharpe"] and r["discesa_entro_5_punti"]
                tutte &= r["compagna"]
                mb[f"{int((1 - qv) * 100)}_{int(qv * 100)}"] = r
            m["compagne"], m["regola_delle_compagne"] = mb, bool(tutte)
            sett[nome], dett[nome], ris[nome], Wv[nome], CTv[nome], VRv[nome], Zv[nome], base[nome] = c["netto"], c, m, W, CT, VR, Z, (sl, first)
            print(f"[{nome}] {time.time() - t0:.0f}s dal {m['primo_lunedi']} sharpe {m['sharpe_52']:.2f} annuo {100 * m['rendimento_composto_annuo']:+.1f}% disc {100 * m['discesa_max']:.1f}% | F5 stesse sett. {m['F5_stesse_settimane']['sharpe_52']:.2f} {100 * m['F5_stesse_settimane']['composto_annuo']:+.1f}% | corr F5 {m['corr_F5']:+.2f}", flush=True)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, nome, par, scala, 0, {"errore": repr(e)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e!r}", flush=True)
            traceback.print_exc()
    if not sett:
        return 1
    # ---------- contro il caso: VR mescolato fra le monete valide della stessa settimana (si tiene z) ----------
    U = ps["U"]
    for nome in sett:
        N, q = VAR[nome]
        sl, first = base[nome]
        sharpes = []
        for i in range(GIRI):
            rng = np.random.default_rng(SEME + i)
            V = VRv[nome].copy()
            for k in righe:
                ix = np.flatnonzero(np.isfinite(V[k]) & np.isfinite(Zv[nome][k]) & U[k])
                if len(ix) > 1:
                    V[k, ix] = V[k, rng.permutation(ix)]
            Wc = pesi(ctx, (V - 1) * Zv[nome])[righe[0]:righe[-1] + 1]
            sharpes.append(sh(conto(Wc)["netto"].to_numpy()[sl]))
            if i == 0:
                print(f"[caso {nome}] un giro {time.time() - t0:.0f}s", flush=True)
        sharpes = np.array(sharpes)
        ris[nome]["caso"] = {"giri": GIRI, "p50": float(np.percentile(sharpes, 50)), "p95": float(np.percentile(sharpes, 95)), "max": float(sharpes.max()),
                             "quota_giri_sotto_il_vero": float((sharpes < ris[nome]["sharpe_52"]).mean()), "sopra_p95": bool(ris[nome]["sharpe_52"] > np.percentile(sharpes, 95))}
        print(f"[caso {nome}] {time.time() - t0:.0f}s vero {ris[nome]['sharpe_52']:.2f} p95 {ris[nome]['caso']['p95']:.2f}", flush=True)
    # ---------- esame in vigore, mazzo tagliato al periodo di sviluppo ----------
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ult] for n, s in serie_m.items()}
    nuove = {f"251 {k}": sett[k].iloc[base[k][0]] if False else sett[k].iloc[base[k][1]:] for k in sett}
    mis = {f"251 {k}": {**te.numeri_settimana(nuove[f"251 {k}"]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    for nome in sett:
        iv = ex["candidate"][f"251 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"251 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"251 {nome}"]["gruppo"]
        cond = {"cancello0_passato": True, "esame_in_vigore_promettente_oppure_compagne": bool(iv["esito"] == "PROMETTENTE" or m["regola_delle_compagne"]),
                "sopra_p95_caso": m["caso"]["sopra_p95"], "verso_inverso_non_migliore": m["verso_inverso"]["non_migliore"], "senza_settimana_migliore_positivo": bool(m["composto_senza_settimana_migliore"] > 0)}
        m["condizioni"], m["promettente"] = cond, bool(all(cond.values()))
        sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
        dett[nome].to_csv(RIS / f"conto_{nome}.csv.gz")
        prove.registra(ID, nome, {"N": VAR[nome][0], "q": VAR[nome][1], "giri_caso": GIRI}, scala, m["settimane"],
                       {"sharpe_52": m["sharpe_52"], "annuo": m["rendimento_composto_annuo"], "discesa_max": m["discesa_max"], "t_esame": iv["t"], "p": iv["probabilita"], "per_anno": m["per_anno_composto"],
                        "corr_F5": m["corr_F5"], "corr_G1": m["corr_G1"], "caso_p95": m["caso"]["p95"], "F5_sharpe": m["F5_stesse_settimane"]["sharpe_52"], "t_diff_F5": m["differenza_con_F5_t_newey_west"],
                        "compagne": m["regola_delle_compagne"], "senza_settimana_migliore": m["composto_senza_settimana_migliore"], "spese_annue": m["spese_annue_punti"], "funding_annuo": m["funding_annuo_punti"]},
                       iv["esito"] + ("; promettente" if m["promettente"] else "; non promettente"), note="regole e913c2a; costi del motore ufficiale", seme=SEME, commit=cm)
    f5_ser = f5_all
    f5_ser.rename("netto").to_csv(RIS / "settimane_F5.csv.gz")
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "parita_F5": parita, "cancello": {n: {k: v for k, v in o.items() if k != "lunedi_saltati"} for n, o in cg["varianti"].items()}, "varianti": ris}, indent=1, default=conv))
    for nome in sett:
        m = ris[nome]
        print(f"{nome}: {m['esame']['esito']} t {m['esame']['t']:.2f} p {m['esame']['probabilita']:.2f} | caso {m['caso']['sopra_p95']} | compagne {m['regola_delle_compagne']} | senza migliore {100 * m['composto_senza_settimana_migliore']:+.0f}% | promettente {m['promettente']}")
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
