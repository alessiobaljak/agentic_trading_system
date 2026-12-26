"""Prova 302 (TRECENTODUESIMA.md con la sezione «Chiuso prima del calcolo», commit b25e8e8): il filtro della tendenza di F5 applicato a un
lato solo. SQ-V solo sul venduto, SQ-C solo sul comprato, SQ-F solo sul venduto e solo con la salita forte. Riferimenti F5 (senza tetto) e
F5TB (tendenza sui due lati, tetto 50%); «F5 col solo tetto» è di servizio per la scomposizione. Motore orario, stop, spese e funding delle
prove 296-297, importati e non modificati. Solo il periodo di sviluppo (research/src/vault.py).

Uso (dalla radice del repo):  python3 -m research.programma7.trecentoduesima
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentonovantaseiesima as d296
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import duecentottantaduesima as d282
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentoduesima"
ID = "trecentoduesima"
SEME = 0
MM = 1.5
TETTO = 0.50
SOGLIA_Z = 1.0
SCALA = "settimanale con candele a 1 ora, stop orario"
PERIODO = "2021-01-04..2024-12-29"
VARIANTI = ("SQ-V", "SQ-C", "SQ-F")
RIFERIMENTI = ("F5", "F5TB", "F5tetto")
ORDINE_PROPOSTA = ("SQ-V", "SQ-F", "SQ-C")
ANNI = (2021, 2022, 2023, 2024)
CLASSI = ("BTC oltre +5%", "BTC da 0 a +5%", "BTC da -5% a 0", "BTC sotto -5%")


def pesi(cx):
    """I pesi dei sei libri (dopo il tetto, tranne F5) e quelli prima del tetto; z di SQ-F."""
    pan, lun, sig, W = cx["pan"], cx["lun"], cx["sig_s"], cx["W5"]
    C = np.asarray(pan["close"], float)
    T1 = d278.tendenze278(pan, lun)["T1"]
    with np.errstate(all="ignore"):
        z = np.where((lun - 21 >= 0)[:, None], (C[np.maximum(lun - 1, 0)] / C[np.maximum(lun - 21, 0)] - 1) / (sig * math.sqrt(20)), np.nan)
    forte = np.where(np.isfinite(z) & (z >= SOGLIA_Z), 1, 0).astype(np.int8)
    WT = d275.pesi_sm(W, sig, T1, "s")[0]
    WF = d275.pesi_sm(W, sig, forte, "s")[0]
    pre = {"SQ-V": np.where(W < 0, WT, W), "SQ-C": np.where(W > 0, WT, W), "SQ-F": np.where(W < 0, WF, W), "F5TB": WT, "F5tetto": W}
    fin = {"F5": W}
    contanti = {}
    for k, v in pre.items():
        fin[k], contanti[k] = d282.tetto(v, TETTO)
    return fin, pre, T1, forte, contanti


def parita_e_cancello(cx, fin, pre, T1, forte):
    from bot.portafoglio import f5
    W, sig, r0 = cx["W5"], cx["sig_s"], cx["r0"]
    R = slice(r0, r0 + 208)
    nomi = list(cx["pan"]["simboli"])
    pos = {n: i for i, n in enumerate(nomi)}
    scarti = {k: 0.0 for k in ("SQ-V", "SQ-C", "SQ-F", "F5TB", "F5tetto")}
    for k in range(r0, r0 + 208):
        nz = np.flatnonzero(W[k])
        p0 = {nomi[i]: float(W[k, i]) for i in nz}
        s = {nomi[i]: float(sig[k, i]) for i in nz}
        t = {nomi[i]: int(T1[k, i]) for i in nz}
        fz = {nomi[i]: int(forte[k, i]) for i in nz}
        lato = {"SQ-V": {a: b for a, b in t.items() if p0[a] < 0}, "SQ-C": {a: b for a, b in t.items() if p0[a] > 0},
                "SQ-F": {a: b for a, b in fz.items() if p0[a] < 0}, "F5TB": t, "F5tetto": {}}
        for n, td in lato.items():
            p = f5.tetto_per_moneta(f5.filtro_tendenza(p0, s, td, "s")[0], TETTO, MM)[0]
            v = np.zeros(len(nomi))
            for a, b in p.items():
                v[pos[a]] = b
            scarti[n] = max(scarti[n], float(np.abs(v - fin[n][k]).max()))
    scarti["V+C-F5_contro_due_lati_prima_del_tetto"] = float(np.abs(pre["SQ-V"] + pre["SQ-C"] - W - pre["F5TB"])[R].max())
    canc = {}
    for n in VARIANTI:
        tolte = ((W != 0) & (pre[n] == 0))[R]
        canc[n] = {"lunedi_diversi_da_F5TB": int((np.abs(fin[n] - fin["F5TB"])[R].max(axis=1) > 1e-9).sum()),
                   "monete_settimana_tolte": int(tolte.sum()), "settimane_con_tolte": int(tolte.any(axis=1).sum())}
        canc[n]["passa"] = bool(canc[n]["lunedi_diversi_da_F5TB"] >= 100 and (n != "SQ-F" or (tolte.sum() >= 60 and canc[n]["settimane_con_tolte"] >= 40)))
    return scarti, canc


def controllo_dati(cx):
    """Nel periodo: giorni del pannello, chiusure di BTC, funding, giorni senza nessuna moneta."""
    pan = cx["pan"]
    g = cx["giorni"]
    i = g - pan["t0"]
    C = np.asarray(pan["close"], float)[i]
    btc = list(pan["simboli"]).index("BTCUSDT")
    n = np.isfinite(C).sum(axis=1)
    out = {"giorni": int(len(g)), "righe_pannello": int(len(pan["close"])), "giorni_btc_senza_chiusura": int((~np.isfinite(C[:, btc])).sum()),
           "monete_al_giorno_min": int(n.min()), "monete_al_giorno_mediana": int(np.median(n)),
           "giorni_btc_senza_funding": int((np.asarray(pan["funding"])[i, btc] == 0).sum()),
           "ultimo_giorno_del_pannello": int(pan["t0"] + len(pan["close"]) - 1)}
    out["regge"] = bool(out["giorni"] == 1456 and out["giorni_btc_senza_chiusura"] == 0 and out["monete_al_giorno_min"] >= 30 and out["ultimo_giorno_del_pannello"] <= vault.GIORNO_FINE)
    return out


def con_i_file_di_prima():
    """Controllo (backlog P60): F5 e F5TB senza i file orari scaricati dal 24 dicembre 2026 devono ridare le serie salvate il 23 dicembre.
    Il caricatore non si modifica: la lettura dei file mensili da 1 ora si sostituisce in memoria per questo solo controllo e poi si rimette."""
    import datetime as dt
    from research.programma5.strumenti import motore5 as m5
    from research.programma6 import quarta as qa
    soglia = dt.datetime(2026, 12, 24, 7, 0, tzinfo=dt.timezone.utc).timestamp()
    originale = qa.ore
    tolti = set()

    def ore_di_prima(simbolo):
        tutti = sorted((qa.DATI / simbolo / "ore").glob("*.zip"))
        file = [f for f in tutti if f.stat().st_mtime < soglia]
        tolti.update((simbolo, f.name) for f in tutti if f.stat().st_mtime >= soglia)
        if not file:
            return pd.DataFrame()
        df = pd.concat([m5._csv_da_zip(f, m5.KLINE) for f in file], ignore_index=True)
        df["ora"] = m5._ms(df["open_time"]) // 3_600_000
        df = df.drop_duplicates("ora", keep="last").set_index("ora").sort_index()[["open", "high", "low", "close"]].astype(float)
        return df.reindex(np.arange(df.index.min(), df.index.max() + 1))

    qa.ore = ore_di_prima
    try:
        cx = d296.contesto()
        out = {}
        for n, W in (("F5", cx["W5"]), ("F5TB", pesi(cx)[0]["F5TB"])):
            s, m, rg = d296.corsa(cx, "lunedi", W)
            out[n] = (s, m, rg)
    finally:
        qa.ore = originale
    return out, {"file_tolti": len(tolti), "monete": len({a for a, _ in tolti})}


def conto_senza_stop(cx, W):
    """`terza.conto` di 300% x W fino all'ultima settimana del periodo: giro, guadagno dei due lati (spese a mercato)."""
    from research.programma6 import terza as te
    r0 = cx["r0"]
    d = te.conto(W[:r0 + 208] * MM, cx["ctx5"]["R"][:r0 + 208], cx["ctx5"]["F"][:r0 + 208], cx["costo"])
    return d.iloc[r0:].reset_index(drop=True)


def giri(cx, W, d, eventi):
    """Giri all'anno: |nuovo - lasciato correre| nelle settimane in mercato; alla riapertura Σ|w|; alla chiusura da stop Σ|w| di inizio settimana."""
    r0 = cx["r0"]
    lun = cx["ps"]["lunedi"][r0:r0 + 208]
    lordo = np.abs(W[r0:r0 + 208] * MM).sum(axis=1)
    g = d["giro"].to_numpy().copy()
    chiusure = 0.0
    for e in eventi:
        k = int(np.searchsorted(lun, e["giorno"], side="right") - 1)
        rip = int(e["riparte_periodo"])
        chiusure += lordo[k]
        g[k + 1:min(rip, 208)] = 0.0
        if rip < 208:
            g[rip] = lordo[rip]
    return float((g.sum() + chiusure) / 4)


def settimane(E):
    e = np.concatenate([[1.0], E])
    return e[7::7] / e[:-7:7] - 1


def top5(wk):
    lr = np.log1p(wk)
    return float(np.sort(lr)[::-1][:5].sum() / lr.sum())


def data(g):
    return str(pd.Timestamp(int(g) * 86400, unit="s").date())


def classi(r):
    return [r > 0.05, (r >= 0) & (r <= 0.05), (r >= -0.05) & (r < 0), r < -0.05]


def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = d275.commit()
    cx = d296.contesto()
    r0, giorni = cx["r0"], cx["giorni"]
    lun = cx["ps"]["lunedi"][r0:r0 + 208].astype(np.int64)

    dati = controllo_dati(cx)
    (RIS / "controllo_dati.json").write_text(json.dumps(dati, indent=1))
    if not dati["regge"]:
        print("CONTROLLO DEI DATI NON PASSA: mi fermo", dati)
        return 1
    fin, pre, T1, forte, contanti = pesi(cx)
    par, canc = parita_e_cancello(cx, fin, pre, T1, forte)
    (RIS / "parita_cancello0.json").write_text(json.dumps({"parita": par, "cancello0": canc}, indent=1))
    ok = max(par.values()) <= 1e-12
    prove.registra(ID, "controllo_parita", {"controllo": "pesi contro funzioni del bot", "soglia": 1e-12}, SCALA, 208, par, "regge" if ok else "NON regge",
                   note="controllo, non variante", seme=SEME, commit=cm)
    if not ok:
        print("PARITA' NON PASSA: mi fermo", par)
        return 1

    # ------------------------------------------------ riferimenti e cancelli di F5 e F5TB
    ser = {}

    def calcola(n):
        s, m, rg = d296.corsa(cx, "lunedi", fin[n])
        d = conto_senza_stop(cx, fin[n])
        wk = settimane(s["E"])
        vault.controlla_serie(pd.Series(wk, index=lun), "settimane")
        m |= {"giri_anno": giri(cx, fin[n], d, s["eventi"]), "quota_log_5_migliori": top5(wk),
              "giorni_sotto_-4,5%": int((rg <= -0.045).sum()), "settimane_ferme": int((wk == 0).sum()),
              "stop": [(data(e["giorno"]), e["ora"]) for e in s["eventi"]],
              "monete_comprate_media": float((fin[n][r0:r0 + 208] > 0).sum(axis=1).mean()),
              "monete_vendute_media": float((fin[n][r0:r0 + 208] < 0).sum(axis=1).mean()),
              "contanti_medi_somma_lati": float(contanti[n][r0:r0 + 208].sum(axis=1).mean()) if n in contanti else 0.0}
        ser[n] = {"s": s, "m": m, "rg": rg, "wk": wk, "d": d}
        pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_{n}.csv.gz", index=False)

    for n in RIFERIMENTI:
        calcola(n)
    rif = pd.read_csv(d296.BASI["lunedi"][1])
    assert (rif["giorno"].to_numpy() == giorni).all()
    b282 = json.loads((d282.RIS / "tabella.json").read_text())["riferimenti_orario"]["B_ora"]
    d297 = pd.concat([pd.read_csv(QUI / "risultati_duecentonovantasettesima" / f"serie_parte_{i}.csv.gz", index_col="giorno") for i in (1, 2, 3)], axis=1)
    col = d296.nome("lunedi", *d296.USATA) + "_T20"
    ctl = {"F5_contro_base_F5_278": float(np.abs(ser["F5"]["s"]["E"] / rif["capitale_fine_giorno"].to_numpy() - 1).max()),
           "F5TB_composto_contro_282B_orario": float(abs((1 + ser["F5TB"]["m"]["rendimento_composto"]) / (1 + b282["rendimento_composto"]) - 1)),
           "F5TB_contro_serie_297_rendimenti": float(np.abs(ser["F5TB"]["rg"] - d297[col].to_numpy()).max())}
    # Con i file completati il 24 dicembre (P60) l'identità alle serie salvate non si può chiedere (come nella prova 300): si chiede
    # l'identità senza quei file, e con i file di oggi la sola differenza finale sotto lo 0,2%.
    vecchi, tolti = con_i_file_di_prima()
    ctl |= {"senza_i_file_nuovi_F5_contro_base_F5_278": float(np.abs(vecchi["F5"][0]["E"] / rif["capitale_fine_giorno"].to_numpy() - 1).max()),
            "senza_i_file_nuovi_F5TB_contro_serie_297": float(np.abs(vecchi["F5TB"][2] - d297[col].to_numpy()).max()),
            "F5_differenza_finale_con_i_file_di_oggi": float(abs(ser["F5"]["s"]["E"][-1] / rif["capitale_fine_giorno"].to_numpy()[-1] - 1)),
            "file_orari_nuovi": tolti, "monete_settimana_senza_candele_oggi_F5": ser["F5"]["m"]["senza_candele"].get("coppie"),
            "monete_settimana_senza_candele_prima_F5": vecchi["F5"][1]["senza_candele"].get("coppie")}
    reg = bool(ctl["senza_i_file_nuovi_F5_contro_base_F5_278"] < 1e-9 and ctl["senza_i_file_nuovi_F5TB_contro_serie_297"] < 1e-9
               and ctl["F5_differenza_finale_con_i_file_di_oggi"] < 2e-3 and ctl["F5TB_composto_contro_282B_orario"] < 2e-3)
    (RIS / "cancelli_basi.json").write_text(json.dumps(ctl | {"regge": reg}, indent=1))
    prove.registra(ID, "controllo_basi_con_file_orari_P60", {"controllo": "identita' senza i file orari del 24 dicembre; con i file di oggi differenza finale", "soglia_identita": 1e-9, "soglia_finale": 0.002}, SCALA, len(giorni), ctl,
                   "regge" if reg else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
    if not reg:
        print("CANCELLI DELLE BASI NON PASSANO: mi fermo", ctl)
        return 1
    for n in RIFERIMENTI:
        prove.registra(ID, n, {"strategia": n, "m": MM, "stop": 0.35, "periodo": PERIODO}, SCALA, len(giorni), ser[n]["m"], "riferimento",
                       note="di servizio per la scomposizione, non variante" if n == "F5tetto" else "riferimento, non variante", seme=SEME, commit=cm)

    # ------------------------------------------------ le 3 varianti
    parm = {n: {"variante": n, "lato_filtrato": {"SQ-V": "venduto", "SQ-C": "comprato", "SQ-F": "venduto"}[n],
                "criterio": "z >= 1 (rendimento 20 giorni / vol 30 giorni x radice di 20)" if n == "SQ-F" else "T1_s",
                "tetto": TETTO, "min_lato": d275.MIN_LATO, "m": MM, "stop": 0.35, "stop_controllo": "ora", "periodo": PERIODO} for n in VARIANTI}
    for n in VARIANTI:
        if not canc[n]["passa"]:
            prove.registra(ID, n, parm[n], SCALA, 0, canc[n], "ferma al cancello 0", seme=SEME, commit=cm)
            continue
        try:
            calcola(n)
        except Exception as e:  # anche fallita si registra
            prove.registra(ID, n, parm[n], SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            print(f"ERRORE {n}: {e!r}", flush=True)
    calcolate = [n for n in VARIANTI if n in ser]

    # ------------------------------------------------ esame
    nuove = {f"{n}_302": pd.Series(ser[n]["wk"], index=lun) for n in calcolate}
    cand = {f"{n}_302": {**te.numeri_settimana(nuove[f"{n}_302"]), "annuo": ser[n]["m"]["rendimento_composto"], "per_anno": ser[n]["m"]["per_anno_composto"]}
            for n in calcolate}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=d275.conv))
    tb, f5m = ser["F5TB"]["m"], ser["F5"]["m"]
    punti = {}
    for n in calcolate:
        m = ser[n]["m"]
        c = ex["candidate"][f"{n}_302"]
        anni_v = sum(m["per_anno_composto"][a] > f5m["per_anno_composto"][a] for a in ANNI)
        p = {"p1_composto_o_90_con_meno_giri": bool(m["rendimento_composto"] > tb["rendimento_composto"] or
                                                   (m["rendimento_composto"] >= 0.9 * tb["rendimento_composto"] and m["giri_anno"] < tb["giri_anno"])),
             "p2_sharpe": bool(m["sharpe_365"] >= tb["sharpe_365"] - 0.05 and m["sharpe_365"] > f5m["sharpe_365"]),
             "p3_discesa": bool(m["discesa_con_chiusure_orarie"] >= tb["discesa_con_chiusure_orarie"] - 0.03),
             "p4_anni": bool(anni_v >= 3 and all(m["per_anno_composto"][a] > 0 for a in ANNI)),
             "p5_5_settimane": bool(m["quota_log_5_migliori"] < tb["quota_log_5_migliori"]),
             "p6_esame": bool(c["in_vigore"]["esito"] == "PROMETTENTE")}
        punti[n] = p | {"anni_in_cui_batte_F5": int(anni_v), "passa": all(p.values()), "esame": c}
        prove.registra(ID, n, parm[n], SCALA, len(giorni), m | {"punti": p, "esame_in_vigore": c["in_vigore"]},
                       "promettente" if punti[n]["passa"] else "non promettente", seme=SEME, commit=cm)
    proposta = next((n for n in ORDINE_PROPOSTA if n in punti and punti[n]["passa"]), None)

    # ------------------------------------------------ scomposizione
    anno_s = pd.to_datetime(lun * 86400, unit="s").year.to_numpy()
    scomp = {}
    for nome_rif in ("F5tetto", "F5"):
        dv, dc, dt_ = (ser[k]["wk"] - ser[nome_rif]["wk"] for k in ("SQ-V", "SQ-C", "F5TB"))
        inter = dt_ - dv - dc

        def riga(sel):
            return {"V_meno_rif": float(dv[sel].sum()), "C_meno_rif": float(dc[sel].sum()), "F5TB_meno_rif": float(dt_[sel].sum()),
                    "interazione": float(inter[sel].sum())}
        scomp[nome_rif] = {"somma_4_anni": riga(np.ones(208, bool)), "per_anno": {int(a): riga(anno_s == a) for a in ANNI},
                           "media_annua": {k: v / 4 for k, v in riga(np.ones(208, bool)).items()},
                           "interazione_massima_assoluta_settimana": float(np.abs(inter).max())}

    # ------------------------------------------------ tabelle descrittive
    btc = list(cx["pan"]["simboli"]).index("BTCUSDT")
    rb = cx["ps"]["R"][r0:r0 + 208, btc]
    assert np.isfinite(rb).all()
    cl = classi(rb)
    tabella = {}
    for n in ("F5", "F5TB", *calcolate):
        wk, d = ser[n]["wk"], ser[n]["d"]
        tabella[n] = {c: {"settimane": int(s.sum()), "media": float(wk[s].mean()), "mediana": float(np.median(wk[s])), "quota_in_guadagno": float((wk[s] > 0).mean()),
                          "lato_comprato_media_senza_stop": float(d["long"].to_numpy()[s].mean()),
                          "lato_venduto_media_senza_stop": float(d["short"].to_numpy()[s].mean())} for c, s in zip(CLASSI, cl)}
    dieci = []
    if "SQ-V" in ser:
        diff = ser["SQ-V"]["wk"] - ser["F5TB"]["wk"]
        for k in np.argsort(-np.abs(diff))[:10]:
            dieci.append({"lunedi": data(lun[k]), "btc": float(rb[k]), "SQ-V": float(ser["SQ-V"]["wk"][k]), "F5TB": float(ser["F5TB"]["wk"][k]),
                          "F5": float(ser["F5"]["wk"][k]), "differenza": float(diff[k])})
    out = {"commit": cm, "misure": {n: ser[n]["m"] for n in ser}, "punti": punti, "proposta": proposta, "scomposizione": scomp,
           "per_classe_btc": tabella, "dieci_settimane_V_contro_F5TB": dieci,
           "esame_conto": {k: ex["in_vigore"][k] for k in ("serie", "famiglie", "in_v", "deviazione_v")}, "secondi": round(time.time() - t0)}
    (RIS / "riepilogo.json").write_text(json.dumps(out, indent=1, default=d275.conv))
    for n in ("F5", "F5TB", "F5tetto", *calcolate):
        m = ser[n]["m"]
        print(f"{n:8s} comp {m['rendimento_composto']:+8.2f} anni " + " ".join(f"{m['per_anno_composto'][a]:+.2f}" for a in ANNI) +
              f" sh {m['sharpe_365']:.3f} disc {m['discesa_con_chiusure_orarie']:.3f} q5 {m['quota_log_5_migliori']:.3f} giri {m['giri_anno']:.1f} stop {m['stop_scatti']}")
    for n, p in punti.items():
        e = p["esame"]["in_vigore"]
        print(n, "punti", "".join(str(int(v)) for k, v in p.items() if k.startswith("p") and k[1].isdigit()), "anni>F5", p["anni_in_cui_batte_F5"],
              "esame", e["esito"], {k: round(e[k], 3) for k in ("probabilita", "t") if k in e})
    print("proposta:", proposta, "| secondi", out["secondi"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
