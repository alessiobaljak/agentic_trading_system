"""Prova 323, passo 1: le misure delle strategie del paper, ognuna da sola, solo sul 2021-2024 (4 gennaio 2021 - 29 dicembre 2024).
Non sceglie niente e non calcola nessun conto insieme: rendimenti, discese, somiglianze, chi guadagna quando F5 e G1 perdono, quante
posizioni si annullano unendo i conti. Uso (dalla radice):  python3 -m research.insieme.misure_323"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import ventiquattresima  # noqa: F401
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import duecentottantaduesima as d282
from research.programma7.revisione_g1n import nucleo
from research.src import vault

QUI = Path(__file__).resolve().parent
P7, P6 = QUI.parent / "programma7", QUI.parent / "programma6"
PRIMO, FINE = 18631, 20087          # fine esclusa
GIORNI = np.arange(PRIMO, FINE)
SERIE = {"F5": "duecentottantaduesima/giorni_F5_R_minuto", "F5T": "duecentottantaduesima/giorni_F5T_A",
         "F5TC": "duecentottantaduesima/giorni_F5T_C", "F5TB": "duecentottantaduesima/giorni_F5T_B",
         "F5TL": "trecentoduesima/giorni_SQ-C", "G1": "duecentosettantacinquesima/base_G1_275",
         "G1T": "duecentosettantacinquesima/giorni_T1_s", "G1TM": "duecentosettantacinquesima/giorni_T1_m",
         "G11": "duecentosettantottesima/base_G11_278"}
SETTIMANALI = ("F5", "F5T", "F5TC", "F5TB", "F5TL")


def serie(percorso: str) -> pd.Series:
    d = pd.read_csv(P7 / f"risultati_{percorso}.csv.gz")
    g = d.columns[0]
    s = d[(d[g] >= PRIMO) & (d[g] < FINE)].set_index(g)["rendimento"].astype(float)
    assert np.array_equal(s.index.to_numpy(), GIORNI), percorso
    return s


def g1n() -> pd.Series:
    """Prova 229 (200%, senza stop) per 1,5 con lo stop a -35% a fine giornata, come la dashboard: e' una stima."""
    d = pd.read_csv(P7 / "risultati_duecentoventinovesima" / "giorni_strategie.csv.gz", index_col=0)
    r = 1.5 * d["G1N"].reindex(GIORNI)
    assert r.notna().all()
    e = picco = 1.0
    fuori, out = False, []
    for x in r:
        if fuori:
            out.append(0.0)
            fuori, picco = False, e
            continue
        e *= 1 + x
        out.append(x)
        picco = max(picco, e)
        fuori = e / picco - 1 <= -0.35
    return pd.Series(out, index=GIORNI)


def eventi() -> pd.Series:
    """Eventi N3 (prova 32) ed E4 (prova 26), 5% l'uno, al massimo 20 insieme, spalmati sui giorni; solo quelli finiti entro il 29/12/2024."""
    g = lambda s: (pd.to_datetime(s) - pd.Timestamp("1970-01-01")).dt.days
    n3 = pd.read_csv(P6 / "risultati_trentaduesima" / "eventi_N3B.csv")
    e4 = pd.read_csv(P6 / "risultati_ventiseiesima" / "eventi_E4.csv")
    op = pd.concat([pd.DataFrame({"da": g(n3["data"]), "n": np.ceil(n3["giorni"]).clip(1), "r": n3["r"]}),
                    pd.DataFrame({"da": g(e4["data"]) + 1, "n": 7, "r": e4["r7"]})]).dropna()
    op = op[(op["da"] >= PRIMO) & (op["da"] + op["n"] - 1 < FINE)].sort_values("da")
    r = pd.Series(0.0, index=GIORNI)
    aperti = pd.Series(0, index=range(PRIMO, FINE + 100))
    for da, n, x in op.itertuples(index=False):
        da, n = int(da), int(n)
        if aperti.get(da, 0) >= 20:
            continue
        aperti.loc[da:da + n - 1] += 1
        r.loc[da:da + n - 1] += 0.05 * x / n
    return r


def misura(r: pd.Series) -> dict:
    e = np.cumprod(1 + r.to_numpy())
    picco = np.maximum.accumulate(np.concatenate([[1.0], e]))[1:]
    anno = pd.to_datetime(r.index.to_numpy() * 86400, unit="s").year
    wk = (1 + r.to_numpy()).reshape(208, 7).prod(axis=1) - 1
    return {"annuo": float(e[-1] ** (365 / len(e)) - 1), "discesa": float((e / picco - 1).min()), "sharpe": float(r.mean() / r.std() * np.sqrt(365)),
            "giorno_peggiore": float(r.min()), "settimana_peggiore": float(wk.min()),
            "anni": {int(a): float((1 + r[anno == a]).prod() - 1) for a in (2021, 2022, 2023, 2024)}}


def posizioni(cx):
    """Le posizioni volute di ogni strategia in % del conto, giorno per giorno (300%); le settimanali derivano col prezzo nella settimana."""
    pan, ps, idx, sig, sig_s = cx["pan"], cx["ps"], cx["idx"], cx["sig"], None
    lun = ps["lunedi"] - pan["t0"]
    from research.programma6 import ottava as ot
    sig_s = ot.sigma_30(pan, lun)
    T1g, T1s = d278.tendenze278(pan, idx)["T1"], d278.tendenze278(pan, lun)["T1"]
    W1, W11, W5 = cx["W"]["G1"], cx["W"]["G11"], cx["W5"]
    F5T = d275.pesi_sm(W5, sig_s, T1s, "s")[0]
    sett = {"F5": W5, "F5T": F5T, "F5TC": d282.tetto(F5T, 0.30)[0], "F5TB": d282.tetto(F5T, 0.50)[0],
            "F5TL": d282.tetto(np.where(W5 > 0, F5T, W5), 0.50)[0]}
    gior = {"G1": W1, "G1T": d275.pesi_sm(W1, sig, T1g, "s")[0], "G1TM": d275.pesi_sm(W1, sig, T1g, "m")[0], "G11": W11,
            "G1N": nucleo.pesi(pan, idx, cx["Ud"])[1]}
    R = np.nan_to_num(cx["R"])
    k_sett = np.searchsorted(ps["lunedi"], GIORNI, side="right") - 1
    out = {n: 1.5 * W for n, W in gior.items()}
    for n, W in sett.items():
        P = np.zeros((len(GIORNI), W.shape[1]))
        for d in range(len(GIORNI)):
            if d == 0 or k_sett[d] != k_sett[d - 1]:
                P[d] = 1.5 * W[k_sett[d]]
            else:
                P[d] = P[d - 1] * (1 + R[d - 1]) / (1 + float(P[d - 1] @ R[d - 1]))
        out[n] = P
    return out


def spese_e_giro(P, R, costo):
    prima = np.zeros_like(P)
    prima[1:] = P[:-1] * (1 + R[:-1]) / (1 + (P[:-1] * R[:-1]).sum(axis=1))[:, None]
    D = np.abs(P - prima)
    return D.sum() / 4, (D * costo).sum() / 4


def main() -> int:
    S = {n: serie(p) for n, p in SERIE.items()}
    S["G1N"], S["eventi"] = g1n(), eventi()
    for n, r in S.items():
        vault.controlla_serie(r, "giorni")
    M = {n: misura(r) for n, r in S.items()}
    W = pd.DataFrame({n: (1 + r.to_numpy()).reshape(208, 7).prod(axis=1) - 1 for n, r in S.items()})
    corr = W.corr()
    perde = (W["F5"] < 0) & (W["G1"] < 0)
    quando = {n: {"media": float(W[n][perde].mean()), "quota_in_guadagno": float((W[n][perde] > 0).mean())} for n in W}

    cx = d275.contesto()
    assert np.array_equal(cx["giorni"], GIORNI)
    P = posizioni(cx)
    R, F, costo = np.nan_to_num(cx["R"]), cx["F"], cx["costo"]
    # le posizioni rifatte vanno a zero nei giorni in cui la serie salvata e' ferma per lo stop
    parita = {}
    for n in P:
        P[n][S[n].to_numpy() == 0] = 0.0
        x = (P[n] * R).sum(axis=1) - (P[n] * F).sum(axis=1)
        parita[n] = float(np.corrcoef(x, S[n].to_numpy())[0, 1])
    nomi = list(P)
    media = sum(P.values()) / len(P)
    lordo_sep = sum(np.abs(P[n]).sum(axis=1) for n in nomi) / len(nomi)
    lordo_uni = np.abs(media).sum(axis=1)
    giro_sep = np.mean([spese_e_giro(P[n], R, costo) for n in nomi], axis=0)
    giro_uni = spese_e_giro(media, R, costo)
    filtri = json.loads((QUI.parents[1] / "bot" / "portafoglio" / "filtri_conto_vero.json").read_text())
    minimi = filtri["filtri"]

    def minimo(s):
        return float(minimi.get(s, {}).get("valore_minimo", 5.0))

    mm = np.array([minimo(s) for s in cx["simboli"]])
    capitale = {}
    for n, X in (*P.items(), ("unione_parti_uguali", media)):
        v = np.abs(X) * 1000
        pos = v > 1e-6
        sotto = pos & (v < mm)
        capitale[n] = {"monete_medie": float(pos.sum(axis=1).mean()), "quota_posizioni_sotto_minimo": float(sotto.sum() / pos.sum()),
                       "quota_del_peso_sotto_minimo": float(v[sotto].sum() / v.sum()), "moneta_piu_grande": float(np.abs(X).max()),
                       "lordo_massimo": float(np.abs(X).sum(axis=1).max()), "netto_massimo_assoluto": float(np.abs(X.sum(axis=1)).max())}
    coppie = {f"{a}+{b}": float(1 - np.abs((P[a] + P[b]) / 2).sum() / ((np.abs(P[a]) + np.abs(P[b])).sum() / 2))
              for i, a in enumerate(nomi) for b in nomi[i + 1:]}
    annulla = {"lordo_medio_conti_separati": float(lordo_sep.mean()), "lordo_medio_conto_unico": float(lordo_uni.mean()),
               "quota_annullata": float(1 - lordo_uni.sum() / lordo_sep.sum()), "giro_annuo_separati": float(giro_sep[0]), "giro_annuo_unico": float(giro_uni[0]),
               "spese_annue_separati": float(giro_sep[1]), "spese_annue_unico": float(giro_uni[1]), "coppie": coppie}
    out = {"periodo": "2021-01-04..2024-12-29", "misure": M, "correlazione_settimanale": corr.round(3).to_dict(),
           "settimane_F5_e_G1_in_perdita": int(perde.sum()), "quando_F5_e_G1_perdono": quando, "parita_posizioni_correlazione": parita,
           "annullamento": annulla, "capitale_1000": capitale,
           "giorni_peggiori": {str(pd.Timestamp(int(g) * 86400, unit="s").date()): {n: float(S[n][g]) for n in S}
                               for g in sorted({int(S["F5"].idxmin()), int(S["G1"].idxmin())})}}
    (QUI / "misure_323.json").write_text(json.dumps(out, indent=1) + "\n")
    for n, m in M.items():
        print(f"{n:7s} {100*m['annuo']:4.0f}% dd {100*m['discesa']:4.0f} sh {m['sharpe']:.2f} " + " ".join(f"{100*v:+.0f}" for v in m["anni"].values()) +
              f" cF5 {corr[n]['F5']:.2f} cG1 {corr[n]['G1']:.2f} perd {100*quando[n]['media']:+.1f}/{100*quando[n]['quota_in_guadagno']:.0f}%")
    print("settimane nere", int(perde.sum()), "| parita min", round(min(parita.values()), 3), "| annullato", round(annulla["quota_annullata"], 3),
          "| spese", round(annulla["spese_annue_separati"], 4), "->", round(annulla["spese_annue_unico"], 4))
    u = capitale["unione_parti_uguali"]
    print("unione:", {k: round(v, 3) for k, v in u.items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
