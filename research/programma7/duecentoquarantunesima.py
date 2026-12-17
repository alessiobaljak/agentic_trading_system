"""Prova 241 (FR): le monete che reggono quando il mercato scende. Regole in `DUECENTOQUARANTUNESIMA.md` (commit 4bf5e78).
Solo periodo di sviluppo (dal 4 gennaio 2021 al 29 dicembre 2024). Motori di 231 e 233 importati senza cambiarli.

Uso (dalla radice del repo):
  python3 -m research.programma7.duecentoquarantunesima cancello   # fase 1: cancello 0, prima di ogni rendimento
  python3 -m research.programma7.duecentoquarantunesima calcolo    # fase 2: rendimenti (solo per le varianti che il cancello lascia passare)
"""
from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc, terza as te
from research.programma7 import duecentotrentaduesima as m2
from research.programma7 import duecentotrentunesima as m
from research.programma7 import prima as g1
from research.programma7.duecentoventiquattresima import PRIMO
ULTIMO = m.ULTIMO_LUN                      # 20080: ultimo lunedi con la settimana finita entro il 31 dicembre 2024
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoquarantunesima"
ID, SEME, GIRI = "duecentoquarantunesima", 241, 200
SOGLIA_C = 0.10
VARIANTI = {"A": {"N": 7, "cadenza": "giorno", "min_giorni_discesa": 2},
            "B": {"N": 28, "cadenza": "lunedi", "min_giorni_discesa": 6},
            "C": {"N": 7, "cadenza": "lunedi", "soglia_punti": 0.10, "schema": "lettera"}}


def reg(idv, par, n, mis, esito, note=""):
    return prove.registra(ID, idv, par, "settimana/giorno", n, mis, esito, note=note, seme=SEME)


# ----------------------------------------------------------------------------- segnale
def rendimenti_cc(pan):
    C = pan["close"]
    with np.errstate(all="ignore"):
        r = C[1:] / C[:-1] - 1
    return np.vstack([np.full((1, C.shape[1]), np.nan), r])        # riga j = rendimento del giorno j (chiusura su chiusura)


def segnale_discesa(pan, idx, N, minimo):
    """r(i,d): media, sui giorni di discesa del Bitcoin fra gli N giorni prima di d, di (rendimento moneta - rendimento Bitcoin).
    Serve la moneta con tutti gli N rendimenti e almeno ``minimo`` giorni di discesa."""
    rr = rendimenti_cc(pan)
    jb = pan["simboli"].index("BTCUSDT")
    rb = rr[:, jb]
    giu = np.isfinite(rb) & (rb < 0)
    diff = rr - rb[:, None]
    z = lambda M: np.vstack([np.zeros((1, M.shape[1])), np.cumsum(M, axis=0)])  # noqa: E731
    s = z(np.where(giu[:, None] & np.isfinite(diff), diff, 0.0))
    nf = z(np.isfinite(diff).astype(float))
    ng = np.concatenate([[0.0], np.cumsum(giu)])
    S = s[idx] - s[idx - N]
    n_giu = (ng[idx] - ng[idx - N])[:, None]
    fin = (nf[idx] - nf[idx - N]) == N
    with np.errstate(all="ignore"):
        x = np.where(fin & (n_giu >= minimo), S / n_giu, np.nan)
    return x


def segnale_C(pan, idx):
    """Rendimento a 7 giorni prima di d meno quello del Bitcoin."""
    C = pan["close"]
    jb = pan["simboli"].index("BTCUSDT")
    with np.errstate(all="ignore"):
        r7 = C[idx - 1] / C[idx - 8] - 1
    return r7 - r7[:, [jb]]


def pesi_C(x, U, segno=1.0):
    """Long chi supera il Bitcoin di almeno 10 punti, short chi resta sotto di almeno 10; pesi uguali, ogni lato al 100%."""
    xs = segno * x
    W = np.zeros(x.shape)
    ok = U & np.isfinite(xs)
    for k in range(x.shape[0]):
        if ok[k].sum() < te.MIN_MONETE:
            continue
        L = ok[k] & (xs[k] >= SOGLIA_C - 1e-12)
        S = ok[k] & (xs[k] <= -SOGLIA_C + 1e-12)
        if L.any():
            W[k, L] = 1.0 / L.sum()
        if S.any():
            W[k, S] = -1.0 / S.sum()
    return W


def costruisci():
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    assert int(ps["lunedi"][-1]) == ULTIMO and ULTIMO + 6 <= vault.GIORNO_FINE, (int(ps["lunedi"][-1]), ULTIMO)
    t0 = int(pan["t0"])
    costo = sc.costi_moneta(pan["simboli"])
    Rg = sc.rendimenti(pan)
    giorni = np.arange(PRIMO, ULTIMO + 7, dtype=np.int64)
    k0 = int(np.searchsorted(ps["lunedi"], PRIMO))
    lun = ps["lunedi"][k0:]
    assert int(lun[0]) == PRIMO
    d = {"giorno": {"dec": giorni, "idx": giorni - t0, "U": g1.universo_del_giorno(giorni, ps["lunedi"], ps["U"]),
                    "R": Rg[giorni - t0], "F": np.nan_to_num(pan["funding"][giorni - t0])},
         "sett": {"dec": lun, "idx": lun - t0, "U": ps["U"][k0:], "R": ps["R"][k0:], "F": ps["F"][k0:]}}
    for c in d.values():
        c["sig"] = m.ot.sigma_30(pan, c["idx"])
        c["costo"], c["simboli"] = costo, pan["simboli"]
    d["fb7_g"] = m.binance_n(pan, d["giorno"]["idx"], 7)
    d["fb7_s"] = m.binance_n(pan, d["sett"]["idx"], 7)
    ctx = {}
    for v, par in VARIANTI.items():
        c = d["giorno" if par["cadenza"] == "giorno" else "sett"]
        x = segnale_C(pan, c["idx"]) if v == "C" else segnale_discesa(pan, c["idx"], par["N"], par["min_giorni_discesa"])
        ctx[v] = {**c, "x": x, "Ur": c["U"] & np.isfinite(x), "N": par["N"], "cadenza": par["cadenza"]}
    return pan, ps, ctx, d


def pesi_variante(v, x, Ur, sig, segno=1.0):
    return pesi_C(x, Ur, segno) if v == "C" else m.pesi(segno * x, Ur, sig)


# ----------------------------------------------------------------------------- fase 1
def fase1() -> int:
    RIS.mkdir(exist_ok=True)
    pan, ps, ctx, d = costruisci()
    cg, cw = d["giorno"], d["sett"]
    Wg = m.pesi(-d["fb7_g"], cg["U"], cg["sig"])
    Wf = m.pesi(-d["fb7_s"], cw["U"], cw["sig"])
    p_l = np.searchsorted(cw["dec"], g1.lunedi_del_giorno(cg["dec"]))
    p_g = np.searchsorted(cg["dec"], cw["dec"])
    close = pan["close"]
    out = {}
    for v, c in ctx.items():
        W = pesi_variante(v, c["x"], c["Ur"], c["sig"])
        att = np.abs(W).sum(axis=1) > 0
        refs = {"G1": Wg if v == "A" else Wg[p_g], "F5": Wf[p_l] if v == "A" else Wf}
        fb7 = d["fb7_g"] if v == "A" else d["fb7_s"]
        o = {"giorni_decisione": int(len(W)), "giorni_con_posizioni": int(att.sum()),
             "giorni_senza_segnale_sufficiente": int((c["Ur"].sum(axis=1) < te.MIN_MONETE).sum()),
             "monete_con_segnale_mediana": float(np.median(c["Ur"].sum(axis=1))),
             "monete_per_lato_medie": {"long": float((W[att] > 0).sum(1).mean()), "short": float((W[att] < 0).sum(1).mean())}}
        for n_, Wr in refs.items():
            o[f"quota_stesso_lato_{n_}"] = m.quota_lato(W[att], Wr[att])
        idx = c["idx"]
        with np.errstate(all="ignore"):
            r7 = close[idx - 1] / close[idx - 8] - 1
            r21 = close[idx - 1] / close[idx - 22] - 1
            r28 = close[idx - 1] / close[idx - 29] - 1
        o["corr_rango_x_punteggio_F5"] = m.corr_rango(c["x"], -fb7, c["Ur"])
        o["corr_rango_x_rend7"], o["corr_rango_x_rend28"] = m.corr_rango(c["x"], r7, c["Ur"]), m.corr_rango(c["x"], r28, c["Ur"])
        o["corr_rango_x_momento_3_settimane_prova49"] = m.corr_rango(c["x"], r21, c["Ur"])
        o["corr_rango_x_inversione_1_settimana_prova192"] = m.corr_rango(c["x"], -r7, c["Ur"])
        q = [o[f"quota_stesso_lato_{n_}"][l] for n_ in ("G1", "F5") for l in ("long", "short")]
        stop = []
        if max(q) > 0.35:
            stop.append("quota stesso lato sopra 35%")
        if v != "C":
            if o["corr_rango_x_punteggio_F5"] > 0.30:
                stop.append("correlazione con il punteggio di F5 sopra +0,30")
            if abs(o["corr_rango_x_rend7"]) > 0.6 or abs(o["corr_rango_x_rend28"]) > 0.6:
                stop.append("correlazione con il rendimento a 7 o 28 giorni sopra 0,6")
        o["si_ferma"], o["motivi"] = bool(stop), stop
        out[v] = o
        reg(f"{v}_cancello0", VARIANTI[v], o["giorni_decisione"], {k: x for k, x in o.items() if k != "motivi"},
            "FERMATA" if stop else "passato", "; ".join(stop))
        if stop:
            reg(v, VARIANTI[v], 0, {}, "non_calcolata", "fermata dal cancello 0")
        print(v, "quota G1", {k: round(x, 3) for k, x in o["quota_stesso_lato_G1"].items()}, "F5", {k: round(x, 3) for k, x in o["quota_stesso_lato_F5"].items()},
              f"corrF5 {o['corr_rango_x_punteggio_F5']:.2f} r7 {o['corr_rango_x_rend7']:.2f} r28 {o['corr_rango_x_rend28']:.2f} r21 {o['corr_rango_x_momento_3_settimane_prova49']:.2f}",
              f"giorni con posizioni {o['giorni_con_posizioni']}/{o['giorni_decisione']}", "STOP" if stop else "ok", stop)
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    return 0


# ----------------------------------------------------------------------------- fase 2
def fase2() -> int:
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    canc = json.loads((RIS / "cancello0.json").read_text())
    pan, ps, ctx, d = costruisci()
    sim = pan["simboli"]
    btc = pd.Series(ps["R"][:, sim.index("BTCUSDT")], index=ps["lunedi"])
    cg, cw = d["giorno"], d["sett"]
    dg1, sg1 = m.esegui_conto(cg, m.pesi(-d["fb7_g"], cg["U"], cg["sig"]), "giorno")
    Wf5 = m.pesi(-d["fb7_s"], cw["U"], cw["sig"])
    df5, sf5 = m.esegui_conto(cw, Wf5, "lunedi")
    ctl = m.controllo_veloce_spese(cw, Wf5)
    reg("controllo_spese_veloci", {}, len(Wf5), {"differenza_max": ctl}, "passato" if ctl < 1e-9 else "ATTENZIONE")
    for s_, n_ in ((sf5, "F5"), (sg1, "G1")):
        vault.controlla_serie(s_, "settimane"); s_.to_csv(RIS / f"settimane_{n_}.csv.gz")
    f5file = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)["netto"]
    f5file = f5file[(f5file.index >= PRIMO) & (f5file.index <= ULTIMO)]
    mb = {"G1": m.misure(sg1, btc), "F5": m.misure(sf5, btc), "F5_file_controllo_parita_sharpe": m.sh(f5file), "F5_file_composto": float(np.prod(1 + f5file) - 1)}
    ref = m2.comp_ref(sf5["netto"], btc)
    res, ser = {}, {}
    for v, c in ctx.items():
        if canc[v]["si_ferma"]:
            continue
        try:
            W = pesi_variante(v, c["x"], c["Ur"], c["sig"])
            dd, s = m.esegui_conto(c, W, c["cadenza"])
            vault.controlla_serie(s, "settimane"); s.to_csv(RIS / f"settimane_{v}.csv.gz")
            ser[v] = s
            mi = m.misure(s, btc)
            base, nb = (sg1, "G1") if v == "A" else (sf5, "F5")
            ix = s.index
            mi["settimane"], mi["base"] = int(len(s)), nb
            mi["sharpe_base"], mi["annuo_base"], mi["discesa_base"] = m.sh(base["netto"].reindex(ix)), float(base["netto"].reindex(ix).mean() * 52), m.disc(base["netto"].reindex(ix))
            mi["per_anno_base"] = ast.per_anno_composto(base["netto"].reindex(ix))
            mi["corr_G1"] = float(np.corrcoef(s["netto"], sg1["netto"].reindex(ix).fillna(0))[0, 1])
            mi["corr_F5"] = float(np.corrcoef(s["netto"], sf5["netto"].reindex(ix).fillna(0))[0, 1])
            mi["monete_long"], mi["monete_short"] = float((W > 0).sum(1).mean()), float((W < 0).sum(1).mean())
            q = 0.20
            ixx = ix.intersection(sf5.index)
            mix = (1 - q) * sf5["netto"].reindex(ixx) + q * s["netto"].reindex(ixx)
            x_ = {"sharpe": m.sh(mix), "discesa": m.disc(mix), "sharpe_F5": m.sh(sf5["netto"].reindex(ixx)), "discesa_F5": m.disc(sf5["netto"].reindex(ixx)),
                  "sharpe_rif_btc": m.sh(ref.reindex(ixx)), "discesa_rif_btc": m.disc(ref.reindex(ixx))}
            x_["passa"] = bool(x_["sharpe"] > x_["sharpe_F5"] and x_["sharpe"] > x_["sharpe_rif_btc"] and x_["discesa"] >= x_["discesa_F5"] - 0.05
                               and x_["discesa"] >= x_["discesa_rif_btc"] - 0.05)
            mi["compagne_80_20"] = x_
            for qq in (0.10, 0.30):                       # solo sensibilita' descrittiva, non entra nel verdetto
                mx = (1 - qq) * sf5["netto"].reindex(ixx) + qq * s["netto"].reindex(ixx)
                mi[f"compagne_sharpe_q{qq}"] = m.sh(mx)
            _, sd = m.esegui_conto(c, pesi_variante(v, c["x"], c["Ur"], c["sig"], -1.0), c["cadenza"])
            mi["opposto_sharpe"], mi["opposto_annuo"] = m.sh(sd["netto"]), float(sd["netto"].mean() * 52)
            mi["opposto_per_anno"] = ast.per_anno_composto(sd["netto"])
            res[v] = mi
            reg(v, VARIANTI[v], len(s), {k: mi[k] for k in ("sharpe", "annuo", "discesa_max", "composto_annuo", "corr_F5", "corr_G1", "opposto_sharpe")}, "calcolata")
            print(v, f"Sharpe {mi['sharpe']:.2f} annuo {100*mi['annuo']:+.1f}% disc {100*mi['discesa_max']:.1f}% {nb} {mi['sharpe_base']:.2f} anni "
                  f"{ {a: round(x, 2) for a, x in mi['per_anno'].items()} } corrF5 {mi['corr_F5']:.2f} corrG1 {mi['corr_G1']:.2f} opposto {mi['opposto_sharpe']:.2f} compagne {x_['passa']}")
        except Exception as e:  # noqa: BLE001
            reg(v, VARIANTI[v], 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
            raise
    for v, c in ctx.items():
        if v not in res:
            continue
        E = c["Ur"] & np.isfinite(c["sig"]) & (c["sig"] > 0) if v != "C" else c["Ur"]
        sr = []
        for i in range(GIRI):
            rng = np.random.default_rng(SEME + i)
            xm = m2.mescola(c["x"], E, rng)
            Um = E & np.isfinite(xm)
            _, si = m.esegui_conto(c, pesi_variante(v, xm, Um, c["sig"]), c["cadenza"])
            sr.append(m.sh(si["netto"]))
        res[v]["caso"] = {"p95": float(np.percentile(sr, 95)), "mediana": float(np.median(sr)),
                          "percentile_della_variante": float((np.array(sr) < res[v]["sharpe"]).mean() * 100)}
        reg(f"{v}_a_caso", {"giri": GIRI, "semi": f"{SEME}+i"}, GIRI, res[v]["caso"], "controllo")
        print(v, "a caso", {k: round(x, 2) for k, x in res[v]["caso"].items()})
    if ser:
        sm, soli = ast.mazzo(None)
        sm = {k: x[x.index <= ULTIMO] for k, x in sm.items()}
        nuove = {f"241 {v}": ser[v]["netto"] for v in ser}
        ex = ast.esame(nuove, {k: None for k in nuove}, base=(sm, soli))
        for v in ser:
            e = ex["candidate"][f"241 {v}"]
            mi = res[v]
            mi["esame"] = {k: e["in_vigore"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
            mi["esame"]["gruppo"] = e["gruppo"]
            anni_ok = all(x > 0 for x in mi["per_anno_composto"].values())
            p = {"1_esame_promettente": bool(mi["esame"]["esito"] == "PROMETTENTE"),
                 "2_sharpe_0.10_sopra_base": bool(mi["sharpe"] >= mi["sharpe_base"] + 0.10),
                 "2b_perde_un_anno_e_compagne_80_20": bool((not anni_ok) and mi["compagne_80_20"]["passa"]),
                 "3_sopra_p95_caso": bool(mi["sharpe"] > mi["caso"]["p95"]),
                 "4_opposto_non_migliore": bool(mi["opposto_sharpe"] <= mi["sharpe"])}
            mi["punti"] = p
            mi["promettente_lettura_X"] = bool((p["1_esame_promettente"] or p["2b_perde_un_anno_e_compagne_80_20"]) and p["2_sharpe_0.10_sopra_base"] and p["3_sopra_p95_caso"] and p["4_opposto_non_migliore"])
            mi["promettente_lettura_Y"] = bool(((p["1_esame_promettente"] and p["2_sharpe_0.10_sopra_base"]) or p["2b_perde_un_anno_e_compagne_80_20"]) and p["3_sopra_p95_caso"] and p["4_opposto_non_migliore"])
            reg(f"{v}_esame", {}, 0, {"esame": mi["esame"], "punti": p}, "promettente" if mi["promettente_lettura_X"] or mi["promettente_lettura_Y"] else "non_promettente")
            print(v, "esame", mi["esame"]["esito"], f"p {mi['esame']['probabilita']:.2f} t {mi['esame']['t']:.2f}", p, "X", mi["promettente_lettura_X"], "Y", mi["promettente_lettura_Y"])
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
