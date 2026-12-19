"""Prova 264 (DUECENTOSESSANTAQUATTRESIMA.md, regole 68ffaa0): il funding fra Binance e Bybit preso senza rischio di prezzo.
Per ogni lunedi' d7 = media dei 7 giorni prima di (funding Bybit - funding Binance); A = 10 coppie con |d7| piu' grande (gamba 15%), B = 20 (7,5%).
Dove il funding e' piu' alto si vende, dove e' piu' basso si compra. Tenuta fino al lunedi' dopo; la coppia uguale resta.
Solo file Bybit 2020-2024 e pannello di sviluppo. Uso: python3 -m research.programma7.duecentosessantaquattresima
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosessantaquattresima"
BYBIT = QUI.parent.parent / "ops" / "results" / "bybit"
ID = "duecentosessantaquattresima"
SEME = 264
ANNI = (2020, 2021, 2022, 2023, 2024)
MAKER = 0.0002                       # a limite, tutte e due le borse (regole: 0,02%)
TAKER_N, TAKER_B = 0.0005, 0.00055    # solo per il confronto a mercato
VARIANTI = {"A": (10, 0.15), "B": (20, 0.075)}
ULTIMO_GIORNO = 20086                 # domenica 29 dicembre 2024


def carica_bybit(pan, anni=ANNI):
    simboli = pan["simboli"]
    col = {s: j for j, s in enumerate(simboli)}
    t0, T, S = int(pan["t0"]), pan["close"].shape[0], len(simboli)
    FB = np.zeros((T, S))
    NF = np.zeros((T, S), int)
    OB = np.full((T, S), np.nan)
    CB = np.full((T, S), np.nan)
    for a in anni:
        d = pd.read_csv(BYBIT / f"funding_{a}.csv.gz")
        d = d[(d["ts"] > 0) & d["simbolo"].isin(col)]
        g = (d["ts"].to_numpy() // 86400000).astype(np.int64) - t0
        j = d["simbolo"].map(col).to_numpy()
        ok = (g >= 0) & (g < T)
        np.add.at(FB, (g[ok], j[ok]), d["tasso"].to_numpy()[ok])
        np.add.at(NF, (g[ok], j[ok]), 1)
        c = pd.read_csv(BYBIT / f"candele_{a}.csv.gz")
        c = c[(c["ts"] > 0) & c["simbolo"].isin(col)]
        g = (c["ts"].to_numpy() // 86400000).astype(np.int64) - t0
        j = c["simbolo"].map(col).to_numpy()
        ok = (g >= 0) & (g < T)
        OB[g[ok], j[ok]] = c["apertura"].to_numpy()[ok]
        CB[g[ok], j[ok]] = c["chiusura"].to_numpy()[ok]
    nxt = np.vstack([OB[1:], np.full((1, S), np.nan)])
    usc = np.where(np.isfinite(nxt), nxt, CB)
    with np.errstate(all="ignore"):
        RB = usc / OB - 1
    RB[~np.isfinite(RB)] = np.nan
    return FB, NF > 0, RB


def motore(pan, ps, FB, FBok, RB, nome, da=18630, ultimo=ULTIMO_GIORNO):
    from research.programma5.strumenti import motore5 as m5
    from research.programma6 import seconda as sc
    n_coppie, w_gamba = VARIANTI[nome]
    t0 = int(pan["t0"])
    simboli = pan["simboli"]
    S = len(simboli)
    scarto = np.array([m5.scarto(s) for s in simboli])
    cN = MAKER + scarto
    cB = MAKER + scarto
    FN = pan["funding"]
    RN = sc.rendimenti(pan)
    RNok = np.isfinite(pan["open"])
    lun_all = ps["lunedi"]
    lun = lun_all[(lun_all >= da) & (lun_all + 6 <= ultimo)]       # 18630 = 4 gennaio 2021 (come F5)
    U = {int(l): ps["U"][k] for k, l in enumerate(lun_all)}
    posN = np.zeros(S)
    posB = np.zeros(S)
    E = 1.0
    righe, giorni_r, giorni_E = [], [], []
    for l in lun:
        i = int(l) - t0
        sl = slice(i - 7, i)
        dok = FBok[sl].all(axis=0) & np.isfinite(FN[sl]).all(axis=0)
        d7 = np.where(dok, (FB[sl] - np.nan_to_num(FN[sl])).mean(axis=0), np.nan)
        sw = slice(i, i + 7)
        RBs = np.nan_to_num(RB[sw])
        ok = dok & U[int(l)] & np.isfinite(RB[sw]).all(axis=0) & RNok[sw].all(axis=0)
        cand = np.flatnonzero(ok)
        scelte = cand[np.argsort(-np.abs(d7[cand]), kind="stable")[:n_coppie]]
        s = np.sign(d7[scelte])
        scelte, s = scelte[s != 0], s[s != 0]
        nP, nB = np.zeros(S), np.zeros(S)
        nP[scelte] = w_gamba * s            # s=+1: Bybit piu' alto -> vendo Bybit, compro Binance
        nB[scelte] = -w_gamba * s
        spese = float((np.abs(nP - posN) * cN).sum() + (np.abs(nB - posB) * cB).sum())
        spese_mercato = float((np.abs(nP - posN) * (TAKER_N + scarto)).sum() + (np.abs(nB - posB) * (TAKER_B + scarto)).sum())
        posN, posB = nP, nB
        # guadagno giorno per giorno, pesi fissi: gamba Binance lunga w*RN, gamba Bybit corta -w*RB; funding: Binance paga w*FN, Bybit incassa w*FB
        pn = (posN[None, :] * (RN[sw] - FN[sw])).sum(axis=1) if len(scelte) else np.zeros(7)
        pb = (posB[None, :] * (RBs - FB[sw])).sum(axis=1) if len(scelte) else np.zeros(7)
        pnl = pn + pb                       # frazione del conto di inizio settimana
        prezzo = float((posN[None, :] * RN[sw]).sum() + (posB[None, :] * RBs).sum()) if len(scelte) else 0.0
        fund = float((pnl.sum()) - prezzo) if len(scelte) else 0.0
        pnl[0] -= spese
        E0 = E
        path = E0 * (1 + np.cumsum(pnl))
        prec = np.concatenate([[E0], path[:-1]])
        giorni_r.extend((path / prec - 1).tolist())
        giorni_E.extend(path.tolist())
        E = float(path[-1])
        righe.append({"lunedi": int(l), "netto": E / E0 - 1, "spese": spese, "spese_mercato": spese_mercato, "prezzo": prezzo, "funding": fund,
                      "coppie": len(scelte), "d7_assoluto_medio": float(np.abs(d7[scelte]).mean()) if len(scelte) else 0.0,
                      "d7_assoluto_minimo": float(np.abs(d7[scelte]).min()) if len(scelte) else 0.0,
                      "candidate": len(cand)})
    df = pd.DataFrame(righe).set_index("lunedi")
    gg = np.repeat(lun, 7) + np.tile(np.arange(7), len(lun))
    dr = pd.DataFrame({"giorno": gg, "rendimento": giorni_r, "capitale": giorni_E})
    return df, dr


def misure(df, dr):
    rg = dr["rendimento"].to_numpy()
    cap = dr["capitale"].to_numpy()
    anno = pd.to_datetime(dr["giorno"].to_numpy() * 86400, unit="s").year.to_numpy()
    cap_all = np.concatenate([[1.0], cap])
    sd = rg.std(ddof=1)
    dd = float((cap_all / np.maximum.accumulate(cap_all) - 1).min())
    return {"settimane": int(len(df)), "giorni": int(len(rg)), "rendimento_composto": float(cap[-1] - 1),
            "guadagno_annuo_composto": float(cap[-1] ** (365 / len(rg)) - 1), "sharpe_365": float(rg.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0,
            "discesa": dd, "per_anno_composto": {int(a): float(np.prod(1 + rg[anno == a]) - 1) for a in sorted(set(anno))},
            "coppie_medie": float(df["coppie"].mean()), "coppie_minime": int(df["coppie"].min()), "coppie_massime": int(df["coppie"].max()),
            "settimane_senza_coppie": int((df["coppie"] == 0).sum()),
            "spese_medie_settimana": float(df["spese"].mean()), "spese_annue_punti": float(df["spese"].mean() * 52),
            "funding_annuo_punti": float(df["funding"].mean() * 52), "prezzo_annuo_punti": float(df["prezzo"].mean() * 52),
            "prezzo_sd_settimana": float(df["prezzo"].std()), "d7_assoluto_medio": float(df.loc[df.coppie > 0, "d7_assoluto_medio"].mean())}


def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.src import prove, vault
    t0 = time.time()
    cm = prove._commit()
    RIS.mkdir(exist_ok=True)
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    FB, FBok, RB = carica_bybit(pan)
    print(f"[dati] {time.time() - t0:.0f}s; monete Bybit con funding: {int(FBok.any(axis=0).sum())}; binance funding NaN: {int(np.isnan(pan['funding']).sum())}", flush=True)
    F5 = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)
    res, serie, dfs = {}, {}, {}
    for v in ("A", "B"):
        parm = {"variante": v, "coppie": VARIANTI[v][0], "gamba": VARIANTI[v][1], "esposizione_lorda": 3.0, "costi": "limite 0,02% + scarto, tutte e due le borse",
                "periodo": "2021-01-04..2024-12-29", "fonte": "Bybit funding e candele 2020-2024"}
        try:
            df, dr = motore(pan, ps, FB, FBok, RB, v)
            vault.controlla_serie(df["netto"], "settimane")
            vault.controlla_serie(pd.Series(dr["rendimento"].to_numpy(), index=dr["giorno"].to_numpy()), "giorni")
            m = misure(df, dr)
            f5 = F5.reindex(df.index)["netto"]
            m["correlazione_F5_settimane"] = float(df["netto"].corr(f5))
            m["settimane_F5_in_comune"] = int(f5.notna().sum())
            df.assign(F5=f5).to_csv(RIS / f"settimane_{v}.csv.gz")
            dr.to_csv(RIS / f"giorni_{v}.csv.gz", index=False)
            res[v], serie[v], dfs[v] = m, df["netto"], df
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, v, parm, "settimanale con conto giornaliero", 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            print("ERRORE", v, repr(e))
    nuove = {f"264 {v}": pd.Series(serie[v].to_numpy(), index=serie[v].index) for v in serie}
    cand = {f"264 {v}": {**te.numeri_settimana(nuove[f"264 {v}"]), "annuo": res[v]["guadagno_annuo_composto"], "per_anno": res[v]["per_anno_composto"]} for v in serie}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: x for k, x in ex.items() if k != "gruppi"}, indent=1, default=str))
    # soglia di |d7|: costo di un giro completo di una coppia (entra e esce, due gambe) per unita' di gamba, diviso i 7 giorni
    soglia = {"giro_completo_coppia_per_gamba_unitaria_scarto_0.02%": 4 * (MAKER + 0.0002), "d7_minimo_una_settimana_per_giorno": 4 * (MAKER + 0.0002) / 7,
              "d7_minimo_annuo_equivalente": 4 * (MAKER + 0.0002) / 7 * 365, "con_scarto_0.01%": 4 * (MAKER + 0.0001) / 7,
              "a_mercato_scarto_0.02%": (2 * (TAKER_N + 0.0002) + 2 * (TAKER_B + 0.0002)) / 7}
    for v in res:
        d = dfs[v]
        w = VARIANTI[v][1]
        soglia[f"{v}_spese_settimana_osservate_per_gamba_unitaria"] = float(d["spese"].sum() / (d["coppie"].replace(0, np.nan) * 2 * w).sum() * 1) if d["coppie"].sum() else None
        soglia[f"{v}_d7_assoluto_medio_scelto"] = res[v]["d7_assoluto_medio"]
        soglia[f"{v}_settimane_con_d7_minimo_sotto_soglia_una_settimana"] = float((d.loc[d.coppie > 0, "d7_assoluto_minimo"] < soglia["d7_minimo_una_settimana_per_giorno"]).mean())
    (RIS / "soglia_d7.json").write_text(json.dumps(soglia, indent=1, default=str))
    for v in res:
        iv = ex["candidate"][f"264 {v}"]["in_vigore"]
        anni_ok = all(x > 0 for x in res[v]["per_anno_composto"].values())
        esito = "promettente" if (iv["esito"] == "PROMETTENTE" and anni_ok and res[v]["discesa"] > -0.15) else "non promettente"
        riga = {**res[v], "esame": {k: iv[k] for k in ("esito", "probabilita", "t") if k in iv}, "esito_prova": esito}
        res[v]["esito_prova"] = esito
        res[v]["esame"] = riga["esame"]
        prove.registra(ID, v, {"variante": v, "coppie": VARIANTI[v][0], "gamba": VARIANTI[v][1], "esposizione_lorda": 3.0, "costi": "limite 0,02% + scarto, tutte e due le borse",
                               "periodo": "2021-01-04..2024-12-29", "fonte": "Bybit funding e candele 2020-2024"}, "settimanale con conto giornaliero",
                       res[v]["settimane"], riga, esito, seme=SEME, commit=cm)
    (RIS / "riepilogo.json").write_text(json.dumps({"risultati": res, "soglia": soglia}, indent=1, default=str))
    for v in res:
        m = res[v]
        print(v, {k: (round(x, 4) if isinstance(x, float) else x) for k, x in m.items() if k not in ("per_anno_composto", "esame")}, "\n  anni", {a: round(x, 4) for a, x in m["per_anno_composto"].items()}, m["esame"])
    print("soglia", {k: round(x, 6) if isinstance(x, float) else x for k, x in soglia.items()})
    print(f"[fine] {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
