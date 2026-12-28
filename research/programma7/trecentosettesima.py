"""Prova 307 (TRECENTOSETTESIMA.md): il ribilanciamento dei fondi a leva sul Bitcoin nell'ultima ora della borsa di New York.
Segnale: chiusura della candela delle 14:00 di New York / apertura delle 16:00 dell'ultima seduta intera - 1. Se |r| > soglia (A 2%,
B 3%): entrata all'apertura delle 15:00 nel verso di r, uscita all'apertura delle 16:00. Solo il periodo di sviluppo.

Uso: python3 -m research.programma7.trecentosettesima
"""
from __future__ import annotations

import datetime as dt
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import seconda as sc
from research.programma7 import quarantesima as q102       # prova 102: bootstrap per giorni (non modificata)
from research.src import prove, vault

QUI = Path(__file__).parent
RIS = QUI / "risultati_trecentosettesima"
F5 = QUI.parent / "programma6" / "risultati_ventiquattresima" / "settimane_F5.csv.gz"
NY, D = ZoneInfo("America/New_York"), dt.date
ID, SCALA, SEME = "trecentosettesima", "1 ora", q102.SEME
SOGLIE = {"A": 0.02, "B": 0.03}
MINIMI = {"A": 100, "B": 60}
ATTESI = {"dopo": {"A": 159, "B": 103}, "prima": {"A": 395, "B": 271}}
PERIODI = {"dopo": (D(2023, 6, 28), D(2024, 12, 31)), "prima": (D(2020, 7, 1), D(2023, 6, 27))}
ULTIMO_LUNEDI = D(2024, 12, 23)

FESTE = """2020-01-01 2020-01-20 2020-02-17 2020-04-10 2020-05-25 2020-07-03 2020-09-07 2020-11-26 2020-12-25
2021-01-01 2021-01-18 2021-02-15 2021-04-02 2021-05-31 2021-07-05 2021-09-06 2021-11-25 2021-12-24
2022-01-17 2022-02-21 2022-04-15 2022-05-30 2022-06-20 2022-07-04 2022-09-05 2022-11-24 2022-12-26
2023-01-02 2023-01-16 2023-02-20 2023-04-07 2023-05-29 2023-06-19 2023-07-04 2023-09-04 2023-11-23 2023-12-25
2024-01-01 2024-01-15 2024-02-19 2024-03-29 2024-05-27 2024-06-19 2024-07-04 2024-09-02 2024-11-28 2024-12-25"""
MEZZE = "2020-11-27 2020-12-24 2021-11-26 2022-11-25 2023-07-03 2023-11-24 2024-07-03 2024-11-29 2024-12-24"


def sedute_intere() -> list:
    via = {D.fromisoformat(x) for x in (FESTE + " " + MEZZE).split()}
    n = (D(2024, 12, 31) - D(2020, 1, 1)).days + 1
    return [d for d in (D(2020, 1, 1) + dt.timedelta(i) for i in range(n)) if d.weekday() < 5 and d not in via]


def ora(d: D, h: int) -> int:
    return int(dt.datetime(d.year, d.month, d.day, h, tzinfo=NY).timestamp() // 3600)


def epoca(d: D) -> int:
    return (d - D(1970, 1, 1)).days


def segnali(o: pd.DataFrame, costo: float) -> pd.DataFrame:
    """Una riga per seduta intera: segnale, lordo nel verso del segnale dell'ora 15-16 e dell'ora 16-17."""
    ap, ch = o["open"].to_dict(), o["close"].to_dict()
    sedute, righe = sedute_intere(), []
    for p, d in zip(sedute[:-1], sedute[1:]):
        if not any(a <= d <= b for a, b in PERIODI.values()):
            continue
        rif, visto, entrata, uscita = ap[ora(p, 16)], ch[ora(d, 14)], ap[ora(d, 15)], ap[ora(d, 16)]
        dopo = ap.get(ora(d, 17), np.nan)
        r = visto / rif - 1
        assert np.isfinite([r, entrata, uscita, dopo]).all(), f"candela mancante il {d}"
        s = float(np.sign(r))
        righe.append({"giorno": epoca(d), "data": d, "segnale": float(r), "verso": s, "entrata": entrata, "uscita": uscita,
                      "lordo": s * (uscita / entrata - 1), "ora_dopo": s * (dopo / uscita - 1), "netto": s * (uscita / entrata - 1) - 2 * costo})
    return pd.DataFrame(righe)


def scegli(t: pd.DataFrame, periodo: str, soglia: float) -> pd.DataFrame:
    a, b = PERIODI[periodo]
    return t[(t["data"] >= a) & (t["data"] <= b) & (t["segnale"].abs() > soglia)].copy()


def media(x: pd.DataFrame, col: str) -> dict:
    return q102.bootstrap_giorni(x.set_index("giorno")[col])


def riassunto(x: pd.DataFrame) -> dict:
    n = x["netto"]
    return {"operazioni": int(len(x)), "lordo": media(x, "lordo"), "netto": media(x, "netto"),
            "mediana_lorda": float(x["lordo"].median()), "mediana_netta": float(n.median()),
            "quota_in_guadagno_lorda": float((x["lordo"] > 0).mean()), "quota_in_guadagno_netta": float((n > 0).mean()),
            "vincita_media": float(n[n > 0].mean()), "perdita_media": float(n[n <= 0].mean()),
            "composto": float((1 + n).prod() - 1), "composto_lordo": float((1 + x["lordo"]).prod() - 1),
            "somma_netta": float(n.sum()), "senza_le_5_migliori": float(n.sort_values().iloc[:-5].mean()),
            "ora_dopo": media(x, "ora_dopo"),
            "salite": {"operazioni": int((x["verso"] > 0).sum()), "lordo": float(x.loc[x["verso"] > 0, "lordo"].mean()),
                       "netto": float(x.loc[x["verso"] > 0, "netto"].mean())},
            "discese": {"operazioni": int((x["verso"] < 0).sum()), "lordo": float(x.loc[x["verso"] < 0, "lordo"].mean()),
                        "netto": float(x.loc[x["verso"] < 0, "netto"].mean())},
            "per_anno": {int(a): {"operazioni": int(len(g)), "lordo": float(g["lordo"].mean()), "netto": float(g["netto"].mean()),
                                  "composto": float((1 + g["netto"]).prod() - 1)}
                         for a, g in x.groupby(x["data"].map(lambda d: d.year))}}


def serie(x: pd.DataFrame) -> tuple:
    """(giornaliera su tutti i giorni 28/6/2023-31/12/2024, settimanale composta lun-dom fino al 29/12/2024)."""
    giorni = np.arange(epoca(PERIODI["dopo"][0]), epoca(PERIODI["dopo"][1]) + 1)
    g = x.set_index("giorno")["netto"].reindex(giorni, fill_value=0.0)
    lun = ((giorni + 3) // 7) * 7 - 3
    w = (1 + g).groupby(lun).prod() - 1
    fuori = w[w.index > epoca(ULTIMO_LUNEDI)]
    assert (fuori == 0).all(), "operazioni nella settimana oltre il periodo di sviluppo"
    return g, w[w.index <= epoca(ULTIMO_LUNEDI)]


def misure_serie(g: pd.Series, w: pd.Series) -> dict:
    eq = np.concatenate([[1.0], np.cumprod(1 + g.to_numpy())])
    anni = len(g) / 365
    return {"giorni": int(len(g)), "settimane": int(len(w)), "composto": float(eq[-1] - 1),
            "composto_annuo": float(eq[-1] ** (1 / anni) - 1), "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()),
            "sharpe_365": float(g.mean() / g.std(ddof=1) * math.sqrt(365)), "sharpe_52": float(w.mean() / w.std(ddof=1) * math.sqrt(52))}


def con_f5(w: pd.Series) -> dict:
    f = pd.read_csv(F5, index_col=0)["netto"]
    f = f[f.index <= epoca(ULTIMO_LUNEDI)].reindex(w.index)
    assert f.notna().all()
    mese = pd.to_datetime(w.index.to_numpy() * 86400, unit="s").strftime("%Y-%m")
    p = (1 + w).groupby(mese).prod() - 1
    b = (1 + f).groupby(mese).prod() - 1
    giu = b < 0
    return {"mesi": int(len(p)), "correlazione_mensile": float(np.corrcoef(p, b)[0, 1]),
            "correlazione_settimanale": float(np.corrcoef(w, f)[0, 1]), "mesi_F5_in_perdita": int(giu.sum()),
            "media_prova_in_quei_mesi": float(p[giu].mean()), "composto_prova_in_quei_mesi": float((1 + p[giu]).prod() - 1),
            "mesi_positivi_in_quei_mesi": int((p[giu] > 0).sum()), "media_F5_in_quei_mesi": float(b[giu].mean()),
            "media_prova_negli_altri": float(p[~giu].mean())}


def calcola() -> dict:
    o = vault.ore_sviluppo("BTCUSDT")
    costo = float(sc.costi_moneta(["BTCUSDT"])[0])
    t = segnali(o, costo)
    RIS.mkdir(exist_ok=True)
    out, sett = {"costo_per_lato": costo, "varianti": {}}, {}
    for v, soglia in SOGLIE.items():
        x, y = scegli(t, "dopo", soglia), scegli(t, "prima", soglia)
        assert (len(x), len(y)) == (ATTESI["dopo"][v], ATTESI["prima"][v]), f"conteggi diversi dalla verifica: {len(x)}, {len(y)}"
        cancello = len(x) >= MINIMI[v]
        g, w = serie(x)
        sett[f"307 {v}"] = w
        for nome, s, tipo in ((f"giorni_{v}", g.rename("netto"), "giorni"), (f"settimane_{v}", w.rename("netto"), "settimane"),
                              (f"operazioni_{v}", x.set_index("giorno"), "giorni"), (f"operazioni_prima_{v}", y.set_index("giorno"), "giorni")):
            vault.controlla_serie(s, tipo)
            s.to_csv(RIS / f"{nome}.csv.gz")
        a, b = riassunto(x), riassunto(y)
        err = lambda z: float(z["lordo"].std(ddof=1) / math.sqrt(len(z)))
        diff = a["lordo"]["media"] - b["lordo"]["media"]
        out["varianti"][v] = {"soglia": soglia, "cancello0": cancello, "dopo": a, "prima": b, "serie": misure_serie(g, w), "f5": con_f5(w),
                              "confronto_prima": {"differenza_lorda": diff, "errore": math.hypot(err(x), err(y)), "maggiore": bool(diff > 0)}}
    e = ast.esame(sett, list(sett))
    out["esame_mazzo"] = {k: v for k, v in e["in_vigore"].items() if k not in ("v", "fuori_da_v_vincenti")}
    for v in SOGLIE:
        c = e["candidate"][f"307 {v}"]
        d = out["varianti"][v]
        d["esame"] = c
        d["promettente"] = bool(d["cancello0"] and c["in_vigore"]["esito"] == "PROMETTENTE" and d["confronto_prima"]["maggiore"])
    (RIS / "risultati.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n")
    return out


def parametri(v: str) -> dict:
    return {"variante": v, "soglia": SOGLIE[v], "simbolo": "BTCUSDT", "segnale": "chiusura 14:00 NY / apertura 16:00 seduta intera prima",
            "entrata": "apertura 15:00 NY", "uscita": "apertura 16:00 NY", "esposizione": 1.0, "costo_per_lato": 0.0006,
            "periodo": "2023-06-28/2024-12-31", "confronto": "2020-07-01/2023-06-27"}


def main() -> None:
    try:
        out = calcola()
    except Exception as e:
        for v in SOGLIE:
            prove.registra(ID, v, parametri(v), SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME)
        raise
    for v, d in out["varianti"].items():
        a, c = d["dopo"], d["esame"]["in_vigore"]
        mis = {"lordo_per_op": a["lordo"]["media"], "netto_per_op": a["netto"]["media"], "composto": a["composto"],
               "lordo_prima": d["prima"]["lordo"]["media"], "sharpe_52": d["serie"]["sharpe_52"], "discesa_max": d["serie"]["discesa_max"],
               "t_robusto": c["t"], "probabilita": c["probabilita"], "per_anno": c["per_anno"], "esito_esame": c["esito"]}
        prove.registra(ID, v, parametri(v), SCALA, a["operazioni"], mis, "promettente" if d["promettente"] else "non promettente",
                       note="codice non ancora committato al momento del calcolo", seme=SEME)
    for v, d in out["varianti"].items():
        a = d["dopo"]
        print(v, "op", a["operazioni"], "lordo %.4f%% netto %.4f%%" % (a["lordo"]["media"] * 100, a["netto"]["media"] * 100),
              "composto %.2f%%" % (a["composto"] * 100), "prima %.4f%%" % (d["prima"]["lordo"]["media"] * 100), d["esame"]["in_vigore"]["esito"])


if __name__ == "__main__":
    main()
