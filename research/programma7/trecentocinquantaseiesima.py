"""Prova 356 (regole TRECENTOCINQUANTASEIESIMA.md): la 349 A, serie settimanale com'è salvata, come compagna 80/20 di F5, F5 con la
tendenza e G1. Giudice: `compagna` di trecentocinquesima.py con seme 356. Solo 2021-2024.

Lettura scelta per il controllo «senza le cinque monete più ricche» (scritta prima del calcolo; informa, non blocca): netto di
ogni operazione = lordo - spese - funding (USDT), diviso in parti uguali sui giorni da apertura (compresa) a chiusura (esclusa),
ogni giorno diviso per il conto all'inizio della sua settimana (1000 per il composto delle settimane prima); «più ricche» = le
cinque monete con la somma più alta di questi contributi; si tolgono dalla serie settimana per settimana.

Uso: python3 -W ignore -m research.programma7.trecentocinquantaseiesima"""
import json
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305
from research.programma7.duecentocinquesima import quota
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
ID = "trecentocinquantaseiesima"
SEME = 356
RIS = QUI / f"risultati_{ID}"
P257, P289 = QUI / "risultati_duecentocinquantasettesima", QUI / "risultati_duecentottantanovesima"
BASI = {"F5": P257 / "base_F5.csv.gz", "F5T": P289 / "confronto_T1s_F5.csv.gz", "G1": P257 / "base_G1.csv.gz"}
STRATEGIA = QUI / "risultati_trecentoquarantanovesima"


def giorni_interi(x: pd.Series) -> np.ndarray:
    if np.issubdtype(x.dtype, np.number):
        return x.to_numpy(np.int64)
    return (pd.to_datetime(x) - pd.Timestamp("1970-01-01")).dt.days.to_numpy(np.int64)


def contributi(c: pd.Series) -> pd.DataFrame:
    """Contributo settimanale di ogni moneta (righe: lunedì; colonne: monete)."""
    o = pd.read_csv(STRATEGIA / "operazioni_A.csv")
    moneta, ap, ch = "nome", "da", "a"
    netto = o["netto"].to_numpy(float)
    assert np.allclose(netto, o["g"] - o["sp"] - o["fu"], atol=1e-6)
    conto = 1000.0 * np.concatenate([[1.0], np.cumprod(1 + c.to_numpy(float))[:-1]])
    lun = c.index.to_numpy(np.int64)
    out = pd.DataFrame(0.0, index=lun, columns=sorted(o[moneta].astype(str).unique()))
    for m, a, b, v in zip(o[moneta].astype(str), giorni_interi(o[ap]), giorni_interi(o[ch]), netto):
        giorni = np.arange(a, max(b, a + 1))
        for g in giorni:
            k = (int(g) - int(lun[0])) // 7
            if 0 <= k < len(lun):
                out.iat[k, out.columns.get_loc(m)] += v / len(giorni) / conto[k]
    return out


def serie_strategia() -> pd.Series:
    x = pd.read_csv(STRATEGIA / "settimane_A.csv")
    idx = giorni_interi(x[x.columns[0]])
    c = pd.Series(x["netto"].to_numpy(float), index=idx)
    vault.controlla_serie(c, "settimane")
    c = c.reindex(d295.LUNEDI)
    assert len(c) == 208 and not c.isna().any(), (len(c), int(c.isna().sum()))
    return c


def main():
    RIS.mkdir(exist_ok=True)
    d305.SEME = SEME
    cm = prove._commit()
    c = serie_strategia()
    q = quota(vault.pannello_sviluppo(), pd.Index(d295.LUNEDI), False)
    per_moneta = contributi(c)
    somme = per_moneta.sum().sort_values(ascending=False, kind="stable")
    cinque = list(somme.index[:5])
    senza = c - per_moneta[cinque].sum(axis=1)
    anno = pd.to_datetime(c.index.to_numpy() * 86400, unit="s").year
    out = {"commit": cm, "seme": SEME, "basi": {},
           "cinque_monete": {m: float(somme[m]) for m in cinque}, "somma_contributi_tutte": float(somme.sum()),
           "somma_settimane_strategia": float(c.sum())}
    for nome, f in BASI.items():
        b = d295.base_settimane(f)
        r = d305.compagna(c, b, q)
        r["correlazione"] = float(np.corrcoef(b, c)[0, 1])
        gruppi = {"F5_sotto_-5%": None, "F5_da_-5%_a_0": None, "F5_da_0_in_su": None}
        f5 = d295.base_settimane(BASI["F5"])
        for k, m in zip(gruppi, (f5 < -0.05, (f5 >= -0.05) & (f5 < 0), f5 >= 0)):
            gruppi[k] = {"settimane": int(m.sum()), "strategia": float(c[m].mean()), "base": float(b[m].mean()),
                         "miscela": float((0.8 * b + 0.2 * c)[m].mean())}
        r["gruppi"] = gruppi
        r["guadagno_per_anno"] = {int(a): float(r["miscela"]["per_anno"][a] - r["base"]["per_anno"][a]) for a in r["base"]["per_anno"]}
        s = d305.compagna(senza, b, q)
        s["correlazione"] = float(np.corrcoef(b, senza)[0, 1])
        r["senza_cinque_monete"] = s
        out["basi"][nome] = r
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    primo = out["basi"]["F5"]["gruppi"]["F5_sotto_-5%"]["strategia"]
    quante = sum(r["passa"] for r in out["basi"].values())
    out["primo_gruppo_media"], out["basi_passate"] = primo, int(quante)
    out["esito"] = "passa" if quante >= 2 and out["basi"]["F5"]["passa"] and primo > 0 else "non passa"
    out = json.loads(json.dumps(out, default=dj))
    (RIS / "misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    for nome, r in out["basi"].items():
        prove.registra(ID, f"A_{nome}", {"versione": "A", "base": nome, "compagna": "349 A", "quota": 0.2, "periodo": "2021-01-04..2024-12-29"},
                       "settimane", 208, r | {"primo_gruppo_media": primo, "esito_prova": out["esito"]}, "passa" if r["passa"] else "no",
                       note="miscela 80/20; commit = regole, codice non ancora committato", seme=SEME, commit=cm)
    for nome, r in out["basi"].items():
        s = r["senza_cinque_monete"]
        print(nome, "passa" if r["passa"] else "NO", {k[0]: int(v) for k, v in r.items() if k[1] == "_" and k[0] in "abcde"},
              "corr", round(r["correlazione"], 3), "perc", round(r["percentile_del_guadagno"], 1), "guad", round(r["guadagno_sharpe"], 3), "p95", round(r["p95_caso"], 3))
        for k in ("base", "base_piu_btc", "miscela", "miscela_70_30"):
            m = r[k]
            print("  ", k, round(m["sharpe"], 3), round(m["discesa"], 3), round(m["composto"], 3), {a: round(v, 3) for a, v in m["per_anno"].items()})
        print("   senza5", "passa" if s["passa"] else "NO", round(s["miscela"]["sharpe"], 3), round(s["miscela"]["discesa"], 3), "guad", round(s["guadagno_sharpe"], 3))
    print("gruppi (strategia F5):", {k: (v["settimane"], round(v["strategia"], 5)) for k, v in out["basi"]["F5"]["gruppi"].items()})
    print("cinque", {k: round(v, 3) for k, v in out["cinque_monete"].items()}, "somma", round(out["somma_contributi_tutte"], 3), "vs", round(out["somma_settimane_strategia"], 3))
    print("ESITO", out["esito"], quante)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        prove.registra(ID, "errore", {"versione": "A"}, "settimane", 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
