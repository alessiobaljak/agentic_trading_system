"""Prova 303 (TRECENTOTREESIMA.md con la sezione «Chiuso prima del calcolo», commit 5bbb72b): un lato venduto di F5 meno esplosivo.
VG-A vende solo fra le 50 monete più scambiate (regola di F5 rifatta dentro le 50); VG-B dimezza le vendite e mette l'altra metà sul
Bitcoin. Motore orario, stop, spese e funding della prova 302 (e 296-297), importati e non modificati. Solo il periodo di sviluppo.

Uso (dalla radice del repo):  python3 -m research.programma7.trecentotreesima
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentonovantaseiesima as d296
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import trecentoduesima as t302
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentotreesima"
ID = "trecentotreesima"
SEME = 303
MM = 1.5
QUOTA_BTC = 0.5
SCALA = "settimanale con candele a 1 ora, stop orario"
PERIODO = "2021-01-04..2024-12-29"
VARIANTI = ("VG-A", "VG-B")
ANNI = (2021, 2022, 2023, 2024)
BLOCCO, GIRI_BOOT = 4, 1000


def universi(cx, n: int) -> np.ndarray:
    from research.programma6 import terza as te
    return np.array([te.universo_lunedi(cx["pan"], int(m), 0, n)[0] for m in cx["lun"]])


def segnale(cx) -> np.ndarray:
    from research.programma6 import sesta as se
    return np.where(np.isfinite(cx["sig_s"]), -se.funding_7(cx["pan"], cx["lun"]), np.nan)


def pesi_a(cx, U: np.ndarray):
    """Lato comprato di F5; lato venduto della regola di F5 rifatta nell'universo U; con meno di 5 vendute quello di F5."""
    from research.programma6 import ventiquattresima as vq
    W = cx["W5"]
    Wu = vq.pesi_banda(segnale(cx), U, cx["sig_s"])
    ripiego = ((Wu < 0).sum(axis=1) < 5) & ((W < 0).any(axis=1))
    venduto = np.where(ripiego[:, None], np.where(W < 0, W, 0.0), np.where(Wu < 0, Wu, 0.0))
    return np.where(W > 0, W, 0.0) + venduto, ripiego


def pesi_b(cx, quota: float) -> np.ndarray:
    W = cx["W5"]
    btc = list(cx["pan"]["simboli"]).index("BTCUSDT")
    V = np.where(W < 0, (1 - quota) * W, W)
    V[:, btc] += -quota * (W < 0).any(axis=1)
    return V


def cancello0(cx, A) -> dict:
    r0 = cx["r0"]
    R = slice(r0, r0 + 208)
    anno = pd.to_datetime(cx["ps"]["lunedi"][R] * 86400, unit="s").year.to_numpy()
    SF, SA = (cx["W5"] < 0)[R], (A < 0)[R]
    camb = SF ^ SA
    c = {"monete_settimana_cambiate": int(camb.sum()), "settimane": int(camb.any(axis=1).sum()),
         "settimane_per_anno": {int(a): int(camb[anno == a].any(axis=1).sum()) for a in ANNI}}
    c["passa"] = bool(c["monete_settimana_cambiate"] >= 60 and c["settimane"] >= 40 and min(c["settimane_per_anno"].values()) >= 8)
    return c


def peggiore_moneta(cx, W, eventi, senza=None) -> dict:
    """La peggiore moneta-settimana venduta: peso (300%) x (prezzo - funding), in frazione del conto a inizio settimana; nella settimana
    di uno stop prezzo dell'ora dello stop e funding in proporzione alle ore; le settimane fuori mercato non contano."""
    P = d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": W}})
    r0 = cx["r0"]
    lun = cx["ps"]["lunedi"][r0:r0 + 208].astype(np.int64)
    R, F = np.nan_to_num(cx["ctx5"]["R"]), cx["ctx5"]["F"]
    fuori, stop_t = set(), {}
    for e in eventi:
        k = int(np.searchsorted(lun, e["giorno"], side="right") - 1)
        stop_t[k] = int((e["giorno"] - lun[k]) * 24 + e["ora"])
        fuori.update(range(k + 1, min(int(e["riparte_periodo"]), 208)))
    nomi = cx["pan"]["simboli"]
    peggio = {"perdita": 0.0}
    for k in range(208):
        if k in fuori:
            continue
        for q, j in enumerate(P["nz"][k]):
            w = float(P["w"][k][q])
            if w >= 0 or nomi[j] == senza:
                continue
            if k in stop_t:
                t = stop_t[k]
                r, f = float(P["C"][k][t, q] - 1), float(F[r0 + k, j]) * (t + 1) / 168
            else:
                r, f = float(R[r0 + k, j]), float(F[r0 + k, j])
            x = w * (r - f)
            if x < peggio["perdita"]:
                peggio = {"perdita": x, "moneta": nomi[j], "lunedi": t302.data(lun[k]), "peso_del_conto": w, "prezzo": r, "funding": f, "stop_nella_settimana": k in stop_t}
    return peggio


def differenza(wk_v, wk_b, lun) -> dict:
    a = np.log1p(wk_v) - np.log1p(wk_b)
    n = len(a)
    rng = np.random.default_rng(SEME)
    boot = np.empty(GIRI_BOOT)
    for b in range(GIRI_BOOT):
        inizi = rng.integers(0, n, n // BLOCCO)
        boot[b] = a[(inizi[:, None] + np.arange(BLOCCO)[None, :]).ravel() % n].sum()
    d, err = float(a.sum()), float(boot.std(ddof=1))
    k = int(np.argmax(np.abs(a)))
    return {"D": d, "errore": err, "lettura": "supera" if d > err else "peggio" if d < -err else "pari",
            "quota_ricampionamenti_zero_o_meno": float((boot <= 0).mean()), "settimana_piu_grande": t302.data(lun[k]),
            "valore_settimana_piu_grande": float(a[k]), "D_senza_la_settimana_piu_grande": float(d - a[k])}


def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = d275.commit()
    cx = d296.contesto()
    r0, giorni, W = cx["r0"], cx["giorni"], cx["W5"]
    R_ = slice(r0, r0 + 208)
    lun = cx["ps"]["lunedi"][R_].astype(np.int64)

    dati = t302.controllo_dati(cx)
    (RIS / "controllo_dati.json").write_text(json.dumps(dati, indent=1))
    if not dati["regge"]:
        print("CONTROLLO DEI DATI NON PASSA: mi fermo", dati)
        return 1
    U100, U50 = universi(cx, 100), universi(cx, 50)
    A, ripiego = pesi_a(cx, U50)
    B = pesi_b(cx, QUOTA_BTC)
    par = {"VG-A_con_100_contro_F5": float(np.abs(pesi_a(cx, U100)[0] - W).max()), "VG-B_con_quota_0_contro_F5": float(np.abs(pesi_b(cx, 0.0) - W).max())}
    canc = cancello0(cx, A) | {"ripiego": [t302.data(cx["ps"]["lunedi"][k]) for k in np.flatnonzero(ripiego) if r0 <= k < r0 + 208]}
    (RIS / "parita_cancello0.json").write_text(json.dumps({"parita": par, "cancello0": canc}, indent=1))
    ok = max(par.values()) <= 1e-12
    prove.registra(ID, "controllo_parita", {"controllo": "100 monete e quota zero contro F5", "soglia": 1e-12}, SCALA, 208, par, "regge" if ok else "NON regge",
                   note="controllo, non variante", seme=SEME, commit=cm)
    prove.registra(ID, "controllo_cancello0", {"controllo": "cancello 0 di VG-A"}, SCALA, 208, canc, "passa" if canc["passa"] else "NON passa",
                   note="controllo, non variante", seme=SEME, commit=cm)
    if not ok:
        print("PARITA' NON PASSA: mi fermo", par)
        return 1

    ser = {}
    pesi = {"F5": W, "VG-A": A, "VG-B": B}

    def calcola(n):
        V = pesi[n]
        s, m, rg = d296.corsa(cx, "lunedi", V)
        d = t302.conto_senza_stop(cx, V)
        wk = t302.settimane(s["E"])
        vault.controlla_serie(pd.Series(wk, index=lun), "settimane")
        x, F = V[R_] * MM, cx["ctx5"]["F"][R_]
        fx = x * F
        funding = {lato: {"incassato": float(-fx[sel & (fx < 0)].sum()), "pagato": float(fx[sel & (fx > 0)].sum())} for lato, sel in (("comprato", x > 0), ("venduto", x < 0))}
        m |= {"giri_anno": t302.giri(cx, V, d, s["eventi"]), "giorni_sotto_-4,5%": int((rg <= -0.045).sum()), "settimane_ferme": int((wk == 0).sum()),
              "stop": [(t302.data(e["giorno"]), e["ora"]) for e in s["eventi"]], "funding_4_anni_senza_stop": funding,
              "monete_comprate_media": float((V[R_] > 0).sum(axis=1).mean()), "monete_vendute_media": float((V[R_] < 0).sum(axis=1).mean()),
              "peggiore_moneta_venduta": peggiore_moneta(cx, V, s["eventi"])}
        if n == "VG-B":
            m["peggiore_moneta_venduta_senza_BTC"] = peggiore_moneta(cx, V, s["eventi"], senza="BTCUSDT")
        ser[n] = {"s": s, "m": m, "rg": rg, "wk": wk, "d": d}
        pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_{n}.csv.gz", index=False)

    calcola("F5")
    rif = pd.read_csv(t302.RIS / "giorni_F5.csv.gz")
    assert (rif["giorno"].to_numpy() == giorni).all()
    ctl = {"F5_contro_quella_della_302": float(np.abs(ser["F5"]["s"]["E"] / rif["capitale_fine_giorno"].to_numpy() - 1).max())}
    reg = ctl["F5_contro_quella_della_302"] < 1e-9
    prove.registra(ID, "controllo_F5_della_302", {"controllo": "F5 contro risultati_trecentoduesima/giorni_F5", "soglia": 1e-9}, SCALA, len(giorni), ctl,
                   "regge" if reg else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
    if not reg:
        print("F5 NON COINCIDE CON LA 302: mi fermo", ctl)
        return 1
    prove.registra(ID, "F5", {"strategia": "F5", "m": MM, "stop": 0.35, "periodo": PERIODO}, SCALA, len(giorni), ser["F5"]["m"], "riferimento",
                   note="riferimento, non variante", seme=SEME, commit=cm)

    parm = {"VG-A": {"variante": "VG-A", "vendute_fra_le": 50, "ripiego_sotto": 5, "banda": [0.2, 0.4], "m": MM, "stop": 0.35, "periodo": PERIODO},
            "VG-B": {"variante": "VG-B", "quota_BTC_del_lato_venduto": QUOTA_BTC, "m": MM, "stop": 0.35, "periodo": PERIODO}}
    for n in VARIANTI:
        if n == "VG-A" and not canc["passa"]:
            prove.registra(ID, n, parm[n], SCALA, 0, canc, "ferma al cancello 0", seme=SEME, commit=cm)
            continue
        try:
            calcola(n)
        except Exception as e:  # anche fallita si registra
            prove.registra(ID, n, parm[n], SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            print(f"ERRORE {n}: {e!r}", flush=True)
    calcolate = [n for n in VARIANTI if n in ser]

    nuove = {f"{n}_303": pd.Series(ser[n]["wk"], index=lun) for n in calcolate}
    cand = {f"{n}_303": {**te.numeri_settimana(nuove[f"{n}_303"]), "annuo": ser[n]["m"]["rendimento_composto"], "per_anno": ser[n]["m"]["per_anno_composto"]}
            for n in calcolate}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=d275.conv))
    f = ser["F5"]["m"]
    punti = {}
    for n in calcolate:
        m = ser[n]["m"]
        c = ex["candidate"][f"{n}_303"]
        dif = differenza(ser[n]["wk"], ser["F5"]["wk"], lun)
        anni = sum(m["per_anno_composto"][a] > f["per_anno_composto"][a] for a in ANNI)
        p = {"p1_composto_e_3_anni": bool(m["rendimento_composto"] > f["rendimento_composto"] and anni >= 3),
             "p2_sharpe": bool(m["sharpe_365"] >= f["sharpe_365"]),
             "p3_discesa": bool(m["discesa_con_chiusure_orarie"] >= f["discesa_con_chiusure_orarie"] - 0.03),
             "p4_anni_positivi": bool(all(m["per_anno_composto"][a] > 0 for a in ANNI)),
             "p5_differenza": bool(dif["lettura"] == "supera"),
             "p6_esame": bool(c["in_vigore"]["esito"] == "PROMETTENTE")}
        punti[n] = p | {"anni_in_cui_batte_F5": int(anni), "passa": all(p.values()), "differenza": dif, "esame": c}
        prove.registra(ID, n, parm[n], SCALA, len(giorni), m | {"punti": p, "differenza": dif, "esame_in_vigore": c["in_vigore"]},
                       "promettente" if punti[n]["passa"] else "non promettente", seme=SEME, commit=cm)

    btc = list(cx["pan"]["simboli"]).index("BTCUSDT")
    rb = cx["ps"]["R"][R_, btc]
    cl = t302.classi(rb)
    tabella, dieci = {}, {}
    for n in ("F5", *calcolate):
        wk, d = ser[n]["wk"], ser[n]["d"]
        tabella[n] = {c: {"settimane": int(s.sum()), "media": float(wk[s].mean()), "mediana": float(np.median(wk[s])), "quota_in_guadagno": float((wk[s] > 0).mean()),
                          "lato_comprato_media_senza_stop": float(d["long"].to_numpy()[s].mean()),
                          "lato_venduto_media_senza_stop": float(d["short"].to_numpy()[s].mean())} for c, s in zip(t302.CLASSI, cl)}
        tabella[n]["somma_4_anni_lati_senza_stop"] = {"comprato": float(d["long"].sum()), "venduto": float(d["short"].sum())}
    for n in calcolate:
        diff = ser[n]["wk"] - ser["F5"]["wk"]
        dieci[n] = [{"lunedi": t302.data(lun[k]), "btc": float(rb[k]), n: float(ser[n]["wk"][k]), "F5": float(ser["F5"]["wk"][k]), "differenza": float(diff[k])}
                    for k in np.argsort(-np.abs(diff))[:10]]
    out = {"commit": cm, "misure": {n: ser[n]["m"] for n in ser}, "punti": punti, "per_classe_btc": tabella, "dieci_settimane": dieci,
           "esame_conto": {k: ex["in_vigore"][k] for k in ("serie", "famiglie", "in_v")}, "secondi": round(time.time() - t0)}
    (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, default=d275.conv))
    for n in ("F5", *calcolate):
        m = ser[n]["m"]
        print(f"{n:5s} comp {m['rendimento_composto']:+8.2f} anni " + " ".join(f"{m['per_anno_composto'][a]:+.2f}" for a in ANNI) +
              f" sh {m['sharpe_365']:.3f} disc {m['discesa_con_chiusure_orarie']:.3f} peggio {m['giorno_peggiore']:.3f} g45 {m['giorni_sotto_-4,5%']} stop {m['stop_scatti']} giri {m['giri_anno']:.1f}")
    for n, p in punti.items():
        e, q = p["esame"]["in_vigore"], p["differenza"]
        print(n, "punti", "".join(str(int(v)) for k, v in p.items() if k.startswith("p") and k[1].isdigit()), "anni>F5", p["anni_in_cui_batte_F5"],
              f"D {q['D']:+.3f} err {q['errore']:.3f} {q['lettura']}", "prob", round(e["probabilita"], 3), "t", round(e["t"], 2))
    print("secondi", out["secondi"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
