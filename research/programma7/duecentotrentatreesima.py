"""Prova 233 (GF): il funding di Gate a parita' di funding di Binance (rango di g dentro 5 fasce di b). Regole in `DUECENTOTRENTATREESIMA.md`
(commit c238d2f). Cancello 0 sulle liste del giorno (senza banda); se si ferma, finisce qui.

Uso: python3 -m research.programma7.duecentotrentatreesima
"""
from __future__ import annotations

import json
import traceback
from pathlib import Path

import numpy as np

from research.programma7 import duecentotrentunesima as m
from research.programma7 import duecentotrentaduesima as m2
from research.src import prove

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentotrentatreesima"
ID, SEME = "duecentotrentatreesima", 233


def reg(idv, par, n, mis, esito, note=""):
    return prove.registra(ID, idv, par, "settimana/giorno", n, mis, esito, note=note, seme=SEME)


def liste_fasce(g, b, Ur, sig, simboli):
    """(W senza banda, punteggio = rango percentile di g dentro la fascia) per ogni giorno."""
    ordine = np.argsort(np.array(simboli))                 # ordine alfabetico per le parita'
    W, S = np.zeros(g.shape), np.full(g.shape, np.nan)
    for k in range(g.shape[0]):
        ok = Ur[k] & np.isfinite(g[k]) & np.isfinite(b[k]) & np.isfinite(sig[k]) & (sig[k] > 0)
        j = np.array([i for i in ordine if ok[i]])
        if len(j) < 20:
            continue
        jb = j[np.argsort(b[k, j], kind="stable")]
        n = len(jb)
        fascia = (5 * np.arange(n)) // n
        for f in range(5):
            jf = jb[fascia == f]
            if len(jf) == 0:
                continue
            jg = jf[np.argsort(g[k, jf], kind="stable")]
            S[k, jg] = (np.arange(len(jg)) + 0.5) / len(jg)
            if len(jf) >= 5:
                q = max(1, len(jf) // 5)
                for lista, segno in ((jg[-q:], 1.0), (jg[:q], -1.0)):
                    inv = 1 / sig[k, lista]
                    W[k, lista] = segno * inv / inv.sum()
    return W, S


def pesi_fasce(g, b, Ur, sig, simboli):
    """Banda per fascia (opzione 1 di 0d7da4a): entra nel quinto alto/basso della fascia, resta nel 40% alto/basso; ogni lato 100% (inverso volatilita')."""
    ordine = np.argsort(np.array(simboli))
    W = np.zeros(g.shape)
    lunghi, corti = set(), set()
    for k in range(g.shape[0]):
        ok = Ur[k] & np.isfinite(g[k]) & np.isfinite(b[k]) & np.isfinite(sig[k]) & (sig[k] > 0)
        j = np.array([i for i in ordine if ok[i]])
        if len(j) < 20:
            lunghi, corti = set(), set()
            continue
        jb = j[np.argsort(b[k, j], kind="stable")]
        fascia = (5 * np.arange(len(jb))) // len(jb)
        ent_l, ent_c, ris_l, ris_c = set(), set(), set(), set()
        for f in range(5):
            jf = jb[fascia == f]
            if len(jf) < 5:
                continue
            jg = jf[np.argsort(g[k, jf], kind="stable")]
            p = (np.arange(len(jg)) + 0.5) / len(jg)
            q = max(1, len(jf) // 5)
            ent_l |= set(jg[-q:].tolist()); ent_c |= set(jg[:q].tolist())
            ris_l |= set(jg[p > 0.6].tolist()); ris_c |= set(jg[p < 0.4].tolist())
        lunghi = {x for x in lunghi if x in ris_l} | ent_l
        corti = {x for x in corti if x in ris_c} | ent_c
        for lato, segno in ((sorted(lunghi), 1.0), (sorted(corti), -1.0)):
            if lato:
                inv = 1 / sig[k, lato]
                W[k, lato] = segno * inv / inv.sum()
    return W


def main() -> int:
    RIS.mkdir(exist_ok=True)
    P = m.prepara(lambda x: None)
    pan, ps, GF = P["pan"], P["ps"], P["GF"]
    ctx, d = m.contesti(P)
    cg, cw = d["giorno"], d["sett"]
    Wg = m.pesi(-d["fb7_g"], cg["U"], cg["sig"])
    Wf = m.pesi(-d["fb7_s"], cw["U"], cw["sig"])
    p_l = np.searchsorted(cw["dec"], __import__("research.programma7.prima", fromlist=["x"]).lunedi_del_giorno(cg["dec"]))
    p_g = np.searchsorted(cg["dec"], cw["dec"])
    close = pan["close"]
    out = {}
    for v, c in ctx.items():
        N = c["N"]
        g = np.where(c["Ur"], m.somma_n(GF, c["idx"], N, True), np.nan)
        b = m.binance_n(pan, c["idx"], N)
        W, S = liste_fasce(g, b, c["Ur"], c["sig"], pan["simboli"])
        att = np.abs(W).sum(axis=1) > 0
        refs = {"G1": Wg if v == "A" else Wg[p_g], "F5": Wf[p_l] if v == "A" else Wf}
        fb7 = d["fb7_g"] if v == "A" else d["fb7_s"]
        o = {"giorni_decisione": int(len(W)), "giorni_con_liste": int(att.sum()), "monete_per_lato_medie": float((W[att] > 0).sum(1).mean())}
        for n_, Wr in refs.items():
            o[f"quota_stesso_lato_{n_}"] = m.quota_lato(W[att], Wr[att])
        idx = c["idx"]
        with np.errstate(all="ignore"):
            r7 = close[idx - 1] / close[idx - 8] - 1
            r28 = close[idx - 1] / close[idx - 29] - 1
        o["corr_rango_x_punteggio_F5"] = m.corr_rango(S, -fb7, c["Ur"])
        o["corr_rango_x_rend7"], o["corr_rango_x_rend28"] = m.corr_rango(S, r7, c["Ur"]), m.corr_rango(S, r28, c["Ur"])
        o["corr_rango_x_b"] = m.corr_rango(S, b, c["Ur"])
        q = [o[f"quota_stesso_lato_{n_}"][l] for n_ in ("G1", "F5") for l in ("long", "short")]
        stop = []
        if max(q) > 0.35: stop.append("quota stesso lato sopra 35%")
        if o["corr_rango_x_punteggio_F5"] > 0.30: stop.append("correlazione con il punteggio di F5 sopra +0,30")
        if abs(o["corr_rango_x_rend7"]) > 0.6 or abs(o["corr_rango_x_rend28"]) > 0.6: stop.append("rendimento sopra 0,6")
        o["si_ferma"], o["motivi"] = bool(stop), stop
        out[v] = o
        reg(f"{v}_cancello0", {**m.VARIANTI[v], "segnale": "rango di g dentro 5 fasce di b"}, o["giorni_decisione"], {k: x for k, x in o.items() if k != "motivi"},
            "FERMATA" if stop else "passato", "; ".join(stop))
        if stop:
            reg(v, {**m.VARIANTI[v]}, 0, {}, "non_calcolata", "fermata dal cancello 0")
        print(v, {k: round(x, 3) for k, x in o["quota_stesso_lato_G1"].items()}, {k: round(x, 3) for k, x in o["quota_stesso_lato_F5"].items()},
              f"corrF5 {o['corr_rango_x_punteggio_F5']:.2f} b {o['corr_rango_x_b']:.2f} r7 {o['corr_rango_x_rend7']:.2f}", "STOP" if stop else "ok", stop)
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return 0



def calcolo() -> int:
    import pandas as pd
    from research.programma6 import asticella as ast
    from research.programma6 import terza as te
    from research.src import vault
    P = m.prepara(lambda x: None)
    pan, ps, GF = P["pan"], P["ps"], P["GF"]
    ctx, d = m.contesti(P)
    sim = pan["simboli"]
    btc = pd.Series(ps["R"][:, sim.index("BTCUSDT")], index=ps["lunedi"])
    cg, cw = d["giorno"], d["sett"]
    dg1, sg1 = m.esegui_conto(cg, m.pesi(-d["fb7_g"], cg["U"], cg["sig"]), "giorno")
    Wf5 = m.pesi(-d["fb7_s"], cw["U"], cw["sig"])
    df5, sf5 = m.esegui_conto(cw, Wf5, "lunedi")
    ctl = m.controllo_veloce_spese(cw, Wf5)
    reg("controllo_spese_veloci", {}, len(Wf5), {"differenza_max": ctl}, "passato" if ctl < 1e-9 else "ATTENZIONE")
    vault.controlla_serie(sf5, "settimane"); sf5.to_csv(RIS / "settimane_F5.csv.gz")
    vault.controlla_serie(sg1, "settimane"); sg1.to_csv(RIS / "settimane_G1.csv.gz")
    mb = {"G1": m.misure(sg1, btc), "F5": m.misure(sf5, btc)}
    ref = m2.comp_ref(sf5["netto"], btc)
    res, ser = {}, {}
    for v, c in ctx.items():
        N = c["N"]
        c["g"] = np.where(c["Ur"], m.somma_n(GF, c["idx"], N, True), np.nan)
        c["b"] = m.binance_n(pan, c["idx"], N)
        wf = lambda g, U, segno=1.0, c=c: pesi_fasce(segno * g, c["b"], U, c["sig"], sim)  # noqa: E731
        try:
            W = wf(c["g"], c["Ur"])
            dd, s = m.esegui_conto(c, W, c["cadenza"])
            vault.controlla_serie(s, "settimane"); s.to_csv(RIS / f"settimane_{v}.csv.gz")
            ser[v] = s
            mi = m.misure(s, btc)
            base, nb = (sg1, "G1") if v == "A" else (sf5, "F5")
            mi["base"], mi["sharpe_base"] = nb, m.sh(base["netto"].reindex(s.index).dropna())
            mi["corr_G1"] = float(np.corrcoef(s["netto"], sg1["netto"].reindex(s.index).fillna(0))[0, 1])
            mi["corr_F5"] = float(np.corrcoef(s["netto"], sf5["netto"].reindex(s.index).fillna(0))[0, 1])
            mi["monete_long"], mi["monete_short"] = float((W > 0).sum(1).mean()), float((W < 0).sum(1).mean())
            tot = mi["long_annuo"] + mi["short_annuo"]
            mi["quota_guadagno_long"] = float(mi["long_annuo"] / tot) if tot else None
            mi["monete_con_segnale_mediana"] = float(np.median(c["Ur"].sum(axis=1)))
            cm = {}
            for q in (0.10, 0.20, 0.30):
                ix = s.index.intersection(sf5.index)
                mix = (1 - q) * sf5["netto"].reindex(ix) + q * s["netto"].reindex(ix)
                x_ = {"sharpe": m.sh(mix), "discesa": m.disc(mix), "sharpe_F5": m.sh(sf5["netto"].reindex(ix)), "discesa_F5": m.disc(sf5["netto"].reindex(ix)),
                      "sharpe_rif_btc": m.sh(ref.reindex(ix)), "discesa_rif_btc": m.disc(ref.reindex(ix))}
                x_["passa"] = bool(x_["sharpe"] > x_["sharpe_F5"] and x_["sharpe"] > x_["sharpe_rif_btc"] and x_["discesa"] >= x_["discesa_F5"] - 0.05
                                   and x_["discesa"] >= x_["discesa_rif_btc"] - 0.05)
                cm[str(q)] = x_
            mi["compagne"], mi["compagne_passa"] = cm, bool(all(x["passa"] for x in cm.values()))
            _, sd = m.esegui_conto(c, wf(c["g"], c["Ur"], -1.0), c["cadenza"])
            mi["diretto_sharpe"], mi["diretto_annuo"] = m.sh(sd["netto"]), float(sd["netto"].mean() * 52)
            contr = (W * (c["R"] - c["F"])).sum(axis=0)
            top5 = np.argsort(-contr)[:5]
            U5 = c["Ur"].copy(); U5[:, top5] = False
            _, s5 = m.esegui_conto(c, wf(c["g"], U5), c["cadenza"])
            mi["senza_5_monete"] = {"monete": [sim[j] for j in top5], "sharpe": m.sh(s5["netto"]), "annuo": float(s5["netto"].mean() * 52)}
            res[v] = mi
            reg(v, {**m.VARIANTI[v], "segnale": "rango di g dentro 5 fasce di b, banda per fascia"}, len(s),
                {k: mi[k] for k in ("sharpe", "annuo", "discesa_max", "composto_annuo", "corr_F5", "corr_G1")}, "calcolata")
            print(v, f"Sharpe {mi['sharpe']:.2f} annuo {100*mi['annuo']:+.1f}% disc {100*mi['discesa_max']:.1f}% {nb} {mi['sharpe_base']:.2f} anni "
                  f"{ {a: round(x,2) for a,x in mi['per_anno'].items()} } corrF5 {mi['corr_F5']:.2f} corrG1 {mi['corr_G1']:.2f} diretto {mi['diretto_sharpe']:.2f} "
                  f"senza5 {mi['senza_5_monete']['sharpe']:.2f} compagne {mi['compagne_passa']}")
        except Exception as e:  # noqa: BLE001
            reg(v, {**m.VARIANTI[v]}, 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
            raise
    for v, c in ctx.items():
        E = c["Ur"] & np.isfinite(c["sig"]) & (c["sig"] > 0)
        sr = []
        for i in range(m.GIRI):
            rng = np.random.default_rng(SEME + i)
            _, si = m.esegui_conto(c, pesi_fasce(m2.mescola(c["g"], E, rng), c["b"], c["Ur"], c["sig"], sim), c["cadenza"])
            sr.append(m.sh(si["netto"]))
        res[v]["caso"] = {"p95": float(np.percentile(sr, 95)), "mediana": float(np.median(sr)),
                          "percentile_della_variante": float((np.array(sr) < res[v]["sharpe"]).mean() * 100)}
        reg(f"{v}_a_caso", {"giri": m.GIRI, "semi": f"{SEME}+i"}, m.GIRI, res[v]["caso"], "controllo")
        print(v, "a caso", {k: round(x, 2) for k, x in res[v]["caso"].items()})
    sm, soli = ast.mazzo(None)
    sm = {k: x[x.index <= m.ULTIMO_LUN] for k, x in sm.items()}
    nuove = {f"233 {v}": ser[v]["netto"] for v in ser}
    ex = ast.esame(nuove, {k: None for k in nuove}, base=(sm, soli))
    for v in ser:
        e = ex["candidate"][f"233 {v}"]
        mi = res[v]
        mi["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        mi["esame"]["gruppo"] = e["gruppo"]
        anni_ok = all(x > 0 for x in mi["per_anno"].values())
        mi["punti"] = {"1_esame_o_compagne": bool(mi["esame"]["esito"] == "PROMETTENTE" or (not anni_ok and mi["compagne_passa"])),
                       "2_sharpe_0.10_sopra_base": bool(mi["sharpe"] >= mi["sharpe_base"] + 0.10),
                       "3_corr_sotto_0.5": bool((mi["corr_G1"] if v == "A" else mi["corr_F5"]) < 0.5),
                       "4_sopra_p95_caso_e_diretto_non_meglio": bool(mi["sharpe"] > mi["caso"]["p95"] and mi["diretto_sharpe"] <= mi["sharpe"]),
                       "5_compagne": mi["compagne_passa"]}
        mi["promettente"] = bool(all(mi["punti"][k] for k in list(mi["punti"])[:4]))
        reg(f"{v}_esame", {}, 0, {"esame": mi["esame"], "punti": mi["punti"]}, "promettente" if mi["promettente"] else "non_promettente")
        print(v, "esame", mi["esame"]["esito"], f"p {mi['esame']['probabilita']:.2f} t {mi['esame']['t']:.2f}", mi["punti"], "PROMETTENTE" if mi["promettente"] else "non promettente")
    (RIS / "risultati.json").write_text(json.dumps({"riferimenti": mb, "varianti": res, "controllo_spese": ctl}, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        import sys
        raise SystemExit(calcolo() if sys.argv[1:] == ["calcolo"] else main())
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        reg("errore", {}, 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
        raise
