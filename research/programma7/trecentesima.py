"""Prova 300 (TRECENTESIMA.md, regole 3009ef2, ambiguità chiuse in 1fa4ed6; scelte in verifica_trecentesima.md): il flusso degli ordini
a pronti fra le monete, a settimana. Due varianti (FP-A 300%, FP-B solo acquisto 100%), dal 4 gennaio 2021 al 29 dicembre 2024.
Motore orario con stop della 296-297 (importato, non modificato) con le spese sostituite da quelle a mercato. Dati solo con
research/src/vault.py e i file a pronti fino a dicembre 2024 (trecentesima_cancello0.py).

Uso (dalla radice del repo):  python3 -m research.programma7.trecentesima
"""
from __future__ import annotations

import json
import sys
import time
import traceback

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc, terza as te
from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentonovantaseiesima as d296
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import trecentesima_cancello0 as c0
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentonovantacinquesima import base_settimane, compagna
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.src import prove, vault

QUI = c0.QUI
RIS = c0.RIS
ID = "trecentesima"
SEME, ESTRAZIONI = 300, 500
MERCATO_SENS = 0.0005 + 0.0010
MM = d275.MM                                     # 1,5 per lato: il motore moltiplica i pesi per questo
VARIANTI = ("FP-A", "FP-B")
SCALA = "settimanale con candele a 1 ora"
ANNI = (2021, 2022, 2023, 2024)


def motore(cx, W, costo, mercato=True):
    """Il motore di F5 (periodi_F5 + simula con stop al 35%) sui pesi W (prima della moltiplicazione per MM)."""
    P = d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": W, "costo": costo}})
    if mercato:
        r0, ps = cx["r0"], cx["ps"]
        d = te.conto(W[:r0 + 208] * MM, ps["R"][:r0 + 208], ps["F"][:r0 + 208], costo)
        P["sp_n"] = d["spese"].to_numpy()[r0:]
        assert len(P["sp_n"]) == P["n"] == 208
        P["apertura"] = lambda k: float((np.abs(W[r0 + k]) * MM * costo).sum())
    s = d275.simula(P, None, True, "giusto")
    m, rg, _ = d275.metriche(s, cx["giorni"], None)
    r = pd.Series(rg, index=cx["giorni"])
    vault.controlla_serie(r)
    w = (1 + r).groupby(ast._lunedi(r.index)).prod() - 1
    vault.controlla_serie(w, "settimane")
    assert len(w) == 208
    m["monete_senza_candele"] = {k: v for k, v in P["stat"].items() if k in ("coppie", "totale", "quota_peso_senza_candele")}
    return s, m, r, w


def settimanale(cx, W, costo):
    """Il conto veloce (terza.conto): spese a mercato, funding, senza stop. W già con la leva; righe = settimane del pannello."""
    r0, ps = cx["r0"], cx["ps"]
    d = te.conto(W[:r0 + 208], ps["R"][:r0 + 208], ps["F"][:r0 + 208], costo).iloc[r0:]
    d.index = ps["lunedi"][r0:r0 + 208]
    return d


def pesi(S, U, r0):
    """Quinti di S a pesi uguali (+1 e -1 per lato), zero prima del 2021."""
    W = c0.quintili(S, U)
    W[:r0] = 0
    W[r0 + 208:] = 0
    return W


def due(W):
    """Pesi per il motore (che moltiplica per 1,5): FP-A 300%, FP-B solo il lato alto al 100%."""
    return {"FP-A": W, "FP-B": np.where(W > 0, W, 0.0) / MM}


def per_anno_di(w):
    return ast.per_anno_composto(w)


def main() -> int:
    t_in = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    cancello = json.loads((RIS / "cancello0.json").read_text())
    cx = d296.contesto()
    pan, ps, r0 = cx["pan"], cx["ps"], cx["r0"]
    assert int(pan["t0"]) + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    _, _, imp = c0.contesto()
    lunedi, t0 = ps["lunedi"], int(pan["t0"])
    lun_i = lunedi - t0
    U, costo = ps["U"], cx["costo"]
    assert costo.max() <= 0.0007 + 1e-12 and costo.min() >= 0.0006 - 1e-12

    # controllo del motore: con i pesi di F5 e le spese a limite ridà la base salvata. Il 24 dicembre alle 07:25 sono stati scaricati
    # 272 file orari che mancavano (17 monete): senza quei file la base torna a 2e-16 (controllato a parte), con quelli il finale cambia di 0,08%
    _, m5_, r5, _ = motore(cx, cx["W5"], costo, mercato=False)
    rif = pd.read_csv(d296.BASI["lunedi"][1])
    controllo = {"differenza_massima_rendimento_di_un_giorno": float(np.abs(r5.to_numpy() - rif["rendimento"].to_numpy()).max()),
                 "differenza_finale": float((1 + m5_["rendimento_composto"]) / rif["capitale_fine_giorno"].iloc[-1] - 1),
                 "monete_senza_candele_oggi": m5_["monete_senza_candele"]}
    assert abs(controllo["differenza_finale"]) < 2e-3, controllo

    col = c0.usate(pan, ps)
    V, B, _ = c0.a_pronti(pan, imp, col)
    tutti = np.arange(sc.giorno(2017, 1, 2), c0.ULTIMO_LUN + 1, 7)
    assert len(V) == c0.ND and tutti[-1] - 1 <= vault.GIORNO_FINE
    S_t, H_t, _ = c0.standardizza(c0.flusso(V, B, tutti - c0.D0))
    pos = np.searchsorted(tutti, lunedi)
    dentro = (pos < len(tutti)) & (tutti[np.minimum(pos, len(tutti) - 1)] == lunedi)
    S, H = (np.full((len(lunedi), V.shape[1]), np.nan) for _ in range(2))
    S[dentro], H[dentro] = S_t[pos[dentro]], H_t[pos[dentro]]
    Ss = np.where(U & (H >= 25), S, np.nan)
    Sp, _, _ = c0.standardizza(c0.flusso(pan["quote_volume"], pan["taker_buy_quote_volume"], lun_i))
    Sp = np.where(np.isfinite(Ss), Sp, np.nan)
    Sc = np.where(np.isfinite(Sp), Ss, np.nan)               # FP-A sulle sole monete con tutti e due i flussi
    C = pan["close"]
    with np.errstate(all="ignore"):
        r7 = np.array([C[m - 1] / C[m - 8] - 1 if 8 <= m <= len(C) else np.full(C.shape[1], np.nan) for m in lun_i])

    righe = np.arange(r0, r0 + 208)
    LUN = lunedi[righe]
    n_segnale = np.isfinite(Ss[righe]).sum(1)
    assert int(n_segnale.min()) == cancello["con_segnale"]["min"] and float(np.median(n_segnale)) == cancello["con_segnale"]["mediana"]

    W = pesi(Ss, U, r0)
    Wm = due(W)

    # --- controllo col flusso del perpetuo (mai scambiato)
    Wc, Wp = pesi(Sc, U, r0), pesi(Sp, U, r0)
    _, mc, _, wc = motore(cx, Wc, costo)
    _, mp, _, wp = motore(cx, Wp, costo)
    nc, np_ = settimanale(cx, Wc * MM, costo), settimanale(cx, Wp * MM, costo)
    motivo = {"FPA_monete_comuni_media_settimanale": float(wc.mean()), "controllo_perpetuo_media_settimanale": float(wp.mean()),
              "passa": bool(wc.mean() > wp.mean()),
              "composto": {"FPA_comuni": comp(wc), "perpetuo": comp(wp)}, "sharpe_52": {"FPA_comuni": sharpe(wc), "perpetuo": sharpe(wp)},
              "per_anno": {"FPA_comuni": per_anno_di(wc), "perpetuo": per_anno_di(wp)},
              "senza_stop_media_netta": {"FPA_comuni": float(nc["netto"].mean()), "perpetuo": float(np_["netto"].mean())},
              "lordo_medio": {"FPA_comuni": float(nc["lordo"].mean()), "perpetuo": float(np_["lordo"].mean())},
              "stop": {"FPA_comuni": mc["stop_scatti"], "perpetuo": mp["stop_scatti"]}}

    # --- residuo di S sul rendimento degli stessi 7 giorni
    Res = np.full(Ss.shape, np.nan)
    pendenze = []
    for k in righe:
        i = np.flatnonzero(np.isfinite(Ss[k]) & np.isfinite(r7[k]))
        X = np.column_stack([np.ones(len(i)), r7[k, i]])
        b = np.linalg.lstsq(X, Ss[k, i], rcond=None)[0]
        Res[k, i] = Ss[k, i] - X @ b
        pendenze.append(b[1])
    nr = settimanale(cx, pesi(Res, U, r0) * MM, costo)
    residuo = {"lordo_medio_settimanale": float(nr["lordo"].mean()), "passa": bool(nr["lordo"].mean() > 0), "netto_medio_settimanale": float(nr["netto"].mean()),
               "lordo_per_anno_media_x52": ast.per_anno(nr["lordo"]), "quota_settimane_pendenza_positiva": float(np.mean(np.array(pendenze) > 0))}

    # --- a caso: S rimescolato fra le monete dentro ogni settimana
    paniere = np.where(np.isfinite(Ss), 1.0, 0.0)
    paniere[:r0] = 0
    paniere /= np.maximum(paniere.sum(1, keepdims=True), 1)
    np_pan = settimanale(cx, paniere, costo)["netto"]

    def misure_caso(Wq):
        a = settimanale(cx, Wq * MM, costo)["netto"].mean()
        b = settimanale(cx, np.where(Wq > 0, Wq, 0.0), costo)["netto"].mean() - np_pan.mean()
        return float(a), float(b)

    vero = misure_caso(W)
    rng = np.random.default_rng(SEME)
    finiti = [np.flatnonzero(np.isfinite(Ss[k])) for k in righe]
    estr = np.zeros((ESTRAZIONI, 2))
    for e in range(ESTRAZIONI):
        Sm = np.full(Ss.shape, np.nan)
        for k, i in zip(righe, finiti):
            Sm[k, i] = rng.permutation(Ss[k, i])
        estr[e] = misure_caso(pesi(Sm, U, r0))
    caso = {}
    for q_, v in enumerate(VARIANTI):
        p95 = float(np.percentile(estr[:, q_], 95))
        caso[v] = {"misura": "netto medio settimanale" if v == "FP-A" else "eccesso medio settimanale sul paniere", "vero": vero[q_],
                   "media_caso": float(estr[:, q_].mean()), "p95": p95, "percentile_del_vero": float((estr[:, q_] < vero[q_]).mean() * 100),
                   "passa": bool(vero[q_] > p95)}

    # --- le due varianti
    basi = {"F5": base_settimane(QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz"),
            "F5T": base_settimane(QUI / "risultati_duecentottantanovesima" / "confronto_T1s_F5.csv.gz")}
    q = quota(pan, pd.Index(LUN), False)
    jb = pan["simboli"].index("BTCUSDT")
    btc = pd.Series([pan["open"][x + 7 - t0, jb] / pan["open"][x - t0, jb] - 1 for x in LUN], index=LUN)
    k2 = pd.read_csv(QUI.parent / "programma6" / "risultati_ventottesima" / "settimane_K2.csv.gz", index_col=0)["netto"]
    k2 = k2[(k2.index >= LUN[0]) & (k2.index <= LUN[-1])]
    vault.controlla_serie(k2, "settimane")
    ris, serie = {}, {}
    for v in VARIANTI:
        s, m, r, w = motore(cx, Wm[v], costo)
        serie[f"300 {v}"] = w
        pd.DataFrame({"giorno": r.index, "rendimento": r.to_numpy(), "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_{v}.csv.gz", index=False)
        pd.DataFrame({"settimana": w.index, "netto": w.to_numpy()}).to_csv(RIS / f"settimane_{v}.csv.gz", index=False)
        L = Wm[v] * MM
        d = settimanale(cx, L, costo)
        d.to_csv(RIS / f"conto_senza_stop_{v}.csv.gz")
        _, ms, _, ws = motore(cx, Wm[v], np.full(len(pan["simboli"]), MERCATO_SENS))
        su, giu = btc > 0.05, btc < -0.05
        senza5 = w.drop(w.nlargest(5).index)
        anni_d = pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year.to_numpy()
        lati = {int(a): {x: float(d[x][anni_d == a].sum()) for x in ("long", "short", "lordo", "spese", "funding", "netto")} for a in ANNI}
        com = w.index.intersection(k2.index)
        ris[v] = {
            "composto": m["rendimento_composto"], "per_anno_composto": per_anno_di(w), "sharpe_52": sharpe(w), "sharpe_365": m["sharpe_365"],
            "media_settimanale": float(w.mean()), "discesa_oraria": m["discesa_con_chiusure_orarie"], "discesa_settimanale": disc(w),
            "stop": [(int(e["giorno"]), sc.data(int(e["giorno"]))) for e in s["eventi"]], "giorni_fermi": m["giorni_fermi"],
            "spese_annue_motore": m["costo_annuo_punti"], "senza_candele": m["monete_senza_candele"],
            "monete_comprate_media": float((L[righe] > 0).sum(1).mean()), "monete_vendute_media": float((L[righe] < 0).sum(1).mean()),
            "giro_medio_settimanale": float(d["giro"].mean()), "senza_stop": {"spese_annue": float(d["spese"].sum() / 4), "funding_annuo": float(d["funding"].sum() / 4),
                                                                              "composto": comp(d["netto"]), "sharpe_52": sharpe(d["netto"]), "per_lato_e_anno_somme": lati},
            "scarto_010": {"composto": ms["rendimento_composto"], "sharpe_52": sharpe(ws), "discesa_oraria": ms["discesa_con_chiusure_orarie"], "stop": ms["stop_scatti"]},
            "correlazioni": {"F5": float(np.corrcoef(w, basi["F5"])[0, 1]), "F5T": float(np.corrcoef(w, basi["F5T"])[0, 1]),
                             "K2": float(np.corrcoef(w.loc[com], k2.loc[com])[0, 1]), "K2_settimane": int(len(com)),
                             "Bitcoin": float(np.corrcoef(w, btc)[0, 1])},
            "btc_su": {"settimane": int(su.sum()), "media": float(w[su].mean()), "composto": comp(w[su])},
            "btc_giu": {"settimane": int(giu.sum()), "media": float(w[giu].mean()), "composto": comp(w[giu])},
            "senza_5_settimane_migliori": {"composto": comp(senza5), "sharpe_52": sharpe(senza5), "media": float(senza5.mean())},
            "caso": caso[v],
            "compagne": {nb: compagna(w, b, q) for nb, b in basi.items()},
        }
        print(f"[{v}] {time.time() - t_in:.0f}s", file=sys.stderr, flush=True)
    ex = ast.esame(serie, list(serie))
    decide = motivo["passa"] and residuo["passa"]
    for v in VARIANTI:
        cand = ex["candidate"][f"300 {v}"]
        e = cand["in_vigore"]
        x = ris[v]
        x["esame"] = {k: e[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "per_anno", "ogni_anno_positivo")}
        x["esame"]["non_ufficiale_regola_prima"] = cand["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        x["esame"]["famiglia"] = cand["gruppo"]
        x["passa_da_sola"] = bool(e["esito"] == "PROMETTENTE" and decide and x["caso"]["passa"])
        x["compagna_di"] = [nb for nb, c in x["compagne"].items() if c["passa_scelta"] and decide and x["caso"]["passa"]]
    basi_info = {nb: {"composto": comp(b), "sharpe_52": sharpe(b), "discesa": disc(b)} for nb, b in basi.items()}
    conv = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "esame.json").write_text(json.dumps({k: ex[k] for k in ("in_vigore", "candidate")}, indent=1, default=str))
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "seme": SEME, "controllo_motore_su_F5": controllo, "basi": basi_info,
                                                    "motivo_economico": motivo, "residuo": residuo, "varianti": ris}, indent=1, default=conv))
    for v in VARIANTI:
        x = ris[v]
        esito = "PROMETTENTE" if x["passa_da_sola"] else (f"compagna di {' e '.join(x['compagna_di'])}" if x["compagna_di"] else "non passa")
        mis = {k: x[k] for k in ("composto", "sharpe_52", "discesa_oraria", "media_settimanale", "per_anno_composto")} | {
            "probabilita": x["esame"]["probabilita"], "t": x["esame"]["t"], "caso_percentile": x["caso"]["percentile_del_vero"],
            "motivo_economico_passa": motivo["passa"], "residuo_passa": residuo["passa"]}
        prove.registra(ID, v, {"variante": v, "leva": "300%" if v == "FP-A" else "100% solo acquisto", "stop": 0.35, "spese": "a mercato",
                               "finestra": 30, "minimo": 20, "storia": 25, "periodo": "2021-01-04..2024-12-29"},
                       SCALA, 208, json.loads(json.dumps(mis, default=conv)), esito,
                       note="commit = HEAD con le regole chiuse (1fa4ed6); codice della prova non ancora committato", seme=SEME, commit=cm)
        print(f"{v}: comp {100 * x['composto']:+.1f}% sh {x['sharpe_52']:.2f} disc {100 * x['discesa_oraria']:.1f}% prob {x['esame']['probabilita']:.2f} "
              f"t {x['esame']['t']:.2f} caso {x['caso']['percentile_del_vero']:.1f} stop {len(x['stop'])} anni "
              f"{[round(100 * a, 1) for a in x['per_anno_composto'].values()]} -> {esito}")
    print(f"motivo {motivo['passa']} {motivo['FPA_monete_comuni_media_settimanale']:.5f} vs {motivo['controllo_perpetuo_media_settimanale']:.5f}; "
          f"residuo {residuo['passa']} {residuo['lordo_medio_settimanale']:.5f}; tempo {time.time() - t_in:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        for v in VARIANTI:
            prove.registra(ID, v, {"variante": v}, SCALA, 0, {}, "errore", note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
