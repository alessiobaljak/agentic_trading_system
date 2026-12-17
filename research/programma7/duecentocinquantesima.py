"""Prova 250 (TK): il valore da teoria del prospetto, a settimana come F5. Regole in `DUECENTOCINQUANTESIMA.md` (commit e913c2a).
Solo periodo di sviluppo (dal 4 gennaio 2021 al 29 dicembre 2024). Motori di 231, 239, 241 importati senza cambiarli.

Uso (dalla radice del repo):
  python3 -m research.programma7.duecentocinquantesima cancello   # fase 1: cancello 0, prima di ogni rendimento
  python3 -m research.programma7.duecentocinquantesima calcolo    # fase 2: rendimenti (solo per le varianti che il cancello lascia passare)
"""
from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, terza as te
from research.programma7 import duecentotrentunesima as m
from research.programma7 import duecentoquarantunesima as q41
from research.programma7.centottantatreesima import nw_t
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import PRIMO, riferimento_g1
from research.programma7 import duecentotrentaduesima as m2
from research.programma7 import prima as g1
from research.src import prove, vault

ULTIMO = m.ULTIMO_LUN
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentocinquantesima"
ID, SEME, GIRI = "duecentocinquantesima", 250, 100
VARIANTI = {"A": {"g_pos": 0.61, "g_neg": 0.69}, "B": {"g_pos": 1.0, "g_neg": 1.0}}
FINESTRA, MIN_VALIDI, MIN_LATO = 30, 25, 20


def reg(idv, par, n, mis, esito, note=""):
    return prove.registra(ID, idv, par, "settimana", n, mis, esito, note=note, seme=SEME)


# ----------------------------------------------------------------------------- segnale
def peso_prob(p, g):
    p = np.asarray(p, float)
    return p ** g / (p ** g + (1 - p) ** g) ** (1.0 / g)


def valore_tk(x: np.ndarray, g_pos: float, g_neg: float) -> float:
    n = len(x)
    pos = np.sort(x[x > 0])[::-1]
    neg = np.sort(x[x < 0])
    tot = 0.0
    if len(pos):
        j = np.arange(0, len(pos) + 1) / n
        pi = np.diff(peso_prob(j, g_pos))
        tot += float((pi * pos ** 0.88).sum())
    if len(neg):
        j = np.arange(0, len(neg) + 1) / n
        pi = np.diff(peso_prob(j, g_neg))
        tot += float((pi * (-2.25) * (-neg) ** 0.88).sum())
    return tot


def segnali(pan, ps, lun):
    """Per ogni lunedi' e moneta: TK A, TK B e le grandezze del cancello (rend30, MAX, asimmetria, volatilita', ln volume)."""
    C, QV = pan["close"], pan["quote_volume"]
    t0 = int(pan["t0"])
    with np.errstate(all="ignore"):
        rr = np.vstack([np.full((1, C.shape[1]), np.nan), C[1:] / C[:-1] - 1])
    nk, nc = len(lun), C.shape[1]
    TK = {v: np.full((nk, nc), np.nan) for v in VARIANTI}
    ex = {k: np.full((nk, nc), np.nan) for k in ("r30", "max", "asim", "vol", "lnvol")}
    for k, d in enumerate(lun):
        i = int(d) - t0
        r = rr[i - FINESTRA:i]                       # giorni i-30 ... i-1
        vol = np.nanmean(QV[i - FINESTRA:i], axis=0)
        U = ps["U"][k]
        cols = np.flatnonzero(U)
        w = np.where(U & np.isfinite(vol) & (vol > 0), vol, 0.0)
        ok = np.isfinite(r) & (w[None, :] > 0)
        den = (np.where(ok, w[None, :], 0.0)).sum(axis=1)
        num = (np.where(ok, w[None, :] * r, 0.0)).sum(axis=1)
        with np.errstate(all="ignore"):
            mk = np.where(den > 0, num / den, np.nan)
        for c in cols:
            rc = r[:, c]
            xc = (rc - mk)
            xc = xc[np.isfinite(xc)]
            if len(xc) < MIN_VALIDI:
                continue
            for v, par in VARIANTI.items():
                TK[v][k, c] = valore_tk(xc, par["g_pos"], par["g_neg"])
            rv = rc[np.isfinite(rc)]
            ex["r30"][k, c] = C[i - 1, c] / C[i - 31, c] - 1 if np.isfinite(C[i - 1, c]) and np.isfinite(C[i - 31, c]) else np.nan
            ex["max"][k, c] = rv.max()
            sd = rv.std()
            ex["vol"][k, c] = sd
            ex["asim"][k, c] = float(((rv - rv.mean()) ** 3).mean() / sd ** 3) if sd > 0 else np.nan
            ex["lnvol"][k, c] = np.log(vol[c]) if np.isfinite(vol[c]) and vol[c] > 0 else np.nan
    return TK, ex


def costruisci():
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    pan_, ps_, ctx_, d = q41.costruisci()               # contesto settimanale e giornaliero di 241 (stessi lunedi')
    cw = d["sett"]
    assert int(cw["dec"][0]) == PRIMO and int(cw["dec"][-1]) == ULTIMO
    k0 = int(np.searchsorted(ps["lunedi"], PRIMO))
    lun = ps["lunedi"][k0:]
    ps_cut = {"U": ps["U"][k0:]}
    TK, ex = segnali(pan, ps_cut, lun)
    ctx = {}
    for v in VARIANTI:
        x = -TK[v]                                     # ct = -TK: piu' alto = piu' voglia di comprare
        ctx[v] = {**cw, "x": x, "Ur": cw["U"] & np.isfinite(x), "cadenza": "lunedi"}
    return pan, ps, ctx, d, ex


# ----------------------------------------------------------------------------- fase 1
def fase1() -> int:
    RIS.mkdir(exist_ok=True)
    pan, ps, ctx, d, ex = costruisci()
    cg, cw = d["giorno"], d["sett"]
    Wg = m.pesi(-d["fb7_g"], cg["U"], cg["sig"])
    Wf = m.pesi(-d["fb7_s"], cw["U"], cw["sig"])
    p_g = np.searchsorted(cg["dec"], cw["dec"])
    fbg_lun = d["fb7_g"][p_g]
    out = {}
    for v, c in ctx.items():
        W = m.pesi(c["x"], c["Ur"], c["sig"])
        att = np.abs(W).sum(axis=1) > 0
        sal = (~att)
        o = {"settimane": int(len(W)), "settimane_con_posizioni": int(att.sum()),
             "settimane_saltate_meno_di_20": [sc_ for sc_ in (sc_date(c["dec"][k]) for k in np.flatnonzero(c["Ur"].sum(axis=1) < MIN_LATO))],
             "settimane_senza_posizioni": int(sal.sum()),
             "monete_con_segnale_mediana": float(np.median(c["Ur"].sum(axis=1))),
             "monete_per_lato_medie": {"long": float((W[att] > 0).sum(1).mean()), "short": float((W[att] < 0).sum(1).mean())}}
        refs = {"G1": Wg[p_g], "F5": Wf}
        for n_, Wr in refs.items():
            o[f"quota_stesso_lato_{n_}"] = m.quota_lato(W[att], Wr[att])
        o["corr_rango_x_punteggio_F5"] = m.corr_rango(c["x"], -d["fb7_s"], c["Ur"])
        o["corr_rango_x_punteggio_G1"] = m.corr_rango(c["x"], -fbg_lun, c["Ur"])
        o["corr_rango_x_rend30"] = m.corr_rango(c["x"], ex["r30"], c["Ur"])
        o["corr_rango_x_meno_MAX_prova66"] = m.corr_rango(c["x"], -ex["max"], c["Ur"])
        o["corr_rango_x_meno_asimmetria"] = m.corr_rango(c["x"], -ex["asim"], c["Ur"])
        o["corr_rango_x_meno_volatilita30"] = m.corr_rango(c["x"], -ex["vol"], c["Ur"])
        o["corr_rango_x_ln_volume30"] = m.corr_rango(c["x"], ex["lnvol"], c["Ur"])
        stop = []
        q = [o[f"quota_stesso_lato_{n_}"][l] for n_ in ("G1", "F5") for l in ("long", "short")]
        if max(q) > 0.35:
            stop.append("quota stesso lato sopra 35%")
        for n_ in ("F5", "G1"):
            if abs(o[f"corr_rango_x_punteggio_{n_}"]) > 0.30:
                stop.append(f"correlazione per rango con il punteggio di {n_} sopra 0,30 in valore assoluto")
            if o[f"corr_rango_x_punteggio_{n_}"] < -0.30:
                o[f"nota_{n_}"] = f"è il contrario di {n_}"
        nomi = {"corr_rango_x_rend30": "è il rendimento a 30 giorni", "corr_rango_x_meno_MAX_prova66": "è la 66 (MAX)",
                "corr_rango_x_meno_asimmetria": "è l'asimmetria", "corr_rango_x_meno_volatilita30": "è la volatilità",
                "corr_rango_x_ln_volume30": "è la dimensione (volume)"}
        for k_, t_ in nomi.items():
            if abs(o[k_]) > 0.70:
                stop.append(f"{t_}: correlazione {o[k_]:.2f} sopra 0,70")
        o["si_ferma"], o["motivi"] = bool(stop), stop
        out[v] = o
    out["corr_rango_A_B"] = m.corr_rango(ctx["A"]["x"], ctx["B"]["x"], ctx["A"]["Ur"] & ctx["B"]["Ur"])
    for v in VARIANTI:
        o = out[v]
        reg(f"{v}_cancello0", VARIANTI[v], o["settimane"], {k: x for k, x in o.items() if k not in ("motivi", "settimane_saltate_meno_di_20")},
            "FERMATA" if o["si_ferma"] else "passato", "; ".join(o["motivi"]))
        if o["si_ferma"]:
            reg(v, VARIANTI[v], 0, {}, "non_calcolata", "fermata dal cancello 0")
        print(v, "quota G1", {k: round(x, 3) for k, x in o["quota_stesso_lato_G1"].items()}, "F5", {k: round(x, 3) for k, x in o["quota_stesso_lato_F5"].items()},
              f"corrF5 {o['corr_rango_x_punteggio_F5']:.2f} corrG1 {o['corr_rango_x_punteggio_G1']:.2f} r30 {o['corr_rango_x_rend30']:.2f} MAX {o['corr_rango_x_meno_MAX_prova66']:.2f} "
              f"asim {o['corr_rango_x_meno_asimmetria']:.2f} vol {o['corr_rango_x_meno_volatilita30']:.2f} lnV {o['corr_rango_x_ln_volume30']:.2f}", "STOP" if o["si_ferma"] else "ok", o["motivi"])
    print("corr A-B", round(out["corr_rango_A_B"], 3), "monete per lato", {v: out[v]["monete_per_lato_medie"] for v in VARIANTI}, "saltate", {v: len(out[v]["settimane_saltate_meno_di_20"]) for v in VARIANTI})
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    return 0


def sc_date(d):
    return str(pd.Timestamp(int(d) * 86400, unit="s").date())


# ----------------------------------------------------------------------------- fase 2
def quote_fisse(f5: pd.Series, s: pd.Series, q: float) -> pd.Series:
    return (1 - q) * f5 + q * s


def fase2() -> int:
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    canc = json.loads((RIS / "cancello0.json").read_text())
    pan, ps, ctx, d, ex = costruisci()
    sim = pan["simboli"]
    btc = pd.Series(ps["R"][ps["lunedi"] >= PRIMO][:, sim.index("BTCUSDT")], index=ps["lunedi"][ps["lunedi"] >= PRIMO])
    cg, cw = d["giorno"], d["sett"]
    dg1, sg1 = m.esegui_conto(cg, m.pesi(-d["fb7_g"], cg["U"], cg["sig"]), "giorno")
    Wf5 = m.pesi(-d["fb7_s"], cw["U"], cw["sig"])
    df5, sf5 = m.esegui_conto(cw, Wf5, "lunedi")
    ctl = m.controllo_veloce_spese(cw, Wf5)
    reg("controllo_spese_veloci", {}, len(Wf5), {"differenza_max": ctl}, "passato" if ctl < 1e-9 else "ATTENZIONE")
    for s_, n_ in ((sf5, "F5"), (sg1, "G1")):
        vault.controlla_serie(s_, "settimane")
        s_.to_csv(RIS / f"settimane_{n_}.csv.gz")
    f5file = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)["netto"]
    f5file = f5file[(f5file.index >= PRIMO) & (f5file.index <= ULTIMO)]
    diffp = (sf5["netto"].reindex(f5file.index) - f5file)
    parita = {"settimane": int(len(f5file)), "scarto_assoluto_max": float(diffp.abs().max()), "scarto_assoluto_medio": float(diffp.abs().mean()),
              "sharpe_motore": m.sh(sf5["netto"]), "sharpe_file": m.sh(f5file)}
    reg("parita_F5", {}, len(f5file), parita, "passato" if parita["scarto_assoluto_max"] < 1e-6 else "SCARTO")
    print("parita F5", {k: round(x, 6) for k, x in parita.items()})
    btcs = btc.reindex(sf5.index)
    qd = quota(pan, pd.Index(sf5.index.to_numpy()), False)
    f5 = sf5["netto"]
    rif = riferimento_g1(f5, qd)                       # F5 80% + Bitcoin 20% ribilanciato ogni lunedi'
    mb = {"F5": m.misure(sf5, btcs), "G1": m.misure(sg1, btcs), "rif_F5_20BTC_sharpe": m.sh(rif), "rif_F5_20BTC_discesa": m.disc(rif), "parita": parita}
    res, ser = {}, {}
    anni = pd.to_datetime(f5.index.to_numpy() * 86400, unit="s").year

    def prima_5(W, cx):
        a = np.abs(W).mean(axis=0)
        top = np.argsort(a)[::-1][:5]
        W2 = W.copy()
        W2[:, top] = 0.0
        _, s2 = m.esegui_conto(cx, W2, "lunedi")
        return [sim[j] for j in top], float(np.prod(1 + s2["netto"]) - 1), m.sh(s2["netto"])

    for v, c in ctx.items():
        if canc[v]["si_ferma"]:
            continue
        try:
            W = m.pesi(c["x"], c["Ur"], c["sig"])
            dd, s = m.esegui_conto(c, W, "lunedi")
            vault.controlla_serie(s, "settimane")
            s.to_csv(RIS / f"settimane_{v}.csv.gz")
            ser[v] = s
            x = s["netto"]
            mi = m.misure(s, btcs)
            mi["volatilita_annua"] = float(x.std() * np.sqrt(52))
            mi["spese_annue"], mi["funding_annuo"] = float(s["spese"].mean() * 52), float(s["funding"].mean() * 52)
            mi["corr_F5"] = float(np.corrcoef(x, f5)[0, 1])
            mi["corr_G1"] = float(np.corrcoef(x, sg1["netto"].reindex(s.index).fillna(0))[0, 1])
            mi["sharpe_F5"], mi["discesa_F5"], mi["composto_annuo_F5"] = m.sh(f5), m.disc(f5), float(np.prod(1 + f5) ** (52 / len(f5)) - 1)
            mi["per_anno_composto_F5"] = ast.per_anno_composto(f5)
            diff = (x - f5).to_numpy()
            mi["diff_F5_media_sett"], mi["diff_F5_t_NW"] = float(diff.mean()), nw_t(diff)
            senza = np.delete(diff, int(np.argmax(diff)))
            mi["diff_F5_media_senza_migliore"] = float(senza.mean())
            lg, sh_ = s["long"].sum(), s["short"].sum()
            mi["quota_guadagno_long"] = float(lg / (lg + sh_)) if (lg + sh_) != 0 else None
            mi["monete_long"], mi["monete_short"] = float((W > 0).sum(1).mean()), float((W < 0).sum(1).mean())
            mi["senza_5_monete_piu_pesanti"] = dict(zip(("monete", "composto", "sharpe"), prima_5(W, c)))
            # compagne
            comp_ = {}
            for qq in (0.10, 0.20, 0.30):
                mx = quote_fisse(f5, x, qq)
                comp_[str(qq)] = {"sharpe": m.sh(mx), "discesa": m.disc(mx),
                                  "batte_F5": bool(m.sh(mx) > m.sh(f5) and m.disc(mx) >= m.disc(f5) - 0.05),
                                  "batte_rif_btc": bool(m.sh(mx) > m.sh(rif) and m.disc(mx) >= m.disc(rif) - 0.05)}
                comp_[str(qq)]["passa"] = comp_[str(qq)]["batte_F5"] and comp_[str(qq)]["batte_rif_btc"]
            comp_["passa_tutte_e_tre"] = bool(all(comp_[k]["passa"] for k in ("0.1", "0.2", "0.3")))
            mi["compagne"] = comp_
            # verso inverso: solo descrittivo
            _, sd = m.esegui_conto(c, m.pesi(-c["x"], c["Ur"], c["sig"]), "lunedi")
            mi["opposto_sharpe"], mi["opposto_annuo"] = m.sh(sd["netto"]), float(sd["netto"].mean() * 52)
            mi["opposto_per_anno"] = ast.per_anno_composto(sd["netto"])
            res[v] = mi
            reg(v, VARIANTI[v], len(s), {k: mi[k] for k in ("sharpe", "annuo", "discesa_max", "composto_annuo", "corr_F5", "corr_G1", "opposto_sharpe")}, "calcolata")
            print(v, f"Sharpe {mi['sharpe']:.2f} (F5 {mi['sharpe_F5']:.2f}) annuo {100*mi['annuo']:+.1f}% disc {100*mi['discesa_max']:.1f}% (F5 {100*mi['discesa_F5']:.1f}%) anni "
                  f"{ {a: round(x_, 2) for a, x_ in mi['per_anno_composto'].items()} } corrF5 {mi['corr_F5']:.2f} corrG1 {mi['corr_G1']:.2f} opposto {mi['opposto_sharpe']:.2f} "
                  f"diff t {mi['diff_F5_t_NW']:.2f} compagne {comp_['passa_tutte_e_tre']}")
        except Exception as e:  # noqa: BLE001
            reg(v, VARIANTI[v], 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
            raise
    for v, c in ctx.items():
        if v not in res:
            continue
        E = c["Ur"] & np.isfinite(c["sig"]) & (c["sig"] > 0)
        sr = []
        for i in range(GIRI):
            rng = np.random.default_rng(SEME + i)
            xm = m2.mescola(c["x"], E, rng)
            Um = E & np.isfinite(xm)
            _, si = m.esegui_conto(c, m.pesi(xm, Um, c["sig"]), "lunedi")
            sr.append(m.sh(si["netto"]))
        res[v]["caso"] = {"p95": float(np.percentile(sr, 95)), "mediana": float(np.median(sr)), "percentile_della_variante": float((np.array(sr) < res[v]["sharpe"]).mean() * 100)}
        reg(f"{v}_a_caso", {"giri": GIRI, "semi": f"{SEME}+i"}, GIRI, res[v]["caso"], "controllo")
        print(v, "a caso", {k: round(x_, 2) for k, x_ in res[v]["caso"].items()})
    if ser:
        sm, soli = ast.mazzo(None)
        sm = {k: x_[x_.index <= ULTIMO] for k, x_ in sm.items()}
        nuove = {f"250 {v}": ser[v]["netto"] for v in ser} | {"250 F5": f5}
        ex_ = ast.esame(nuove, {k: None for k in nuove}, base=(sm, soli))
        e5 = ex_["candidate"]["250 F5"]["in_vigore"]
        mb["esame_F5"] = {k: e5[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        for v in ser:
            e = ex_["candidate"][f"250 {v}"]
            mi = res[v]
            mi["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
            mi["esame"]["gruppo"] = e["gruppo"]
            mi["esame_regola_di_prima_non_ufficiale"] = e.get("non_ufficiali", {}).get("regola_fino_al_27_novembre")
            anni_ok = all(x_ > 0 for x_ in mi["per_anno_composto"].values())
            comp_ok = mi["compagne"]["passa_tutte_e_tre"]
            p = {"1_cancello0": not canc[v]["si_ferma"],
                 "2_esame_in_vigore_o_compagne": bool(mi["esame"]["esito"] == "PROMETTENTE" or ((not anni_ok) and comp_ok)),
                 "3_compagne_tutte_e_tre": bool(comp_ok),
                 "4_sopra_p95_caso": bool(mi["sharpe"] > mi["caso"]["p95"]),
                 "5_sharpe_0.10_sopra_F5_oppure_corr_sotto_0.5_e_compagne": bool(mi["sharpe"] >= mi["sharpe_F5"] + 0.10 or (mi["corr_F5"] < 0.5 and comp_ok)),
                 "6_diff_F5_positiva_senza_settimana_migliore": bool(mi["diff_F5_media_senza_migliore"] > 0),
                 "7_verso_inverso_non_migliore": bool(mi["opposto_sharpe"] <= mi["sharpe"])}
            mi["punti"] = p
            mi["promettente"] = bool(all(p.values()))
            reg(f"{v}_esame", {}, 0, {"esame": mi["esame"], "punti": p}, "promettente" if mi["promettente"] else "non_promettente")
            print(v, "esame", mi["esame"]["esito"], f"p {mi['esame']['probabilita']:.2f} t {mi['esame']['t']:.2f}", {k[0]: int(x_) for k, x_ in p.items()}, "PROMETTENTE" if mi["promettente"] else "non promettente")
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "riferimenti": mb, "varianti": res, "controllo_spese": ctl}, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        fn = {"cancello": fase1, "calcolo": fase2}[sys.argv[1]]
        raise SystemExit(fn())
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        reg("errore", {"fase": sys.argv[1:]}, 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
        raise
