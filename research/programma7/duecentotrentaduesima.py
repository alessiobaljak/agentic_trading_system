"""Prova 232 (GR): la parte del funding di Gate che quello di Binance non spiega (regole in `DUECENTOTRENTADUESIMA.md`, commit 423cd81).
Tutto come la 231 (`duecentotrentunesima.py`, importato) tranne il segnale: residuo di g su b con la retta fra le monete, giorno per giorno.

Uso: python3 -m research.programma7.duecentotrentaduesima
"""
from __future__ import annotations

import json
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import seconda as sc
from research.programma6 import terza as te
from research.programma7 import duecentotrentunesima as m
from research.programma7 import prima as g1
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentotrentaduesima"
ID = "duecentotrentaduesima"
SEME = 232


def reg(idv, par, n, mis, esito, note=""):
    return prove.registra(ID, idv, par, "settimana/giorno", n, mis, esito, note=note, seme=SEME)


def residuo(g: np.ndarray, b: np.ndarray, Ur: np.ndarray) -> tuple:
    """e = g - (alfa + beta b), retta OLS fra le monete di quel giorno; (e arrotondato, corr per rango e-b media)."""
    e = np.full(g.shape, np.nan)
    for k in range(g.shape[0]):
        ok = Ur[k] & np.isfinite(g[k]) & np.isfinite(b[k])
        if ok.sum() < 3 or b[k, ok].std() == 0:
            continue
        beta, alfa = np.polyfit(b[k, ok], g[k, ok], 1)
        e[k, ok] = g[k, ok] - (alfa + beta * b[k, ok])
    return np.round(e, 12)


def mescola(x, E, rng):
    y = np.full_like(x, np.nan)
    for k in range(x.shape[0]):
        j = np.flatnonzero(E[k])
        y[k, j] = x[k, rng.permutation(j)]
    return y


def comp_ref(f5: pd.Series, btc: pd.Series) -> pd.Series:
    b, x = f5.to_numpy(float), btc.reindex(f5.index).fillna(0).to_numpy(float)
    P = m.PESO_BTC
    r = P * b + (1 - P) * x
    wq = (1 - P) * (1 + x) / (P * (1 + b) + (1 - P) * (1 + x))
    sp = np.abs(wq - (1 - P)); sp[-1] = 0.0
    return pd.Series(r - m.COSTO_MERCATO * sp, index=f5.index)


def main() -> int:
    RIS.mkdir(exist_ok=True)
    P = m.prepara(lambda x: None)
    pan, ps, GF = P["pan"], P["ps"], P["GF"]
    t0 = int(pan["t0"])
    ctx, d = m.contesti(P)
    for v, c in ctx.items():
        N = c["N"]
        g = np.where(c["Ur"], m.somma_n(GF, c["idx"], N, True), np.nan)
        b = m.binance_n(pan, c["idx"], N)
        c["g"], c["b"] = g, b
        c["x"] = residuo(g, b, c["Ur"])
        c["Ur"] = c["Ur"] & np.isfinite(c["x"])
        c["corr_e_b"] = m.corr_rango(c["x"], b, c["Ur"])
    G = m.cancello(P, ctx, d, pan)
    for v, o in G.items():
        o["corr_rango_e_b"] = ctx[v]["corr_e_b"]
    (RIS / "cancello0.json").write_text(json.dumps(G, indent=1, ensure_ascii=False), encoding="utf-8")
    for v, o in G.items():
        reg(f"{v}_cancello0", {**m.VARIANTI[v], "segnale": "residuo g su b"}, o["giorni_decisione"], {k: o[k] for k in o if k != "motivi"},
            "FERMATA" if o["si_ferma"] else "passato", "; ".join(o["motivi"]))
    for v, o in G.items():
        print(v, "quota G1", {k: round(x, 3) for k, x in o["quota_stesso_lato_G1"].items()}, "F5", {k: round(x, 3) for k, x in o["quota_stesso_lato_F5"].items()},
              f"corrF5 {o['corr_rango_x_punteggio_F5']:.2f} e-b {o['corr_rango_e_b']:.2f} r7 {o['corr_rango_x_rend7']:.2f} r28 {o['corr_rango_x_rend28']:.2f}",
              "STOP" if o["si_ferma"] else "ok", o["motivi"])
    if any(o["si_ferma"] for o in G.values()):
        for v, o in G.items():
            if o["si_ferma"]:
                reg(v, {**m.VARIANTI[v]}, 0, {}, "non_calcolata", "fermata dal cancello 0")
        # le varianti che passano proseguono
    vive = [v for v, o in G.items() if not o["si_ferma"]]
    if not vive:
        return 0

    # ------------------------------------------------------------ rendimenti
    costo = ctx["A"]["costo"]
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"])
    cg, cw = d["giorno"], d["sett"]
    Wg1 = m.pesi(-d["fb7_g"], cg["U"], cg["sig"])
    Wf5 = m.pesi(-d["fb7_s"], cw["U"], cw["sig"])
    dg1, sg1 = m.esegui_conto(cg, Wg1, "giorno")
    df5, sf5 = m.esegui_conto(cw, Wf5, "lunedi")
    mf5 = te.conto(Wf5, cw["R"], cw["F"], cw["costo"]); mf5.index = cw["dec"]
    controllo_spese = m.controllo_veloce_spese(cw, Wf5)
    reg("controllo_spese_veloci", {}, len(Wf5), {"differenza_max": controllo_spese}, "passato" if controllo_spese < 1e-9 else "ATTENZIONE")
    mb = {"G1": m.misure(sg1, btc), "F5": m.misure(sf5, btc), "F5_a_mercato": m.misure(mf5.assign(spese=mf5["spese"]), btc)}
    ref = comp_ref(sf5["netto"], btc)
    res, ser, run = {}, {}, {}
    for v in vive:
        c = ctx[v]
        try:
            W = m.pesi(c["x"], c["Ur"], c["sig"])
            dd, s = m.esegui_conto(c, W, c["cadenza"])
            vault.controlla_serie(s, "settimane")
            s.to_csv(RIS / f"settimane_{v}.csv.gz")
            ser[v], run[v] = s, (W, dd)
            mi = m.misure(s, btc)
            base = sg1 if v == "A" else sf5
            nome_base = "G1" if v == "A" else "F5"
            mi["base"] = nome_base
            mi["sharpe_base"] = m.sh(base["netto"].reindex(s.index).dropna())
            mi["corr_G1"] = float(np.corrcoef(s["netto"], sg1["netto"].reindex(s.index).fillna(0))[0, 1])
            mi["corr_F5"] = float(np.corrcoef(s["netto"], sf5["netto"].reindex(s.index).fillna(0))[0, 1])
            if v == "A":
                mi["corr_G1_giornaliera"] = float(np.corrcoef(dd["netto"], dg1["netto"])[0, 1])
            att = np.abs(W) > 0
            mi["monete_long"], mi["monete_short"] = float((W > 0).sum(1).mean()), float((W < 0).sum(1).mean())
            mi["monete_con_segnale_mediana"] = float(np.median(c["Ur"].sum(axis=1)))
            tot = mi["long_annuo"] + mi["short_annuo"]
            mi["quota_guadagno_long"] = float(mi["long_annuo"] / tot) if tot else None
            # compagne: F5 + GX con quote fisse
            cm = {}
            for q in (0.10, 0.20, 0.30):
                ix = s.index.intersection(sf5.index)
                mix = (1 - q) * sf5["netto"].reindex(ix) + q * s["netto"].reindex(ix)
                r = ref.reindex(ix)
                cm[str(q)] = {"sharpe": m.sh(mix), "discesa": m.disc(mix), "sharpe_F5": m.sh(sf5["netto"].reindex(ix)), "discesa_F5": m.disc(sf5["netto"].reindex(ix)),
                              "sharpe_rif_btc": m.sh(r), "discesa_rif_btc": m.disc(r)}
                x_ = cm[str(q)]
                x_["passa"] = bool(x_["sharpe"] > x_["sharpe_F5"] and x_["sharpe"] > x_["sharpe_rif_btc"] and x_["discesa"] >= x_["discesa_F5"] - 0.05
                                   and x_["discesa"] >= x_["discesa_rif_btc"] - 0.05)
            mi["compagne"] = cm
            mi["compagne_passa"] = bool(all(x_["passa"] for x_ in cm.values()))
            # controlli: verso diretto, senza 5 monete
            Wd = m.pesi(-c["x"], c["Ur"], c["sig"]); _, sd = m.esegui_conto(c, Wd, c["cadenza"])
            mi["diretto_sharpe"], mi["diretto_annuo"] = m.sh(sd["netto"]), float(sd["netto"].mean() * 52)
            contr = (W * (c["R"] - c["F"])).sum(axis=0)
            top5 = np.argsort(-contr)[:5]
            U5 = c["Ur"].copy(); U5[:, top5] = False
            _, s5 = m.esegui_conto(c, m.pesi(c["x"], U5, c["sig"]), c["cadenza"])
            mi["senza_5_monete"] = {"monete": [ps["simboli"][j] for j in top5], "sharpe": m.sh(s5["netto"]), "annuo": float(s5["netto"].mean() * 52),
                                    "sharpe_originale": mi["sharpe"]}
            res[v] = mi
            reg(v, {**m.VARIANTI[v], "segnale": "residuo g su b"}, len(s), {k: mi[k] for k in ("sharpe", "annuo", "discesa_max", "composto_annuo", "corr_F5", "corr_G1")}, "calcolata")
            print(v, f"Sharpe {mi['sharpe']:.2f} annuo {100*mi['annuo']:+.1f}% disc {100*mi['discesa_max']:.1f}% base {nome_base} {mi['sharpe_base']:.2f} "
                  f"anni {mi['per_anno']} corrF5 {mi['corr_F5']:.2f} corrG1 {mi['corr_G1']:.2f} diretto {mi['diretto_sharpe']:.2f} senza5 {mi['senza_5_monete']['sharpe']:.2f} compagne {mi['compagne_passa']}")
        except Exception as e:  # noqa: BLE001
            reg(v, {**m.VARIANTI[v]}, 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
            raise
    # ------------------------------------------------------------ a caso (200 giri)
    for v in vive:
        c = ctx[v]
        E = c["Ur"] & np.isfinite(c["sig"]) & (c["sig"] > 0)
        sr = []
        for i in range(m.GIRI):
            rng = np.random.default_rng(SEME + i)
            _, si = m.esegui_conto(c, m.pesi(mescola(c["x"], E, rng), c["Ur"], c["sig"]), c["cadenza"])
            sr.append(m.sh(si["netto"]))
        p95 = float(np.percentile(sr, 95))
        res[v]["caso"] = {"p95": p95, "mediana": float(np.median(sr)), "percentile_della_variante": float((np.array(sr) < res[v]["sharpe"]).mean() * 100)}
        reg(f"{v}_a_caso", {"giri": m.GIRI, "semi": f"{SEME}+i"}, m.GIRI, res[v]["caso"], "controllo")
        print(v, "a caso", res[v]["caso"])
    # ------------------------------------------------------------ esame
    sm, soli = ast.mazzo(None)
    sm = {k: x[x.index <= m.ULTIMO_LUN] for k, x in sm.items()}
    nuove = {f"232 {v}": ser[v]["netto"] for v in vive}
    ex = ast.esame(nuove, {k: None for k in nuove}, base=(sm, soli))
    for v in vive:
        e = ex["candidate"][f"232 {v}"]
        mi = res[v]
        mi["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        mi["esame"]["gruppo"] = e["gruppo"]
        anni_ok = all(x > 0 for x in mi["per_anno"].values())
        mi["punti"] = {"1_esame_o_compagne": bool(mi["esame"]["esito"] == "PROMETTENTE" or (not anni_ok and mi["compagne_passa"])),
                       "2_sharpe_0.10_sopra_base": bool(mi["sharpe"] >= mi["sharpe_base"] + 0.10),
                       "3_corr_sotto_0.5_e_cancello": bool((mi["corr_G1"] if v == "A" else mi["corr_F5"]) < 0.5 and not G[v]["si_ferma"]),
                       "4_sopra_p95_caso_e_diretto_non_meglio": bool(mi["sharpe"] > mi["caso"]["p95"] and mi["diretto_sharpe"] <= mi["sharpe"]),
                       "5_compagne": mi["compagne_passa"]}
        mi["promettente"] = bool(mi["punti"]["1_esame_o_compagne"] and mi["punti"]["2_sharpe_0.10_sopra_base"] and mi["punti"]["3_corr_sotto_0.5_e_cancello"]
                                 and mi["punti"]["4_sopra_p95_caso_e_diretto_non_meglio"])
        print(v, "esame", mi["esame"]["esito"], f"p {mi['esame']['probabilita']:.2f} t {mi['esame']['t']:.2f}", mi["punti"], "PROMETTENTE" if mi["promettente"] else "non promettente")
        reg(f"{v}_esame", {}, 0, {"esame": mi["esame"], "punti": mi["punti"]}, "promettente" if mi["promettente"] else "non_promettente")
    (RIS / "risultati.json").write_text(json.dumps({"cancello": G, "riferimenti": mb, "varianti": res, "controllo_spese": controllo_spese}, indent=1, default=str), encoding="utf-8")
    ((sg1).to_csv(RIS / "settimane_G1.csv.gz")); vault.controlla_serie(sf5, "settimane"); sf5.to_csv(RIS / "settimane_F5.csv.gz")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        reg("errore", {}, 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
        raise
