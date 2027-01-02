"""Prova 374 (regole TRECENTOSETTANTAQUATTRESIMA.md): la serie settimanale A della 370 come compagna (20%) di F5, F5 con la tendenza e G1.
Giudice: `compagna` della 305 con seme 374. La serie e le operazioni della compagna si leggono come sono salvate, non si rifanno.
Uso: python3 -W ignore -m research.programma7.trecentosettantaquattresima"""
import json
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305
from research.programma7.duecentocinquesima import quota
from research.src import prove, vault

ID = "trecentosettantaquattresima"
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentosettantaquattresima"
P257, P289 = QUI / "risultati_duecentocinquantasettesima", QUI / "risultati_duecentottantanovesima"
BASI = {"F5": P257 / "base_F5.csv.gz", "F5T": P289 / "confronto_T1s_F5.csv.gz", "G1": P257 / "base_G1.csv.gz"}
CRITERI = ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso")
PARAMETRI = {"compagna": "370 A", "quota": 0.2, "ribilancio": "lunedi", "giri": d305.GIRI}


def compagna_letta():
    x = pd.read_csv(QUI / "risultati_trecentosettantesima" / "settimane_A.csv")
    c = pd.Series(x["netto"].to_numpy(float), index=x["settimana"].to_numpy(np.int64))
    vault.controlla_serie(c, "settimane")
    assert list(c.index) == list(d295.LUNEDI) and len(c) == 208 and not c.isna().any(), (len(c), c.index.min(), c.index.max())
    return c


def contributi(c):
    """Per moneta: USDT totali e contributo settimanale (parti uguali sui giorni, diviso il conto a inizio settimana)."""
    o = pd.read_csv(QUI / "risultati_trecentosettantesima" / "operazioni_A.csv")
    vault.controlla_serie(pd.Series(0.0, index=o["giorno"].to_numpy(np.int64)))
    inizio = pd.Series(1000.0 * np.concatenate([[1.0], np.cumprod(1 + c.to_numpy())[:-1]]), index=c.index)
    righe = []
    for r in o.itertuples():
        n = max(int(r.durata), 1)
        for g in range(int(r.entrata), int(r.entrata) + n):
            righe.append((r.moneta, d295.LUNEDI[0] + (g - d295.LUNEDI[0]) // 7 * 7, r.netto_usdt / n))
    t = pd.DataFrame(righe, columns=["moneta", "settimana", "usdt"])
    assert t.settimana.isin(c.index).all() and abs(t.usdt.sum() - o.netto_usdt.sum()) < 1e-6
    t["contributo"] = t.usdt / inizio.reindex(t.settimana).to_numpy()
    controllo = float(1000 * np.prod(1 + c.to_numpy()) - 1000 - t.usdt.sum())
    return o.groupby("moneta").netto_usdt.sum().sort_values(ascending=False), t, controllo


def corto(r):
    return {"passa": r["passa"], "criteri": {k: r[k] for k in CRITERI}, "guadagno_sharpe": r["guadagno_sharpe"], "p95_caso": r["p95_caso"],
            "percentile_del_guadagno": r["percentile_del_guadagno"]} | {k: {m: r[k][m] for m in ("sharpe", "discesa", "composto", "anni_negativi", "per_anno")}
                                                                      for k in ("base", "base_piu_btc", "miscela", "miscela_70_30")}


def main():
    RIS.mkdir(exist_ok=True)
    d305.SEME = 374
    c = compagna_letta()
    q = quota(vault.pannello_sviluppo(), pd.Index(d295.LUNEDI), False)
    basi = {n: d295.base_settimane(f) for n, f in BASI.items()}
    monete, t, scarto_conto = contributi(c)
    prima = monete.index[0]
    migliore = int(c.idxmax())
    senza_sett = c.copy()
    senza_sett[migliore] = 0.0
    tolto = t[t.moneta == prima].groupby("settimana").contributo.sum().reindex(c.index).fillna(0.0)
    serie = {"senza_settimana_migliore": senza_sett, "senza_moneta_migliore": c - tolto, "senza_entrambe": (c - tolto).where(c.index != migliore, 0.0)}
    dal22 = c.index >= (pd.Timestamp("2022-01-03") - pd.Timestamp("1970-01-01")).days
    out = {"seme": 374, "compagna": {"composto": float(np.prod(1 + c) - 1), "sharpe": d305.sharpe(c), "discesa": d305.disc(c)},
           "moneta_migliore": {"moneta": prima, "usdt": float(monete.iloc[0]), "usdt_totale": float(monete.sum())},
           "settimana_migliore": {"lunedi": str(pd.Timestamp(migliore * 86400, unit="s").date()), "netto": float(c[migliore])},
           "scarto_conto_da_operazioni_usdt": scarto_conto, "basi": {}}
    tabella = pd.DataFrame({"settimana": c.index, "compagna": c.to_numpy()})
    for nome, b in basi.items():
        r = d305.compagna(c, b, q)
        corr = float(np.corrcoef(b, c)[0, 1])
        guadagno = {str(a): float(r["miscela"]["per_anno"][a] - r["base"]["per_anno"][a]) for a in r["base"]["per_anno"]}
        controlli = {k: corto(d305.compagna(s, b, q)) for k, s in serie.items()}
        controlli["dal_2022"] = corto(d305.compagna(c[dal22], b[dal22], q[dal22])) | {"settimane": int(dal22.sum())}
        out["basi"][nome] = corto(r) | {"correlazione": corr, "guadagno_miscela_per_anno": guadagno, "controlli": controlli}
        tabella[f"base_{nome}"], tabella[f"miscela_{nome}"] = b.to_numpy(), (0.8 * b + 0.2 * c).to_numpy()
        prove.registra(ID, f"A_{nome}", PARAMETRI | {"base": nome}, "settimane", 208, corto(r) | {"correlazione": corr},
                       "passa" if r["passa"] else "no", note="versione A; miscela di serie già nel conto; codice non ancora committato", seme=374)
    f5 = basi["F5"]
    gruppi = {"F5_sotto_-5": f5 < -0.05, "F5_da_-5_a_0": (f5 >= -0.05) & (f5 < 0), "F5_da_0": f5 >= 0}
    out["gruppi"] = {k: {"settimane": int(m.sum()), "compagna_media": float(c[m].mean()), "compagna_mediana": float(c[m].median()), "F5_media": float(f5[m].mean()),
                         "quota_positive": float((c[m] > 0).mean()),
                         "media_per_anno": {str(a): [int(len(v)), float(v.mean())] for a, v in c[m].groupby([d295.anno(g) for g in c[m].index])}}
                     for k, m in gruppi.items()}
    passa = [n for n, r in out["basi"].items() if r["passa"]]
    cond1 = len(passa) >= 2 and "F5" in passa
    cond2 = out["gruppi"]["F5_sotto_-5"]["compagna_media"] > 0
    out["esame"] = {"basi_che_passano": passa, "condizione_1": cond1, "condizione_2": bool(cond2), "passa": bool(cond1 and cond2)}
    vault.controlla_serie(pd.Series(0.0, index=tabella.settimana.to_numpy()), "settimane")
    tabella.to_csv(RIS / "miscele_settimane.csv", index=False)
    (RIS / "misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")
    prove.registra(ID, "A", PARAMETRI, "settimane", 208, out["esame"], "passa" if out["esame"]["passa"] else "no", note="esame complessivo della versione A", seme=374)
    print("ESAME", out["esame"], "| compagna", {k: round(v, 3) for k, v in out["compagna"].items()})
    for n, r in out["basi"].items():
        print(n, "passa" if r["passa"] else "NO", "".join(k[0] + ("+" if v else "-") for k, v in r["criteri"].items()), "guad", round(r["guadagno_sharpe"], 3),
              "p95", round(r["p95_caso"], 3), "perc", r["percentile_del_guadagno"], "corr", round(r["correlazione"], 3))
        for k in ("base", "base_piu_btc", "miscela", "miscela_70_30"):
            m = r[k]
            print("  ", k, round(m["sharpe"], 3), round(m["discesa"], 4), round(m["composto"], 3), m["anni_negativi"])
    print("gruppi", {k: (v["settimane"], round(v["compagna_media"], 4)) for k, v in out["gruppi"].items()})


if __name__ == "__main__":
    try:
        main()
    except Exception:
        prove.registra(ID, "A", PARAMETRI, "settimane", 0, {}, "errore", note=traceback.format_exc()[-300:].replace("\n", " | "), seme=374)
        raise
