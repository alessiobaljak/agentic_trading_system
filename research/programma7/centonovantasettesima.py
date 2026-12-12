"""Prova 197 (CENTONOVANTASETTESIMA.md, regole d374ad7): F5 con il funding che dura (frequenza nel quinto piu' caro in 30 giorni; mediana a 30 giorni).
Periodo di sviluppo soltanto (research/VAULT.md): dati solo da research/src/vault.py. Motore = quello della 174 (come la 186: b.conta, m = 1, ordini limite).

Uso (dalla radice del repo):
  python3 -m research.programma7.centonovantasettesima cancello   # cancello 0, descrittivo, nessun rendimento
  python3 -m research.programma7.centonovantasettesima prova      # solo se il cancello 0 e' passato
Scrive in research/programma7/risultati_centonovantasettesima/ e in research/trials/centonovantasettesima.csv.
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

from research.programma7 import centosettantaquattresima as b
from research.programma7 import centottantanovesima as c189
from research.programma7.centottantatreesima import nw_t

warnings.filterwarnings("ignore", category=RuntimeWarning)

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centonovantasettesima"
SEME, ID = 197, "centonovantasettesima"
FINESTRA, MIN_VALIDI = 30, 25


def contesto():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te
    from research.src import vault
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    righe = np.flatnonzero((ps["lunedi"] >= se.INIZIO) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    return {"pan": pan, "ps": ps, "sig": sig, "S7": S7, "righe": righe, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"],
            "costo": sc.costi_moneta(ps["simboli"]), "lunedi": ps["lunedi"], "ore": ore}


def segnali(ctx, valido="funding_non_zero", soglia="alto_>0.8_basso_<=0.2"):
    """(A, B, n_validi) [lunedi' x monete]; A = (giorni nel quinto alto - giorni nel quinto basso) / giorni validi; B = mediana del funding. NaN dove < 25 giorni validi.
    valido: 'funding_non_zero' (lettura 1: il funding del giorno c'e' se e' diverso da zero) oppure 'prezzo' (la moneta ha il prezzo del giorno).
    soglia: 'alto_>0.8_basso_<=0.2' (lettura 2) oppure 'stretta' (alto >= 0.8, basso < 0.2)."""
    from research.programma7 import prima as pr
    pan, ps = ctx["pan"], ctx["ps"]
    t0 = int(pan["t0"])
    f = pan["funding"]
    nl, S = len(ps["lunedi"]), f.shape[1]
    A = np.full((nl, S), np.nan)
    B = np.full((nl, S), np.nan)
    NV = np.zeros((nl, S), dtype=int)
    for k in ctx["righe"]:
        L = int(ps["lunedi"][k])
        i = L - t0
        w = f[i - FINESTRA:i]                                         # solo le righe fino alla domenica prima
        giorni = np.arange(L - FINESTRA, L)
        Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
        ok = np.isfinite(w) & Ud
        ok &= (w != 0) if valido == "funding_non_zero" else np.isfinite(pan["close"][i - FINESTRA:i])
        wv = np.where(ok, w, np.nan)
        pct = pd.DataFrame(wv).rank(axis=1, pct=True).to_numpy()      # rango medio sui pari merito, fra le monete valide del giorno
        alto = (pct > 0.8) if soglia.startswith("alto_>") else (pct >= 0.8)
        basso = (pct <= 0.2) if soglia.startswith("alto_>") else (pct < 0.2)
        n = ok.sum(0)
        buono = n >= MIN_VALIDI
        with np.errstate(all="ignore"):
            A[k] = np.where(buono, (alto.sum(0) - basso.sum(0)) / n, np.nan)
            B[k] = np.where(buono, np.nanmedian(wv, axis=0), np.nan)
        NV[k] = n
    return A, B, NV


def pesi(ctx, punteggio):
    from research.programma6 import ventiquattresima as vq
    sig = ctx["sig"]
    return vq.pesi_banda(np.where(np.isfinite(sig), punteggio, np.nan), ctx["ps"]["U"], sig)


def liste(ctx, **kw):
    A, B, NV = segnali(ctx, **kw)
    return {"riferimento": pesi(ctx, -ctx["S7"]), "A": pesi(ctx, -A), "B": pesi(ctx, -B)}, A, B, NV


def corr_rango(ctx, X, Y, righe):
    U = ctx["ps"]["U"]
    v = []
    for k in righe:
        m = U[k] & np.isfinite(X[k]) & np.isfinite(Y[k])
        if m.sum() >= 10:
            v.append(pd.Series(X[k, m]).corr(pd.Series(Y[k, m]), method="spearman"))
    return float(np.nanmean(v)), float(np.nanmedian(v)), float(np.nanmin(v)), float(np.nanmax(v)), int(len(v))


def cancello() -> dict:
    from research.programma6 import seconda as sc
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    W, A, B, NV = liste(ctx)
    giorni, Wg = c189.pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W["riferimento"])
    for k in righe:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    S7 = ctx["S7"]
    nU = ps["U"][righe].sum(1)
    out = {"primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe)),
           "universo": {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())}}
    for nome, X in (("A", A), ("B", B)):
        n = (np.isfinite(X[righe]) & ps["U"][righe]).sum(1)
        out[f"monete_con_segnale_{nome}"] = {"min": int(n.min()), "mediana": float(np.median(n)), "max": int(n.max())}
    out["monete_in_lista"] = {k: float(np.median([(W[k][r] != 0).sum() for r in righe])) for k in W} | {"G1": float(np.median([(WG[r] != 0).sum() for r in righe]))}
    out["quota_in_comune"] = {f"{x}_con_{y}": c189.quota_comune(W[x], Wy, righe) for x in ("A", "B") for y, Wy in (("F5", W["riferimento"]), ("G1", WG))}
    out["quota_in_comune"]["A_con_B"] = c189.quota_comune(W["A"], W["B"], righe)
    # correlazione per rango, per lunedi' sulle monete dell'universo; segno: il segnale di F5 e' -S7, quello di A e' -A, di B -B
    out["correlazione_rango_con_F5"] = {}
    for nome, X in (("A", -A), ("B", -B)):
        m, md, mn, mx, nl = corr_rango(ctx, X, -S7, righe)
        out["correlazione_rango_con_F5"][nome] = {"media": m, "mediana": md, "min": mn, "max": mx, "lunedi": nl}
    # sensibilita' alle letture: solo l'accordo fra le liste (mai i rendimenti)
    sens = {}
    for nome_s, kw in {"validi_dal_prezzo": {"valido": "prezzo"}, "soglia_stretta": {"soglia": "stretta"}}.items():
        W2, _, _, _ = liste(ctx, **kw)
        sens[nome_s] = {x: c189.quota_comune(W[x], W2[x], righe)["stesso_lato"]["media"] for x in ("A", "B")}
        sens[nome_s] |= {f"{x}_con_F5": c189.quota_comune(W2[x], W["riferimento"], righe)["qualunque_lato"]["media"] for x in ("A", "B")}
    out["sensibilita_letture_liste_in_comune_con_la_base"] = sens
    # soglie delle regole: quota in comune sopra 60% o correlazione per rango sopra 0,6 in valore assoluto
    ferma = {}
    for x in ("A", "B"):
        q = out["quota_in_comune"][f"{x}_con_F5"]
        r = out["correlazione_rango_con_F5"][x]["media"]
        ferma[x] = {"quota_qualunque_lato": q["qualunque_lato"]["media"], "quota_stesso_lato": q["stesso_lato"]["media"], "corr_rango": r,
                    "ferma_quota_qualunque_lato": bool(q["qualunque_lato"]["media"] > 0.6), "ferma_quota_stesso_lato": bool(q["stesso_lato"]["media"] > 0.6),
                    "ferma_correlazione": bool(abs(r) > 0.6)}
        ferma[x]["ferma"] = bool(ferma[x]["ferma_quota_qualunque_lato"] or ferma[x]["ferma_quota_stesso_lato"] or ferma[x]["ferma_correlazione"])
    out["esito_cancello"] = ferma
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=c189.conv))
    print(f"[cancello] {time.time() - t0:.0f}s lunedi {out['lunedi']} {out['primo_lunedi']}..{out['ultimo_lunedi']}; con segnale A {out['monete_con_segnale_A']} B {out['monete_con_segnale_B']}; lista mediana {out['monete_in_lista']}")
    for x in ("A", "B"):
        f_ = ferma[x]
        print(f"[cancello] {x}: con F5 quota qualunque lato {100 * f_['quota_qualunque_lato']:.0f}% stesso lato {100 * f_['quota_stesso_lato']:.0f}%, rango {f_['corr_rango']:+.2f} -> ferma {f_['ferma']}")
        for k in ("G1",):
            q = out["quota_in_comune"][f"{x}_con_{k}"]
            print(f"[cancello] {x} con {k}: qualunque lato {100 * q['qualunque_lato']['media']:.0f}% stesso lato {100 * q['stesso_lato']['media']:.0f}%")
    print(f"[letture] {sens}")
    return out


def composto_senza(x, i):
    return float(np.prod(np.delete(1 + x, i)) - 1)


def prova() -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.src import prove, vault
    t0, cm = time.time(), c189.commit()
    RIS.mkdir(parents=True, exist_ok=True)
    cg = json.loads((RIS / "cancello0.json").read_text())
    if any(v["ferma"] for v in cg["esito_cancello"].values()):
        print("Cancello 0 fermo: nessun calcolo dei rendimenti.")
        return 2
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    lg = ps["lunedi"][righe]
    anni_tot = len(righe) * 7 / 365.25
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    W, A, B, NV = liste(ctx)
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    par_comune = {"finestra": FINESTRA, "min_validi": MIN_VALIDI, "quinti": "entrata 20%, uscita sotto 40% (come F5)", "pesi": "inverso volatilita 30 giorni, lato 100%", "m": 1.0,
                  "esposizione": "200%", "spese": "a limite (0,02%) poi a mercato (0,05%)", "periodo": f"{sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni)", "universo": 100}
    par = {"riferimento": par_comune | {"segnale": "-S7"},
           "A": par_comune | {"segnale": "A: giorni nel quinto piu' alto - giorni nel quinto piu' basso, su giorni validi; short il 20% piu' alto"},
           "B": par_comune | {"segnale": "B: mediana del funding giornaliero a 30 giorni; short la mediana piu' alta"}}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"]).loc[lg]
    serie_m, soli = ast.mazzo(None)
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}
    g1 = serie_m.get("57 G1")
    sett, dett, ris = {}, {}, {}
    for nome in ("riferimento", "A", "B"):
        tv = time.time()
        try:
            d = b.conta(dict(ctx, W5=W[nome]), 1.0)
            d = d.loc[(d.index >= lg[0]) & (d.index <= lg[-1])].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            v = x.to_numpy()
            sd = v.std(ddof=1)
            eq = np.cumprod(1 + v)
            i_max = int(np.argmax(v))
            comp = ast.per_anno_composto(x)
            bb = np.polyfit(btc.to_numpy(), v, 1)
            n = te.numeri_settimana(x)
            m = {"settimane": int(len(v)), "rendimento_composto": float(eq[-1] - 1), "annuo_composto": float(eq[-1] ** (1 / anni_tot) - 1),
                 "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()), "sharpe_52": float(v.mean() / sd * math.sqrt(52)),
                 "per_anno_composto": comp, "anni_positivi": f"{sum(q > 0 for q in comp.values())}/{len(comp)}",
                 "spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "lordo_annuo": float(d["lordo"].mean() * 52),
                 "giro_medio": float(d["giro"].mean()), "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()), "monete_medie": float(d["monete"].mean()),
                 "spese_per_anno": {int(a): float(q * 52) for a, q in d["spese"].groupby(anno).mean().items()},
                 "funding_per_anno": {int(a): float(q * 52) for a, q in d["funding"].groupby(anno).mean().items()},
                 "composto_senza_settimana_migliore": composto_senza(v, i_max), "settimana_migliore": sc.data(int(lg[i_max])),
                 "composto_senza_2021": float(np.prod(1 + v[anno != 2021]) - 1), "beta_btc": float(bb[0]), "extra_btc_annuo": float(bb[1] * 52),
                 "ordini": d.attrs.get("ordini")}
            sett[nome], dett[nome], ris[nome] = x, d, m
            d.to_csv(RIS / f"conto_{nome}.csv.gz")
            print(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}", flush=True)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, nome, par[nome], scala, 0, {"errore": repr(e)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e!r}", flush=True)
            raise
    rif = sett["riferimento"]
    for nome in ("A", "B"):
        y, z = sett[nome].to_numpy(), rif.to_numpy()
        bb = np.polyfit(z, y, 1)
        res = y - (bb[0] * z + bb[1])
        m = ris[nome]
        m |= {"corr_F5": float(np.corrcoef(y, z)[0, 1]), "sharpe_dopo_F5": float(bb[1] / res.std(ddof=2) * math.sqrt(52)),
              "t_intercetta_F5": float(bb[1] / (res.std(ddof=2) / math.sqrt(len(y)))), "beta_su_F5": float(bb[0]),
              "t_robusto_differenza_con_F5": nw_t(y - z), "media_differenza_settimanale": float((y - z).mean())}
        if g1 is not None:
            gg = g1[(g1.index >= lg[0]) & (g1.index <= lg[-1])]
            j = sett[nome].index.intersection(gg.index)
            m["corr_G1"] = float(np.corrcoef(sett[nome].loc[j].to_numpy(), gg.loc[j].to_numpy())[0, 1])
            m["corr_G1_settimane"] = int(len(j))
    for nome in ("A", "B"):
        sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
    sett["riferimento"].rename("netto").to_csv(RIS / "settimane_riferimento.csv.gz")
    nuove = {f"197 {k}": sett[k] for k in ("A", "B")}
    mis = {f"197 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["annuo_composto"], "per_anno": ris[k]["per_anno_composto"]} for k in ("A", "B")}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=c189.conv))
    esiti = {}
    for nome in ("A", "B"):
        m = ris[nome]
        iv = ex["candidate"][f"197 {nome}"]["in_vigore"]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"197 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"197 {nome}"]["gruppo"]
        regge_migliore = m["composto_senza_settimana_migliore"] > 0
        corr_ok = abs(m["corr_F5"]) < 0.3
        dopo_ok = m["t_intercetta_F5"] >= 2.0
        prom = bool(iv["esito"] == "PROMETTENTE" and (corr_ok or dopo_ok) and regge_migliore)
        m["promettente"] = prom
        m["condizioni"] = {"esame_in_vigore_promettente": iv["esito"] == "PROMETTENTE", "corr_F5_sotto_0_3": bool(corr_ok), "sharpe_regge_dopo_F5_t_da_2": bool(dopo_ok),
                           "regge_senza_settimana_migliore": bool(regge_migliore)}
        esiti[nome] = "promettente" if prom else "non promettente"
    for nome in ("riferimento", "A", "B"):
        m = ris[nome]
        mr = {k: m[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio",
                                "composto_senza_settimana_migliore", "composto_senza_2021")} | {"per_anno_composto": m["per_anno_composto"]}
        if nome != "riferimento":
            mr |= {k: m[k] for k in ("corr_F5", "corr_G1", "sharpe_dopo_F5", "t_intercetta_F5", "t_robusto_differenza_con_F5", "beta_btc")} | \
                  {"esame": {k: m["esame"][k] for k in ("esito", "probabilita", "t")}}
        prove.registra(ID, nome, par[nome], scala, m["settimane"], mr, "riferimento" if nome == "riferimento" else m["esame"]["esito"] + "; " + esiti[nome],
                       note="regole d374ad7; cancello 0 passato; costi del motore ufficiale; codice non committato", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello": {k: cg[k] for k in ("lunedi", "primo_lunedi", "ultimo_lunedi")}, "misure": ris, "esiti": esiti},
                                                   indent=1, default=c189.conv))
    for nome in ("A", "B"):
        m = ris[nome]
        e = m["esame"]
        print(f"{nome} {esiti[nome]} comp {m['rendimento_composto']:+.3f} (rif {ris['riferimento']['rendimento_composto']:+.3f}) sharpe {m['sharpe_52']:.2f} disc {m['discesa_max']:.3f} "
              f"t {e['t']:.2f} p {e['probabilita']:.2f} {e['esito']} corrF5 {m['corr_F5']:+.2f} dopoF5 {m['sharpe_dopo_F5']:.2f} senza-migliore {m['composto_senza_settimana_migliore']:+.3f}")
    print(f"[fatto] {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "cancello"
    if modo == "cancello":
        cancello()
        sys.exit(0)
    sys.exit(prova())
